// Webhook oficial da Meta: recebe Confirmar/Recusar do barbeiro e guarda mensagens escritas
// para o número do app. Chamado no /admin só abre com um toque da pessoa (migrações 023 e 026).
// Publicar com --no-verify-jwt: quem autentica é a assinatura X-Hub-Signature-256.
// A alteração do agendamento é atômica/idempotente na RPC meta_whatsapp_decidir;
// a mudança de status dispara o gatilho existente que chama `notificar`.
import webpush from "npm:web-push@3.6.7";
import { createClient } from "npm:@supabase/supabase-js@2.45.4";
import {
  barberDeliveryPush,
  barberDeliveryTemplatePayload,
  barberDeliveryText,
  barberPhoneAndOptIn,
  cameFromSite,
  handleMetaWebhook,
  INBOX_AUTO_REPLY,
  inviteTicketPayload,
  metaConfig,
  normalizePhoneBR,
  samePhoneBR,
  sendMetaTemplate,
  textPayload,
  type WebhookInboundMessage,
} from "../_shared/meta-whatsapp.ts";

const sb = createClient(
  Deno.env.get("SUPABASE_URL")!,
  Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!,
  { auth: { persistSession: false } },
);

// Notificação do app para os celulares do painel da barbearia (mesmas chaves VAPID da `notificar`).
let vapidPronto = false;
async function pushBarbeiro(shopId: string, msg: { title: string; body: string; url: string; tag: string }) {
  if (!vapidPronto) {
    const { data, error } = await sb.rpc("segredos_notificacao");
    if (error || !data?.vapid_publica || !data?.vapid_privada) { console.error("push_entrega sem chaves"); return 0; }
    webpush.setVapidDetails("mailto:contato@space-agendamento.app", data.vapid_publica, data.vapid_privada);
    vapidPronto = true;
  }
  const { data: subs } = await sb.from("push_subs").select("id,endpoint,p256dh,auth").eq("papel", "barbeiro").eq("shop_id", shopId);
  let ok = 0;
  for (const s of subs || []) {
    try {
      await webpush.sendNotification({ endpoint: s.endpoint, keys: { p256dh: s.p256dh, auth: s.auth } }, JSON.stringify(msg), { TTL: 86400, urgency: "high" });
      ok++;
    } catch (e: any) {
      if (e?.statusCode === 404 || e?.statusCode === 410) await sb.from("push_subs").delete().eq("id", s.id);
      else console.error("push_entrega falhou", e?.statusCode);
    }
  }
  return ok;
}

// Aviso de volta ao barbeiro: uma vez por confirmação (dedupe pelo id do envio ao cliente).
// "entregue" no primeiro delivered/read; "falhou" se a Meta não conseguiu entregar.
// Sai por dois caminhos: notificação do app (sempre) e WhatsApp (modelo aprovado, ou texto livre se ainda não).
async function avisarBarbeiroEntrega(config: ReturnType<typeof metaConfig>, messageId: string, status: string) {
  if (!["delivered", "read", "failed"].includes(status)) return;
  const { data: envio } = await sb.from("meta_whatsapp_envios").select("id,booking_id,tipo,template,entregue_em")
    .eq("provider_message_id", messageId).maybeSingle();
  if (!envio?.booking_id || envio.tipo !== "cliente" || envio.template !== "agendamento_confirmado_cliente") return;
  const { data: b } = await sb.from("bookings").select("id,shop_id,barber_id,day,start_min,svc_name,client_name,client_phone,status")
    .eq("id", envio.booking_id).maybeSingle();
  if (!b || b.status !== "confirmado") return;
  const { data: shop } = await sb.from("shops").select("id,slug,name,config").eq("id", b.shop_id).maybeSingle();
  if (!shop) return;
  const kind = status === "failed" ? "falhou" : "entregue";
  // Notificação: no "read" só se o "delivered" nunca chegou (a tag evita aviso repetido no aparelho).
  if (status !== "read" || !envio.entregue_em) {
    try { await pushBarbeiro(shop.id, barberDeliveryPush(shop, b, kind)); } catch (e) { console.error("push_entrega", String(e).slice(0, 120)); }
  }
  if (!config.barberDeliveryNotice) return;
  const alvo = barberPhoneAndOptIn(shop, b.barber_id);
  if (!alvo.phone || !alvo.optIn) return;
  // Um aviso só por confirmação: se já avisou "entregue", não avisa de novo no "read".
  const { data: reserva, error } = await sb.rpc("meta_whatsapp_reservar_envio", {
    p_dedupe: `barbeiro:entrega:${envio.id}`,
    p_booking_id: b.id,
    p_tipo: "barbeiro",
    p_telefone: alvo.phone,
    p_template: config.barberDeliveryTemplateApproved
      ? (kind === "entregue" ? "confirmacao_entregue_barbeiro" : "confirmacao_nao_chegou_barbeiro")
      : (kind === "entregue" ? "texto_entregue" : "texto_nao_chegou"),
  });
  if (error || !reserva?.reservado) return;
  const payload = config.barberDeliveryTemplateApproved
    ? barberDeliveryTemplatePayload(alvo.phone, b, kind)
    : textPayload(alvo.phone, barberDeliveryText(shop, b, kind));
  const r = await sendMetaTemplate(config, payload);
  await sb.from("meta_whatsapp_envios").update({
    status: r.ok ? "enviada" : r.definite ? "falhou" : "incerta",
    provider_message_id: r.ok ? r.messageId || null : null,
    meta_resposta: r.ok ? r.messageStatus || "sem_status" : null,
    erro: r.ok ? null : r.error, // meta_131047 = conversa do barbeiro fechada (mais de 24 h)
    atualizado_em: new Date().toISOString(),
  }).eq("id", reserva.id);
}

