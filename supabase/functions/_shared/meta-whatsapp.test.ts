import test from "node:test";
import assert from "node:assert/strict";
import {
  barberDeliveryPush,
  barberDeliveryTemplatePayload,
  barberPhoneAndOptIn,
  barberCancelPayload,
  barberTemplatePayload,
  clientReminderPayload,
  clientTemplatePayload,
  extractDecisionEvents,
  cameFromSite,
  inviteTicketPayload,
  extractInboundMessages,
  inboxWindowOpen,
  extractStatusEvents,
  handleMetaWebhook,
  isAuthorizedBarberSender,
  metaConfig,
  normalizePhoneBR,
  parseBarberDecisionPayload,
  rescheduleSuffix,
  sendMetaTemplate,
  verifyMetaSignature,
} from "./meta-whatsapp.ts";

const booking = {
  id: "123e4567-e89b-42d3-a456-426614174000",
  barber_id: "bryan",
  day: "2026-12-20",
  start_min: 870,
  svc_name: "Corte degradê",
  client_name: "João Silva",
  client_phone: "11999999999",
  manage_token: "223e4567-e89b-42d3-a456-426614174001",
  whatsapp_opt_in: true,
};
const shop = {
  id: "shop-1",
  slug: "barbearia-bryan",
  name: "Barbearia Bryan",
  config: {
    whatsapp: "11988887777",
    barbers: [{ id: "bryan", name: "Bryan", whatsapp: "(11) 97777-6666" }],
  },
};

test("normaliza celular brasileiro e rejeita fixo/inválido", () => {
  assert.equal(normalizePhoneBR("(11) 99999-9999"), "5511999999999");
  assert.equal(normalizePhoneBR("+55 11 99999-9999"), "5511999999999");
  assert.equal(normalizePhoneBR("1133334444"), "");
  assert.equal(normalizePhoneBR("123"), "");
});

test("payload do barbeiro tem 5 variáveis e payloads seguros por booking", () => {
  const p: any = barberTemplatePayload("5511977776666", booking);
  assert.equal(p.template.name, "novo_agendamento_barbeiro");
  assert.deepEqual(
    p.template.components[0].parameters.map((x: any) => x.text),
    ["João Silva", "Corte degradê", "20/12/2026", "14:30", "(11) 99999-9999"],
  );
  assert.equal(p.template.components[1].parameters[0].payload, `booking:confirm:${booking.id}`);
  assert.equal(p.template.components[2].parameters[0].payload, `booking:refuse:${booking.id}`);
  assert.deepEqual(parseBarberDecisionPayload(`booking:refuse:${booking.id}`), {
    action: "refuse",
    bookingId: booking.id,
  });
  assert.equal(parseBarberDecisionPayload("booking:confirm:123"), null);
});

test("payload do cliente confirmado usa slug + manage_token no botão dinâmico", () => {
  assert.equal(rescheduleSuffix(shop, booking), `barbearia-bryan?agendamento=${booking.manage_token}`);
  const p: any = clientTemplatePayload("5511999999999", shop, booking, "confirmed");
  assert.equal(p.template.name, "agendamento_confirmado_cliente");
  assert.deepEqual(
    p.template.components[0].parameters.map((x: any) => x.text),
    ["João Silva", "Barbearia Bryan", "Corte degradê", "20/12/2026", "14:30"],
  );
  assert.equal(p.template.components[1].sub_type, "url");
  assert.equal(p.template.components[1].parameters[0].text, `barbearia-bryan?agendamento=${booking.manage_token}`);
});

test("cancelamento só inclui botão se o template criado tiver botão", () => {
  const sem: any = clientTemplatePayload("5511999999999", shop, booking, "cancelled", false);
  const com: any = clientTemplatePayload("5511999999999", shop, booking, "cancelled", true);
  assert.equal(sem.template.name, "agendamento_cancelado_cliente_v");
  assert.equal(sem.template.components.length, 1);
  assert.equal(com.template.components.length, 2);
});

