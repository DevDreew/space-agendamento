// Webhook oficial da Meta: recebe Confirmar/Recusar do barbeiro.
// Publicar com --no-verify-jwt: quem autentica é a assinatura X-Hub-Signature-256.
// A alteração do agendamento é atômica/idempotente na RPC meta_whatsapp_decidir;
// a mudança de status dispara o gatilho existente que chama `notificar`.
import { createClient } from "npm:@supabase/supabase-js@2.45.4";
import {
  barberDeliveryText,
  barberPhoneAndOptIn,
  handleMetaWebhook,
  metaConfig,
  sendMetaTemplate,
  textPayload,
} from "../_shared/meta-whatsapp.ts";

const sb = createClient(
  Deno.env.get("SUPABASE_URL")!,
  Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!,
  { auth: { persistSession: false } },
);

// Aviso de volta ao barbeiro: uma vez por confirmação (dedupe pelo id do envio ao cliente).
// "entregue" no primeiro delivered/read; "falhou" se a Meta não conseguiu entregar.
async function avisarBarbeiroEntrega(config: ReturnType<typeof metaConfig>, messageId: string, status: string) {
  if (!config.barberDeliveryNotice || !["delivered", "read", "failed"].includes(status)) return;
  const { data: envio } = await sb.from("meta_whatsapp_envios").select("id,booking_id,tipo,template")
    .eq("provider_message_id", messageId).maybeSingle();
  if (!envio?.booking_id || envio.tipo !== "cliente" || envio.template !== "agendamento_confirmado_cliente") return;
  const { data: b } = await sb.from("bookings").select("id,shop_id,barber_id,day,start_min,svc_name,client_name,client_phone,status")
    .eq("id", envio.booking_id).maybeSingle();
  if (!b || b.status !== "confirmado") return;
  const { data: shop } = await sb.from("shops").select("id,slug,name,config").eq("id", b.shop_id).maybeSingle();
  if (!shop) return;
  const alvo = barberPhoneAndOptIn(shop, b.barber_id);
  if (!alvo.phone || !alvo.optIn) return;
  const kind = status === "failed" ? "falhou" : "entregue";
  // Um aviso só por confirmação: se já avisou "entregue", não avisa de novo no "read".
  const { data: reserva, error } = await sb.rpc("meta_whatsapp_reservar_envio", {
    p_dedupe: `barbeiro:entrega:${envio.id}`,
    p_booking_id: b.id,
    p_tipo: "barbeiro",
    p_telefone: alvo.phone,
    p_template: kind === "entregue" ? "texto_entregue" : "texto_nao_chegou",
  });
  if (error || !reserva?.reservado) return;
  const r = await sendMetaTemplate(config, textPayload(alvo.phone, barberDeliveryText(shop, b, kind)));
  await sb.from("meta_whatsapp_envios").update({
    status: r.ok ? "enviada" : r.definite ? "falhou" : "incerta",
    provider_message_id: r.ok ? r.messageId || null : null,
    meta_resposta: r.ok ? r.messageStatus || "sem_status" : null,
    erro: r.ok ? null : r.error, // meta_131047 = conversa do barbeiro fechada (mais de 24 h)
    atualizado_em: new Date().toISOString(),
  }).eq("id", reserva.id);
}

Deno.serve((req) => {
  const config = metaConfig(Deno.env.toObject());
  return handleMetaWebhook(req, config, async (event) => {
    const { data, error } = await sb.rpc("meta_whatsapp_decidir", {
      p_message_id: event.messageId,
      p_booking_id: event.bookingId,
      p_acao: event.action === "confirm" ? "confirmar" : "recusar",
      p_remetente: event.from,
    });
    if (error) {
      // Não vaza detalhe interno para a Meta; 200 evita rajada de retries por erro nosso.
      // O erro fica no log da função para investigação.
      console.error("meta_whatsapp_decidir falhou", error.code || "erro");
      return { ignored: true, reason: "erro_interno" };
    }
    return data || { ignored: true, reason: "sem_resposta" };
  }, async (st) => {
    // Recibo de entrega (migração 018): grava o horário da Meta só na primeira vez de cada etapa
    // e só avança o status (sent → delivered → read). Falha sempre fica registrada.
    const col = { sent: "meta_enviada_em", delivered: "entregue_em", read: "lida_em", failed: null }[st.status];
    if (col) {
      await sb.from("meta_whatsapp_envios").update({ [col]: st.at })
        .eq("provider_message_id", st.messageId).is(col, null);
    }
    const antes = { sent: [], delivered: ["sent"], read: ["sent", "delivered"], failed: ["sent", "delivered", "read"] }[st.status];
    const filtro = ["meta_status.is.null", ...(antes.length ? [`meta_status.in.(${antes.join(",")})`] : [])].join(",");
    await sb.from("meta_whatsapp_envios")
      .update({ meta_status: st.status, ...(st.status === "failed" ? { falha_entrega: st.errorCode || "meta_falhou" } : {}) })
      .eq("provider_message_id", st.messageId).or(filtro);
    try { await avisarBarbeiroEntrega(config, st.messageId, st.status); } catch (e) { console.error("aviso_entrega", String(e).slice(0, 120)); }
  });
});
