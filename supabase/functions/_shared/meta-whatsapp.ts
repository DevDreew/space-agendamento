// Integração oficial Meta WhatsApp (Cloud API).
// Este módulo não guarda segredos: tudo vem de variáveis de ambiente da Edge Function.

export type MetaConfig = {
  enabled: boolean;
  accessToken: string;
  phoneNumberId: string;
  appSecret: string;
  verifyToken: string;
  graphVersion: string;
  barberTemplateApproved: boolean;
  clientConfirmedTemplateApproved: boolean;
  clientCancelledTemplateApproved: boolean;
  clientCancelledTemplateHasButton: boolean;
  barberCancelTemplateApproved: boolean;
  clientReminderTemplateApproved: boolean;
  barberDeliveryNotice: boolean;
  barberDeliveryTemplateApproved: boolean;
  inboxAutoReply: boolean;
};

export type BookingLike = {
  id: string;
  barber_id: string;
  day: string;
  start_min: number;
  svc_name?: string;
  client_name?: string;
  client_phone?: string;
  manage_token?: string;
  whatsapp_opt_in?: boolean;
};

export type ShopLike = {
  id: string;
  slug: string;
  name: string;
  config?: {
    whatsapp?: string;
    whatsapp_opt_in?: boolean;
    barbers?: Array<{
      id: string;
      name?: string;
      whatsapp?: string;
      whatsapp_opt_in?: boolean;
    }>;
  };
};

const truthy = (v: unknown) => ["1", "true", "sim", "yes"].includes(String(v || "").trim().toLowerCase());

export function metaConfig(env: Record<string, string | undefined>): MetaConfig {
  return {
    // Desligado por padrão: só liga depois de templates aprovados, migração aplicada
    // e segredos cadastrados no Supabase.
    enabled: truthy(env.META_WHATSAPP_ENABLED),
    accessToken: String(env.META_WHATSAPP_ACCESS_TOKEN || env.WHATSAPP_ACCESS_TOKEN || "").trim(),
    phoneNumberId: String(env.META_WHATSAPP_PHONE_NUMBER_ID || env.WHATSAPP_PHONE_NUMBER_ID || "").trim(),
    appSecret: String(env.META_WHATSAPP_APP_SECRET || "").trim(),
    verifyToken: String(env.META_WHATSAPP_VERIFY_TOKEN || "").trim(),
    graphVersion: String(env.META_GRAPH_VERSION || "v22.0").trim().replace(/^\/+|\/+$/g, ""),
    barberTemplateApproved: truthy(env.META_WHATSAPP_BARBER_TEMPLATE_APPROVED),
    clientConfirmedTemplateApproved: truthy(env.META_WHATSAPP_CLIENT_CONFIRMED_TEMPLATE_APPROVED),
    clientCancelledTemplateApproved: truthy(env.META_WHATSAPP_CLIENT_CANCELLED_TEMPLATE_APPROVED),
    clientCancelledTemplateHasButton: truthy(env.META_WHATSAPP_CLIENT_CANCELLED_TEMPLATE_HAS_BUTTON),
    barberCancelTemplateApproved: truthy(env.META_WHATSAPP_BARBER_CANCEL_TEMPLATE_APPROVED),
    clientReminderTemplateApproved: truthy(env.META_WHATSAPP_CLIENT_REMINDER_TEMPLATE_APPROVED),
    // Aviso de volta ao barbeiro (confirmação entregue / não chegou). Ligado por padrão;
    // META_WHATSAPP_AVISO_ENTREGA=false desliga sem publicar código.
    barberDeliveryNotice: String(env.META_WHATSAPP_AVISO_ENTREGA ?? "true").trim().toLowerCase() !== "false",
    // Modelos confirmacao_entregue_barbeiro e confirmacao_nao_chegou_barbeiro: chegam mesmo com a
    // conversa do barbeiro fechada (texto livre só vale 24 h). Só ligar depois de aprovados na Meta.
    barberDeliveryTemplateApproved: truthy(env.META_WHATSAPP_BARBER_DELIVERY_TEMPLATE_APPROVED),
    // Chamado do WhatsApp só abre com um toque (link do site ou botão "Abrir chamado"). A resposta automática
    // ("Recebemos sua mensagem") sai uma vez por chamado novo; META_WHATSAPP_AUTO_RESPOSTA=false desliga.
    inboxAutoReply: String(env.META_WHATSAPP_AUTO_RESPOSTA ?? "true").trim().toLowerCase() !== "false",
  };
}

