// Webhook oficial da Meta: recebe Confirmar/Recusar do barbeiro.
// Publicar com --no-verify-jwt: quem autentica é a assinatura X-Hub-Signature-256.
// A alteração do agendamento é atômica/idempotente na RPC meta_whatsapp_decidir;
// a mudança de status dispara o gatilho existente que chama `notificar`.
import { createClient } from "npm:@supabase/supabase-js@2.45.4";
import { handleMetaWebhook, metaConfig } from "../_shared/meta-whatsapp.ts";

const sb = createClient(
  Deno.env.get("SUPABASE_URL")!,
  Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!,
  { auth: { persistSession: false } },
);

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
  });
});