// Quem escreveu para o número do app: barbeiro cadastrado, cliente de alguma barbearia ou visitante.
async function quemEscreveu(from: string): Promise<{ papel: string; slug: string | null }> {
  const { data: lojas } = await sb.from("shops").select("slug,config").neq("status", "suspenso");
  for (const l of lojas || []) {
    const c: any = l.config || {};
    if (samePhoneBR(c.whatsapp, from) || (c.barbers || []).some((b: any) => samePhoneBR(b?.whatsapp, from))) {
      return { papel: "barbeiro", slug: l.slug };
    }
  }
  const local = normalizePhoneBR(from).replace(/^55/, "");
  if (local) {
    const { data: b } = await sb.from("bookings").select("shop_id").in("client_phone", [local, "55" + local])
      .order("created_at", { ascending: false }).limit(1).maybeSingle();
    if (b?.shop_id) {
      const { data: l } = await sb.from("shops").select("slug").eq("id", b.shop_id).maybeSingle();
      return { papel: "cliente", slug: l?.slug || null };
    }
  }
  return { papel: "visitante", slug: null };
}

// Mensagem escrita para o número do app. Só vira chamado se a pessoa tocou: no link do site
// (texto pronto) ou no botão "Abrir chamado". Com chamado já aberto, entra na mesma conversa.
// Fora isso (resposta automática de empresa, "ok", figurinha), recebe o botão, no máximo uma vez por dia.
// No primeiro contato de cada chamado, responde uma vez: "Recebemos sua mensagem".
async function guardarEntrada(config: ReturnType<typeof metaConfig>, m: WebhookInboundMessage) {
  let texto = m.text;
  if (m.openTicket) {
    const { data: antes } = await sb.rpc("whatsapp_espera_retirar", { p_from: m.from });
    texto = antes || "Tocou em Abrir chamado.";
  } else if (!cameFromSite(m.text)) {
    const { data: aberto, error: e1 } = await sb.from("chamados").select("id").eq("origem", "whatsapp")
      .eq("contato", m.from).neq("status", "resolvido").limit(1).maybeSingle();
    if (e1) { console.error("chamado aberto? falhou", e1.code || "erro"); return; }
    if (!aberto) {
      const { data: convidar, error: e2 } = await sb.rpc("whatsapp_espera_guardar", { p_from: m.from, p_texto: m.text, p_wamid: m.messageId });
      if (e2) { console.error("whatsapp_espera falhou", e2.code || "erro"); return; }
      if (convidar === true) {
        const r = await sendMetaTemplate(config, inviteTicketPayload(m.from));
        if (!r.ok) console.error("convite_chamado", r.error);
      }
      return;
    }
  }
  const quem = await quemEscreveu(m.from);
  const { data, error } = await sb.rpc("whatsapp_entrada", {
    p_wamid: m.messageId, p_from: m.from, p_nome: m.name, p_texto: texto,
    p_papel: quem.papel, p_slug: quem.slug, p_em: m.at,
  });
  if (error) { console.error("whatsapp_entrada falhou", error.code || "erro"); return; }
  if (!data?.novo || !data?.chamado_id || !config.inboxAutoReply) return;
  const r = await sendMetaTemplate(config, textPayload(m.from, INBOX_AUTO_REPLY));
  await sb.from("chamado_mensagens").insert({
    chamado_id: data.chamado_id, direcao: "saida", automatica: true, texto: INBOX_AUTO_REPLY,
    wamid: r.ok ? r.messageId || null : null, status: r.ok ? "enviada" : "falhou", erro: r.ok ? null : r.error,
  });
}

// Recibo de entrega também para as respostas do /admin (status só avança).
const ORDEM_MSG: Record<string, string[]> = {
  sent: ["ok"], delivered: ["ok", "enviada"], read: ["ok", "enviada", "entregue"], failed: ["ok", "enviada", "entregue", "lida"],
};
const NOME_MSG: Record<string, string> = { sent: "enviada", delivered: "entregue", read: "lida", failed: "falhou" };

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
    await sb.from("chamado_mensagens")
      .update({ status: NOME_MSG[st.status], ...(st.status === "failed" ? { erro: st.errorCode || "meta_falhou" } : {}) })
      .eq("wamid", st.messageId).in("status", ORDEM_MSG[st.status]);
  }, async (m) => {
    try { await guardarEntrada(config, m); } catch (e) { console.error("entrada", String(e).slice(0, 120)); }
  });
});