export function metaReady(c: MetaConfig) {
  return !!(c.enabled && c.accessToken && c.phoneNumberId);
}

/** Normaliza celular brasileiro para o formato da Meta: 55 + DDD + 9 + 8 dígitos. */
export function normalizePhoneBR(value: unknown): string {
  let d = String(value || "").replace(/\D/g, "");
  if (d.length >= 12 && d.startsWith("55")) d = d.slice(2);
  if (d.length >= 11 && d.startsWith("0")) d = d.replace(/^0+/, "");
  if (d.length === 9) d = "11" + d;
  if (d.length === 10 && /^[6-9]/.test(d[2])) d = d.slice(0, 2) + "9" + d.slice(2);
  return /^[1-9][1-9]9\d{8}$/.test(d) ? "55" + d : "";
}

export function samePhoneBR(a: unknown, b: unknown) {
  const x = normalizePhoneBR(a);
  return !!x && x === normalizePhoneBR(b);
}

export function formatPhoneBR(value: unknown) {
  const d = normalizePhoneBR(value).slice(2);
  return d ? `(${d.slice(0, 2)}) ${d.slice(2, 7)}-${d.slice(7)}` : String(value || "");
}

export const dateBR = (day: string) => String(day || "").split("-").reverse().join("/");
export const timeBR = (minutes: number) =>
  String(Math.floor(minutes / 60)).padStart(2, "0") + ":" + String(minutes % 60).padStart(2, "0");

const textParam = (text: unknown) => ({ type: "text", text: String(text ?? "").slice(0, 1024) || "-" });
const bodyParams = (values: unknown[]) => [{ type: "body", parameters: values.map(textParam) }];

export function barberDecisionPayload(bookingId: string, action: "confirm" | "refuse") {
  return `booking:${action}:${bookingId}`;
}

export function parseBarberDecisionPayload(payload: unknown) {
  const m = String(payload || "").match(/^booking:(confirm|refuse):([0-9a-f]{8}-[0-9a-f]{4}-[1-5][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12})$/i);
  return m ? { action: m[1] as "confirm" | "refuse", bookingId: m[2].toLowerCase() } : null;
}

/** Sufixo do botão dinâmico: a base aprovada é https://dreewsolution.vercel.app/ */
export function rescheduleSuffix(shop: ShopLike, booking: BookingLike) {
  const slug = String(shop.slug || "").replace(/[^a-z0-9-]/gi, "").toLowerCase();
  const token = String(booking.manage_token || "");
  if (!slug || !/^[0-9a-f-]{36}$/i.test(token)) return slug;
  return `${slug}?agendamento=${encodeURIComponent(token)}`;
}

export function barberTemplatePayload(to: string, booking: BookingLike) {
  return {
    messaging_product: "whatsapp",
    recipient_type: "individual",
    to,
    type: "template",
    template: {
      name: "novo_agendamento_barbeiro",
      language: { code: "pt_BR" },
      components: [
        ...bodyParams([
          booking.client_name,
          booking.svc_name,
          dateBR(booking.day),
          timeBR(booking.start_min),
          formatPhoneBR(booking.client_phone),
        ]),
        {
          type: "button",
          sub_type: "quick_reply",
          index: "0",
          parameters: [{ type: "payload", payload: barberDecisionPayload(booking.id, "confirm") }],
        },
        {
          type: "button",
          sub_type: "quick_reply",
          index: "1",
          parameters: [{ type: "payload", payload: barberDecisionPayload(booking.id, "refuse") }],
        },
      ],
    },
  };
}