test("opt-in do barbeiro: cadastro antigo vale, false bloqueia", () => {
  assert.equal(barberPhoneAndOptIn(shop, "bryan").optIn, true);
  assert.equal(isAuthorizedBarberSender(shop, "bryan", "5511977776666"), true);
  assert.equal(isAuthorizedBarberSender(shop, "bryan", "5511966665555"), false);
  const optedOut = structuredClone(shop);
  optedOut.config.barbers[0].whatsapp_opt_in = false;
  assert.equal(isAuthorizedBarberSender(optedOut, "bryan", "5511977776666"), false);
});

test("config nasce desligada e templates não aprovados", () => {
  const c = metaConfig({});
  assert.equal(c.enabled, false);
  assert.equal(c.barberTemplateApproved, false);
  assert.equal(c.clientConfirmedTemplateApproved, false);
  assert.equal(c.clientCancelledTemplateApproved, false);
});

test("envio usa mock local, sem rede real", async () => {
  let seen: any;
  const fakeFetch = async (url: string, init: any) => {
    seen = { url, init };
    return new Response(JSON.stringify({ messages: [{ id: "wamid.teste" }] }), { status: 200 });
  };
  const c = metaConfig({
    META_WHATSAPP_ENABLED: "true",
    META_WHATSAPP_ACCESS_TOKEN: "token-de-teste",
    META_WHATSAPP_PHONE_NUMBER_ID: "1474428482425185",
  });
  const r = await sendMetaTemplate(c, { hello: "world" }, fakeFetch as typeof fetch);
  assert.deepEqual(r, { ok: true, messageId: "wamid.teste" });
  assert.match(seen.url, /graph\.facebook\.com\/v22\.0\/1474428482425185\/messages$/);
  assert.equal(seen.init.headers.Authorization, "Bearer token-de-teste");
});

test("webhook GET verifica token e devolve challenge", async () => {
  const c = metaConfig({ META_WHATSAPP_VERIFY_TOKEN: "verify-teste" });
  const ok = await handleMetaWebhook(
    new Request("https://example.test/hook?hub.mode=subscribe&hub.verify_token=verify-teste&hub.challenge=abc123"),
    c,
    async () => ({}),
  );
  assert.equal(ok.status, 200);
  assert.equal(await ok.text(), "abc123");
  const bad = await handleMetaWebhook(
    new Request("https://example.test/hook?hub.mode=subscribe&hub.verify_token=errado&hub.challenge=abc123"),
    c,
    async () => ({}),
  );
  assert.equal(bad.status, 403);
});