/** Cliente cancelou: avisa o barbeiro (modelo aviso_cancelamento_barbeiro, sem botão). */
export function barberCancelPayload(to: string, booking: BookingLike) {
  return {
    messaging_product: "whatsapp",
    recipient_type: "individual",
    to,
    type: "template",
    template: {
      name: "aviso_cancelamento_barbeiro",
      language: { code: "pt_BR" },
      components: bodyParams([booking.client_name, booking.svc_name, dateBR(booking.day), timeBR(booking.start_min)]),
    },
  };
}

/** Lembrete da véspera para o cliente (modelo lembrete_agendamento_cliente, botão Remarcar horário). */
export function clientReminderPayload(to: string, shop: ShopLike, booking: BookingLike) {
  const primeiro = String(booking.client_name || "").trim().split(/\s+/)[0] || booking.client_name;
  return {
    messaging_product: "whatsapp",
    recipient_type: "individual",
    to,
    type: "template",
    template: {
      name: "lembrete_agendamento_cliente",
      language: { code: "pt_BR" },
      components: [
        ...bodyParams([primeiro, shop.name, booking.svc_name, dateBR(booking.day), timeBR(booking.start_min)]),
        { type: "button", sub_type: "url", index: "0", parameters: [textParam(rescheduleSuffix(shop, booking))] },
      ],
    },
  };
}

export function clientTemplatePayload(
  to: string,
  shop: ShopLike,
  booking: BookingLike,
  kind: "confirmed" | "cancelled",
  cancelledHasButton = false,
) {
  const components: unknown[] = bodyParams([
    booking.client_name,
    shop.name,
    booking.svc_name,
    dateBR(booking.day),
    timeBR(booking.start_min),
  ]);
  if (kind === "confirmed" || cancelledHasButton) {
    components.push({
      type: "button",
      sub_type: "url",
      index: "0",
      parameters: [textParam(rescheduleSuffix(shop, booking))],
    });
  }
  return {
    messaging_product: "whatsapp",
    recipient_type: "individual",
    to,
    type: "template",
    template: {
      name: kind === "confirmed" ? "agendamento_confirmado_cliente" : "agendamento_cancelado_cliente_v",
      language: { code: "pt_BR" },
      components,
    },
  };
}

export function barberPhoneAndOptIn(shop: ShopLike, barberId: string) {
  const barber = (shop.config?.barbers || []).find((b) => b.id === barberId);
  const own = normalizePhoneBR(barber?.whatsapp);
  if (own) return { phone: own, optIn: barber?.whatsapp_opt_in !== false, source: "barber" as const };
  return {
    phone: normalizePhoneBR(shop.config?.whatsapp),
    optIn: shop.config?.whatsapp_opt_in !== false,
    source: "shop" as const,
  };
}

export function isAuthorizedBarberSender(shop: ShopLike, barberId: string, sender: unknown) {
  const target = barberPhoneAndOptIn(shop, barberId);
  return !!(target.phone && target.optIn && samePhoneBR(target.phone, sender));
}

/** Link wa.me que abre o WhatsApp do próprio barbeiro na conversa com o cliente. */
export function waMeLink(phone: unknown, text = "") {
  const n = normalizePhoneBR(phone);
  if (!n) return "";
  return `https://wa.me/${n}${text ? `?text=${encodeURIComponent(text)}` : ""}`;
}

/**
 * Aviso de volta ao barbeiro depois que a Meta informa o que aconteceu com a confirmação do cliente.
 * Texto livre (não é modelo): só chega se a conversa do barbeiro com o número do app estiver aberta
 * (até 24 h depois de ele tocar em Confirmar ou mandar qualquer mensagem). Fora disso a Meta recusa
 * e o painel continua mostrando o status.
 */