async function signedRequest(body: unknown, secret: string) {
  const raw = JSON.stringify(body);
  const key = await crypto.subtle.importKey("raw", new TextEncoder().encode(secret), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  const digest = await crypto.subtle.sign("HMAC", key, new TextEncoder().encode(raw));
  const hex = [...new Uint8Array(digest)].map((b) => b.toString(16).padStart(2, "0")).join("");
  return {
    raw,
    request: new Request("https://example.test/hook", {
      method: "POST",
      headers: { "Content-Type": "application/json", "x-hub-signature-256": `sha256=${hex}` },
      body: raw,
    }),
  };
}

test("webhook POST valida assinatura e extrai quick reply", async () => {
  const body = {
    entry: [{ changes: [{ value: { messages: [{ id: "wamid.1", from: "5511977776666", button: { payload: `booking:confirm:${booking.id}` } }] } }] }],
  };
  assert.deepEqual(extractDecisionEvents(body), [{
    messageId: "wamid.1",
    from: "5511977776666",
    action: "confirm",
    bookingId: booking.id,
  }]);
  const { raw, request } = await signedRequest(body, "app-secret-teste");
  assert.equal(await verifyMetaSignature(raw, request.headers.get("x-hub-signature-256"), "app-secret-teste"), true);
  const c = metaConfig({ META_WHATSAPP_ENABLED: "true", META_WHATSAPP_APP_SECRET: "app-secret-teste" });
  const seen: unknown[] = [];
  const response = await handleMetaWebhook(request, c, async (event) => {
    seen.push(event);
    return { changed: true, status: "confirmado" };
  });
  assert.equal(response.status, 200);
  assert.equal(seen.length, 1);
});

test("webhook POST rejeita assinatura errada e não decide", async () => {
  const c = metaConfig({ META_WHATSAPP_ENABLED: "true", META_WHATSAPP_APP_SECRET: "segredo" });
  let called = false;
  const response = await handleMetaWebhook(
    new Request("https://example.test/hook", {
      method: "POST",
      headers: { "x-hub-signature-256": "sha256=00" },
      body: "{}",
    }),
    c,
    async () => { called = true; return {}; },
  );
  assert.equal(response.status, 401);
  assert.equal(called, false);
});

test("aviso de cancelamento ao barbeiro: 4 variáveis, sem botão", () => {
  const p: any = barberCancelPayload("5511977776666", booking);
  assert.equal(p.template.name, "aviso_cancelamento_barbeiro");
  assert.deepEqual(p.template.components[0].parameters.map((x: any) => x.text), ["João Silva", "Corte degradê", "20/12/2026", "14:30"]);
  assert.equal(p.template.components.length, 1);
});

test("lembrete ao cliente: 5 variáveis e botão Remarcar com slug + token", () => {
  const p: any = clientReminderPayload("5511999999999", shop, booking);
  assert.equal(p.template.name, "lembrete_agendamento_cliente");
  assert.deepEqual(p.template.components[0].parameters.map((x: any) => x.text), ["João", "Barbearia Bryan", "Corte degradê", "20/12/2026", "14:30"]);
  assert.equal(p.template.components[1].parameters[0].text, `barbearia-bryan?agendamento=${booking.manage_token}`);
});

test("flags novas nascem desligadas", () => {
  const c = metaConfig({});
  assert.equal(c.barberCancelTemplateApproved, false);
  assert.equal(c.clientReminderTemplateApproved, false);
});

test("extractStatusEvents lê recibos de entrega com o horário da Meta", () => {
  const body = { entry: [{ changes: [{ value: { statuses: [
    { id: "wamid.A", status: "sent", timestamp: "1797538800" },
    { id: "wamid.A", status: "delivered", timestamp: "1797538802" },
    { id: "wamid.B", status: "failed", timestamp: "1797538803", errors: [{ code: 131026 }] },
    { id: "wamid.C", status: "deleted", timestamp: "1797538804" },
  ] } }] }] };
  const ev = extractStatusEvents(body);
  assert.equal(ev.length, 3);
  assert.equal(ev[1].status, "delivered");
  assert.equal(ev[1].at, new Date(1797538802000).toISOString());
  assert.equal(ev[2].errorCode, "meta_131026");
  assert.equal(extractDecisionEvents(body).length, 0);
});

test("sendMetaTemplate devolve o message_status da Meta (accepted/held)", async () => {
  const cfg = metaConfig({ META_WHATSAPP_ENABLED: "true", META_WHATSAPP_ACCESS_TOKEN: "x", META_WHATSAPP_PHONE_NUMBER_ID: "1" });
  const f = (async () => new Response(JSON.stringify({ messages: [{ id: "wamid.1", message_status: "held_for_quality_assessment" }] }), { status: 200 })) as unknown as typeof fetch;
  const r = await sendMetaTemplate(cfg, {}, f);
  assert.equal(r.ok, true);
  assert.equal((r as any).messageStatus, "held_for_quality_assessment");
});

test("mensagem escrita para o número do app vira entrada; botão de decisão e reação não", () => {
  const body = { entry: [{ changes: [{ value: {
    contacts: [{ wa_id: "5511912345678", profile: { name: "Carlos" } }],
    messages: [
      { id: "w1", from: "5511912345678", timestamp: "1766000000", type: "text", text: { body: "  Quero saber do plano  " } },
      { id: "w2", from: "5511912345678", type: "audio", audio: { id: "a" } },
      { id: "w3", from: "5511912345678", type: "image", image: { caption: "minha fachada" } },
      { id: "w4", from: "5511912345678", type: "reaction", reaction: { emoji: "👍" } },
      { id: "w5", from: "5511912345678", type: "button", button: { payload: "booking:confirm:11111111-1111-4111-8111-111111111111", text: "Confirmar" } },
      { id: "w6", from: "5511912345678", type: "text", text: { body: "   " } },
    ],
  } }] }] };
  const m = extractInboundMessages(body);
  assert.deepEqual(m.map((x) => x.messageId), ["w1", "w2", "w3"]);
  assert.equal(m[0].text, "Quero saber do plano");
  assert.equal(m[0].name, "Carlos");
  assert.equal(m[0].at, new Date(1766000000 * 1000).toISOString());
  assert.match(m[1].text, /áudio/);
  assert.match(m[2].text, /foto.*minha fachada/);
});

test("janela de 24 h para responder", () => {
  const agora = Date.parse("2026-12-20T12:00:00Z");
  assert.equal(inboxWindowOpen("2026-12-20T00:00:00Z", agora), true);
  assert.equal(inboxWindowOpen("2026-12-19T12:00:30Z", agora), false); // menos de 1 min de folga
  assert.equal(inboxWindowOpen("2026-12-19T11:00:00Z", agora), false);
  assert.equal(inboxWindowOpen(null, agora), false);
});

test("webhook chama onMessage só para mensagens escritas", async () => {
  const secret = "segredo-teste";
  const corpo = JSON.stringify({ entry: [{ changes: [{ value: { messages: [
    { id: "x1", from: "5511912345678", type: "text", text: { body: "oi" } },
  ] } }] }] });
  const key = await crypto.subtle.importKey("raw", new TextEncoder().encode(secret), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  const sig = [...new Uint8Array(await crypto.subtle.sign("HMAC", key, new TextEncoder().encode(corpo)))].map((b) => b.toString(16).padStart(2, "0")).join("");
  const recebidas: string[] = [];
  const res = await handleMetaWebhook(
    new Request("https://x/y", { method: "POST", body: corpo, headers: { "x-hub-signature-256": "sha256=" + sig } }),
    { enabled: true, appSecret: secret } as any,
    async () => ({ ignored: true }),
    async () => {},
    async (m) => { recebidas.push(m.text); },
  );
  const j = await res.json();
  assert.equal(j.inbound, 1);
  assert.deepEqual(recebidas, ["oi"]);
});

test("aviso de entrega ao barbeiro como modelo aprovado e como notificação", () => {
  const b = { id: "b1", barber_id: "x", day: "2026-12-29", start_min: 600, svc_name: "Corte", client_name: "Ana Souza", client_phone: "11987654321" };
  const ok = barberDeliveryTemplatePayload("5511900000000", b, "entregue") as any;
  assert.equal(ok.template.name, "confirmacao_entregue_barbeiro");
  assert.deepEqual(ok.template.components[0].parameters.map((p: any) => p.text), ["Ana", "Corte", "29/12/2026", "10:00"]);
  const nao = barberDeliveryTemplatePayload("5511900000000", b, "falhou") as any;
  assert.equal(nao.template.name, "confirmacao_nao_chegou_barbeiro");
  assert.equal(nao.template.components[0].parameters[4].text, "(11) 98765-4321");
  assert.equal(metaConfig({}).barberDeliveryTemplateApproved, false);
  assert.equal(metaConfig({ META_WHATSAPP_BARBER_DELIVERY_TEMPLATE_APPROVED: "true" }).barberDeliveryTemplateApproved, true);
  const p = barberDeliveryPush({ id: "s", slug: "loja", name: "Loja" }, b, "falhou");
  assert.equal(p.url, "/loja/painel#hoje");
  assert.equal(p.tag, "entrega-b1");
  assert.match(p.title, /não chegou/);
});

test("chamado só abre com toque: botão e link do site", () => {
  const id = inviteTicketPayload("5511999999999").interactive.action.buttons[0].reply;
  assert.ok(id.title.length <= 20);
  const msg = (m: any) => extractInboundMessages({ entry: [{ changes: [{ value: { messages: [{ id: "w", from: "5511999999999", timestamp: "1766000000", ...m }] } }] }] })[0];
  assert.equal(msg({ type: "interactive", interactive: { type: "button_reply", button_reply: id } }).openTicket, true);
  assert.equal(msg({ type: "text", text: { body: "Abrir chamado" } }).openTicket, undefined);
  assert.equal(cameFromSite("Olá! Vim pelo site da DreewSolution e preciso de ajuda. Meu app travou"), true);
  assert.equal(cameFromSite("Olá! Quero saber mais sobre o app de agendamento."), true);
  assert.equal(cameFromSite("Olá! Quero fazer um pedido sobre meus dados."), true);
  assert.equal(cameFromSite("Olá! Tudo bem? A Oliveira Clean agora é BRABOS Studio Automotivo! Agende online"), false);
  assert.equal(cameFromSite(""), false);
});