export function barberDeliveryText(shop: ShopLike, booking: BookingLike, kind: "entregue" | "falhou") {
  const primeiro = String(booking.client_name || "o cliente").trim().split(/\s+/)[0] || "o cliente";
  const quando = `${dateBR(booking.day)} às ${timeBR(booking.start_min)}`;
  if (kind === "entregue") {
    const link = waMeLink(booking.client_phone);
    return `✅ *Confirmação entregue*\n\n${primeiro} recebeu a confirmação de ${booking.svc_name || "atendimento"} no dia ${quando}.` +
      (link ? `\n\nQuer falar com ${primeiro} pelo seu WhatsApp? Toque aqui:\n${link}` : "");
  }
  const pronta = `Olá, ${primeiro}! Seu horário na ${shop.name} está confirmado: ${booking.svc_name || "atendimento"}, ${quando}. Te espero!`;
  const link = waMeLink(booking.client_phone, pronta);
  return `⚠️ *A confirmação não chegou*\n\nNão consegui entregar a confirmação para ${primeiro} (${booking.svc_name || "atendimento"}, ${quando}).` +
    (link ? `\n\nAvise pelo seu WhatsApp, a mensagem já vai pronta:\n${link}` : "");
}

/**
 * Mesmo aviso como modelo aprovado (Utilidade), para chegar fora da janela de 24 h.
 * confirmacao_entregue_barbeiro: {{1}} cliente, {{2}} serviço, {{3}} data, {{4}} horário.
 * confirmacao_nao_chegou_barbeiro: os mesmos e {{5}} telefone informado pelo cliente.
 */
export function barberDeliveryTemplatePayload(to: string, booking: BookingLike, kind: "entregue" | "falhou") {
  const primeiro = String(booking.client_name || "").trim().split(/\s+/)[0] || "Cliente";
  const base = [primeiro, booking.svc_name || "Atendimento", dateBR(booking.day), timeBR(booking.start_min)];
  return {
    messaging_product: "whatsapp",
    recipient_type: "individual",
    to,
    type: "template",
    template: {
      name: kind === "entregue" ? "confirmacao_entregue_barbeiro" : "confirmacao_nao_chegou_barbeiro",
      language: { code: "pt_BR" },
      components: bodyParams(kind === "entregue" ? base : [...base, formatPhoneBR(booking.client_phone) || "não informado"]),
    },
  };
}

/** Notificação do app (Web Push) para o barbeiro: chega sempre, sem depender da Meta. */
export function barberDeliveryPush(shop: ShopLike, booking: BookingLike, kind: "entregue" | "falhou") {
  const primeiro = String(booking.client_name || "Cliente").trim().split(/\s+/)[0] || "Cliente";
  const quando = `${dateBR(booking.day)} às ${timeBR(booking.start_min)}`;
  const url = `/${shop.slug}/painel#hoje`;
  const tag = "entrega-" + booking.id;
  return kind === "entregue"
    ? { title: `${primeiro} recebeu a confirmação`, body: `${booking.svc_name || "Atendimento"} · ${quando}. Chegou no WhatsApp do cliente.`, url, tag }
    : { title: `A confirmação de ${primeiro} não chegou`, body: `${booking.svc_name || "Atendimento"} · ${quando}. O número pode estar errado ou sem WhatsApp. Toque para avisar o cliente.`, url, tag };
}

export function textPayload(to: string, body: string) {
  return {
    messaging_product: "whatsapp",
    recipient_type: "individual",
    to,
    type: "text",
    text: { preview_url: false, body: body.slice(0, 4096) },
  };
}

export type SendResult =
  | { ok: true; messageId: string; messageStatus?: string }
  | { ok: false; status: number; error: string; definite: boolean };

export async function sendMetaTemplate(
  config: MetaConfig,
  payload: unknown,
  fetchFn: typeof fetch = fetch,
): Promise<SendResult> {
  if (!metaReady(config)) return { ok: false, status: 0, error: "meta_nao_configurada", definite: true };
  try {
    const response = await fetchFn(
      `https://graph.facebook.com/${config.graphVersion}/${encodeURIComponent(config.phoneNumberId)}/messages`,
      {
        method: "POST",
        headers: {
          Authorization: `Bearer ${config.accessToken}`,
          "Content-Type": "application/json",
        },
        body: JSON.stringify(payload),
      },
    );
    const data = await response.json().catch(() => ({}));
    if (!response.ok) {
      const code = data?.error?.code ? `meta_${data.error.code}` : `meta_http_${response.status}`;
      return { ok: false, status: response.status, error: code, definite: response.status < 500 };
    }
    const ms = data?.messages?.[0]?.message_status;
    return ms ? { ok: true, messageId: String(data?.messages?.[0]?.id || ""), messageStatus: String(ms) } : { ok: true, messageId: String(data?.messages?.[0]?.id || "") };
  } catch {
    // Erro de rede é ambíguo: a Meta pode ter aceitado. Não reenviar automaticamente.
    return { ok: false, status: 0, error: "meta_rede", definite: false };
  }
}

export type WebhookDecisionEvent = {
  messageId: string;
  from: string;
  action: "confirm" | "refuse";
  bookingId: string;
};

export function extractDecisionEvents(body: any): WebhookDecisionEvent[] {
  const events: WebhookDecisionEvent[] = [];
  for (const entry of body?.entry || []) {
    for (const change of entry?.changes || []) {
      for (const message of change?.value?.messages || []) {
        const payload = message?.button?.payload || message?.interactive?.button_reply?.id || "";
        const parsed = parseBarberDecisionPayload(payload);
        if (!parsed || !message?.id || !message?.from) continue;
        events.push({
          messageId: String(message.id),
          from: String(message.from),
          action: parsed.action,
          bookingId: parsed.bookingId,
        });
      }
    }
  }
  return events;
}

export type WebhookStatusEvent = {
  messageId: string;
  status: "sent" | "delivered" | "read" | "failed";
  at: string; // ISO, horário informado pela Meta
  errorCode: string | null;
};

/** Recibos de entrega que a Meta manda no campo `messages` (value.statuses). */
export function extractStatusEvents(body: any): WebhookStatusEvent[] {
  const events: WebhookStatusEvent[] = [];
  for (const entry of body?.entry || []) {
    for (const change of entry?.changes || []) {
      for (const s of change?.value?.statuses || []) {
        const status = String(s?.status || "");
        if (!s?.id || !["sent", "delivered", "read", "failed"].includes(status)) continue;
        const ts = Number(s?.timestamp);
        events.push({
          messageId: String(s.id),
          status: status as WebhookStatusEvent["status"],
          at: new Date(Number.isFinite(ts) && ts > 0 ? ts * 1000 : Date.now()).toISOString(),
          errorCode: s?.errors?.[0]?.code ? `meta_${s.errors[0].code}` : null,
        });
      }
    }
  }
  return events;
}

export type WebhookInboundMessage = {
  messageId: string;
  from: string; // só dígitos, como a Meta manda (ex.: 5511...)
  name: string; // nome do perfil do WhatsApp, se a Meta mandar
  kind: string; // text, audio, image, video, document, sticker, location, contacts...
  text: string; // texto escrito ou uma descrição curta do que foi enviado
  openTicket?: boolean; // tocou no botão "Abrir chamado"
  at: string; // ISO
};

const INBOUND_LABEL: Record<string, string> = {
  audio: "[Mandou um áudio. O app não toca áudio: peça para escrever.]",
  voice: "[Mandou um áudio. O app não toca áudio: peça para escrever.]",
  image: "[Mandou uma foto.]",
  video: "[Mandou um vídeo.]",
  document: "[Mandou um arquivo.]",
  sticker: "[Mandou uma figurinha.]",
  location: "[Mandou uma localização.]",
  contacts: "[Mandou um contato.]",
};

/**
 * Mensagens que alguém escreveu para o número do app (não são toques em Confirmar/Recusar).
 * Reações, avisos do sistema e mensagens sem remetente são ignorados.
 */
export function extractInboundMessages(body: any): WebhookInboundMessage[] {
  const out: WebhookInboundMessage[] = [];
  for (const entry of body?.entry || []) {
    for (const change of entry?.changes || []) {
      const value = change?.value || {};
      const names = new Map<string, string>();
      for (const c of value?.contacts || []) {
        if (c?.wa_id) names.set(String(c.wa_id), String(c?.profile?.name || "").slice(0, 80));
      }
      for (const m of value?.messages || []) {
        if (!m?.id || !m?.from) continue;
        const kind = String(m?.type || "");
        if (["reaction", "system", "unsupported", "request_welcome", "ephemeral"].includes(kind)) continue;
        // Toque em botão de Confirmar/Recusar já é tratado como decisão.
        const payload = m?.button?.payload || m?.interactive?.button_reply?.id || "";
        if (parseBarberDecisionPayload(payload)) continue;
        const openTicket = payload === ABRIR_CHAMADO_ID;
        let text = "";
        if (kind === "text") text = String(m?.text?.body || "");
        else if (kind === "button") text = String(m?.button?.text || "");
        else if (kind === "interactive") text = String(m?.interactive?.button_reply?.title || m?.interactive?.list_reply?.title || "");
        else {
          const legenda = String(m?.[kind]?.caption || "").trim();
          text = (INBOUND_LABEL[kind] || `[Mandou uma mensagem do tipo ${kind || "desconhecido"}.]`) + (legenda ? ` ${legenda}` : "");
        }
        text = text.trim().slice(0, 4000);
        if (!text) continue;
        const ts = Number(m?.timestamp);
        out.push({
          messageId: String(m.id),
          from: String(m.from).replace(/\D/g, ""),
          name: names.get(String(m.from)) || "",
          kind,
          text,
          ...(openTicket ? { openTicket } : {}),
          at: new Date(Number.isFinite(ts) && ts > 0 ? ts * 1000 : Date.now()).toISOString(),
        });
      }
    }
  }
  return out;
}

/** Botão que a pessoa toca para abrir o chamado. Robô e resposta automática de outra empresa não tocam. */
export const ABRIR_CHAMADO_ID = "chamado:abrir";
export const CHAMADO_CONVITE =
  "Olá! Aqui é a DreewSolution, o app de agendamento. Para falar com a nossa equipe ou fazer uma reclamação, toque em Abrir chamado. " +
  "Se for sobre um horário, fale direto com a sua barbearia.";

export function inviteTicketPayload(to: string) {
  return {
    messaging_product: "whatsapp",
    recipient_type: "individual",
    to,
    type: "interactive",
    interactive: {
      type: "button",
      body: { text: CHAMADO_CONVITE },
      action: { buttons: [{ type: "reply", reply: { id: ABRIR_CHAMADO_ID, title: "Abrir chamado" } }] },
    },
  };
}

/** Textos prontos dos links do site: quem chega com eles tocou em "Contato" ou "WhatsApp" numa página nossa. */
const TEXTOS_DO_SITE = [
  "ola! vim pelo site da dreewsolution",
  "ola! quero saber mais sobre o app de agendamento",
  "ola! quero fazer um pedido sobre meus dados",
];
export function cameFromSite(text: unknown) {
  const t = String(text || "").normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/\s+/g, " ").trim().toLowerCase();
  return TEXTOS_DO_SITE.some((x) => t.startsWith(x));
}

/** Resposta automática, uma vez por chamado novo (texto livre: a conversa acabou de abrir). */
export const INBOX_AUTO_REPLY =
  "Olá! Aqui é a DreewSolution. Recebemos sua mensagem e vamos responder por aqui o quanto antes. " +
  "Se for sobre um horário, fale direto com a sua barbearia pelo link de agendamento.";

/** A Meta só aceita texto livre até 24 h depois da última mensagem da pessoa. */
export function inboxWindowOpen(lastInboundAt: string | null | undefined, now = Date.now()) {
  if (!lastInboundAt) return false;
  const t = Date.parse(lastInboundAt);
  return Number.isFinite(t) && now - t < 24 * 60 * 60 * 1000 - 60 * 1000;
}

function timingSafeEqual(a: string, b: string) {
  const x = new TextEncoder().encode(a);
  const y = new TextEncoder().encode(b);
  let diff = x.length ^ y.length;
  const len = Math.max(x.length, y.length);
  for (let i = 0; i < len; i++) diff |= (x[i] || 0) ^ (y[i] || 0);
  return diff === 0;
}

export async function verifyMetaSignature(rawBody: string, signature: string | null, appSecret: string) {
  if (!appSecret || !signature?.startsWith("sha256=")) return false;
  const key = await crypto.subtle.importKey(
    "raw",
    new TextEncoder().encode(appSecret),
    { name: "HMAC", hash: "SHA-256" },
    false,
    ["sign"],
  );
  const digest = await crypto.subtle.sign("HMAC", key, new TextEncoder().encode(rawBody));
  const hex = [...new Uint8Array(digest)].map((b) => b.toString(16).padStart(2, "0")).join("");
  return timingSafeEqual(signature.slice(7).toLowerCase(), hex);
}

export type DecideResult = {
  changed?: boolean;
  duplicate?: boolean;
  ignored?: boolean;
  reason?: string;
  status?: string;
};

export async function handleMetaWebhook(
  request: Request,
  config: MetaConfig,
  decide: (event: WebhookDecisionEvent) => Promise<DecideResult>,
  onStatus?: (event: WebhookStatusEvent) => Promise<void>,
  onMessage?: (event: WebhookInboundMessage) => Promise<void>,
) {
  const url = new URL(request.url);
  if (request.method === "GET") {
    const mode = url.searchParams.get("hub.mode");
    const token = url.searchParams.get("hub.verify_token") || "";
    const challenge = url.searchParams.get("hub.challenge") || "";
    if (mode === "subscribe" && config.verifyToken && timingSafeEqual(token, config.verifyToken)) {
      return new Response(challenge, { status: 200, headers: { "Content-Type": "text/plain" } });
    }
    return new Response("forbidden", { status: 403 });
  }
  if (request.method !== "POST") return new Response("method not allowed", { status: 405 });
  if (!config.enabled) return Response.json({ ok: true, ignored: "disabled" });
  if (!config.appSecret) return Response.json({ ok: false, error: "app_secret_missing" }, { status: 503 });

  const raw = await request.text();
  const valid = await verifyMetaSignature(raw, request.headers.get("x-hub-signature-256"), config.appSecret);
  if (!valid) {
    // Diagnóstico sem expor segredo: só tamanhos e se o cabeçalho veio.
    console.error("assinatura_invalida", JSON.stringify({ secretLen: config.appSecret.length, temHeader: !!request.headers.get("x-hub-signature-256"), bodyLen: raw.length }));
    return Response.json({ ok: false, error: "invalid_signature" }, { status: 401 });
  }

  let body: any;
  try {
    body = JSON.parse(raw);
  } catch {
    return Response.json({ ok: false, error: "invalid_json" }, { status: 400 });
  }
  const results: DecideResult[] = [];
  for (const event of extractDecisionEvents(body)) results.push(await decide(event));
  let statuses = 0;
  if (onStatus) {
    for (const event of extractStatusEvents(body)) {
      try { await onStatus(event); statuses++; } catch { /* recibo é só registro: nunca derruba o webhook */ }
    }
  }
  let inbound = 0;
  if (onMessage) {
    for (const event of extractInboundMessages(body)) {
      try { await onMessage(event); inbound++; } catch { /* guardar a mensagem nunca derruba o webhook */ }
    }
  }
  return Response.json({ ok: true, processed: results.length, results, statuses, inbound });
}
