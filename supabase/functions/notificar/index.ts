// Envia notificações (Web Push) para barbeiro e cliente a cada mudança de agendamento,
// lembretes na véspera (18h de Brasília) e na manhã do dia (8h de Brasília).
import webpush from "npm:web-push@3.6.7";
import { createClient } from "npm:@supabase/supabase-js@2.45.4";
import {
  barberCancelPayload,
  barberPhoneAndOptIn,
  barberTemplatePayload,
  clientReminderPayload,
  clientTemplatePayload,
  metaConfig,
  metaReady,
  normalizePhoneBR,
  sendMetaTemplate,
} from "../_shared/meta-whatsapp.ts";

const sb = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!, { auth: { persistSession: false } });
let seg: Record<string, string> | null = null;
async function segredos() {
  if (!seg) {
    const { data, error } = await sb.rpc("segredos_notificacao");
    if (error) throw error;
    seg = data;
    webpush.setVapidDetails("mailto:contato@space-agendamento.app", seg!.vapid_publica, seg!.vapid_privada);
  }
  return seg!;
}
const hm = (m: number) => String(Math.floor(m / 60)).padStart(2, "0") + ":" + String(m % 60).padStart(2, "0");
const hojeBR = () => new Date(Date.now() - 3 * 3600e3).toISOString().slice(0, 10);
function quando(day: string) {
  const amanha = new Date(Date.parse(hojeBR() + "T12:00:00Z") + 864e5).toISOString().slice(0, 10);
  if (day === hojeBR()) return "hoje";
  if (day === amanha) return "amanhã";
  const d = new Date(day + "T12:00:00Z");
  return d.toLocaleDateString("pt-BR", { weekday: "short", day: "2-digit", month: "2-digit", timeZone: "UTC" }).replace(".", "");
}
type Sub = { id: string; endpoint: string; p256dh: string; auth: string };
async function enviar(subs: Sub[], msg: { title: string; body: string; url: string; tag?: string }) {
  let ok = 0;
  for (const s of subs) {
    try {
      await webpush.sendNotification({ endpoint: s.endpoint, keys: { p256dh: s.p256dh, auth: s.auth } }, JSON.stringify(msg), { TTL: 86400, urgency: "high" });
      ok++;
    } catch (e: any) {
      if (e?.statusCode === 404 || e?.statusCode === 410) await sb.from("push_subs").delete().eq("id", s.id);
      else console.error("push falhou", e?.statusCode, e?.body);
    }
  }
  return ok;
}
async function loja(id: string) {
  const { data } = await sb.from("shops").select("id,slug,name,config").eq("id", id).single();
  return data!;
}
// WhatsApp automático: sai só por um número próprio do app (chip do app no robô, ou Z-API). Nunca pelo WhatsApp pessoal do dono.
const brl = (v: number) => "R$ " + Number(v || 0).toFixed(2).replace(".", ",").replace(",00", "");
const dataBR = (d: string) => d.split("-").reverse().join("/");
const fone = (t: string) => String(t || "").replace(/^(\d{2})(\d{5})(\d{4})$/, "($1) $2-$3");
function telZap(t: string) {
  let d = String(t || "").replace(/\D/g, "");
  if (d.length >= 12 && d.startsWith("55")) d = d.slice(2);
  if (d.length === 9) d = "11" + d;
  return /^[1-9][1-9]9\d{8}$/.test(d) ? d : "";
}
// Cliente só recebe WhatsApp oficial nos fluxos com template aprovado e opt-in
// registrado no agendamento. Outros textos antigos continuam sem envio.
async function zapCliente(_tel: string, _texto: string) { return 0; }

const meta = () => metaConfig(Deno.env.toObject());

async function metaEnviarReservado(args: {
  dedupe: string;
  bookingId: string;
  tipo: "barbeiro" | "cliente";
  phone: string;
  template: string;
  payload: unknown;
}) {
  const config = meta();
  if (!metaReady(config)) return 0;
  const { data: reserva, error } = await sb.rpc("meta_whatsapp_reservar_envio", {
    p_dedupe: args.dedupe,
    p_booking_id: args.bookingId,
    p_tipo: args.tipo,
    p_telefone: args.phone,
    p_template: args.template,
  });
  if (error || !reserva?.reservado) {
    if (error) console.error("meta reserva falhou", error.code || "erro");
    return 0;
  }
  const result = await sendMetaTemplate(config, args.payload);
  await sb.from("meta_whatsapp_envios").update({
    status: result.ok ? "enviada" : result.definite ? "falhou" : "incerta",
    provider_message_id: result.ok ? result.messageId || null : null,
    meta_resposta: result.ok ? result.messageStatus || "sem_status" : null,
    erro: result.ok ? null : result.error,
    atualizado_em: new Date().toISOString(),
  }).eq("id", reserva.id);
  if (!result.ok) console.error("meta envio falhou", result.error);
  return result.ok ? 1 : 0;
}

async function metaBarbeiroNovo(shop: any, r: any) {
  const config = meta();
  if (!metaReady(config) || !config.barberTemplateApproved) return null; // null = usar caminho atual
  const target = barberPhoneAndOptIn(shop, r.barber_id);
  if (!target.phone || !target.optIn) return 0;
  return await metaEnviarReservado({
    dedupe: `barbeiro:novo:${r.id}:${r.day}:${r.start_min}`,
    bookingId: r.id,
    tipo: "barbeiro",
    phone: target.phone,
    template: "novo_agendamento_barbeiro",
    payload: barberTemplatePayload(target.phone, r),
  });
}

// Cliente cancelou: avisa o barbeiro pela Meta. null = modelo ainda não aprovado (usa o caminho antigo).
async function metaBarbeiroCancelou(shop: any, r: any) {
  const config = meta();
  if (!metaReady(config) || !config.barberCancelTemplateApproved) return null;
  const target = barberPhoneAndOptIn(shop, r.barber_id);
  if (!target.phone || !target.optIn) return 0;
  return await metaEnviarReservado({
    dedupe: `barbeiro:cancelou:${r.id}:${r.day}:${r.start_min}`,
    bookingId: r.id,
    tipo: "barbeiro",
    phone: target.phone,
    template: "aviso_cancelamento_barbeiro",
    payload: barberCancelPayload(target.phone, r),
  });
}

// Lembrete da véspera para o cliente pela Meta (só com opt-in e modelo aprovado).
async function metaLembrete(shop: any, r: any) {
  const config = meta();
  if (!metaReady(config) || !config.clientReminderTemplateApproved || r.whatsapp_opt_in !== true) return 0;
  const phone = normalizePhoneBR(r.client_phone);
  if (!phone) return 0;
  return await metaEnviarReservado({
    dedupe: `cliente:lembrete:${r.id}:${r.day}:${r.start_min}`,
    bookingId: r.id,
    tipo: "cliente",
    phone,
    template: "lembrete_agendamento_cliente",
    payload: clientReminderPayload(phone, shop, r),
  });
}

async function metaCliente(shop: any, r: any, kind: "confirmed" | "cancelled") {
  const config = meta();
  const approved = kind === "confirmed"
    ? config.clientConfirmedTemplateApproved
    : config.clientCancelledTemplateApproved;
  if (!metaReady(config) || !approved || r.whatsapp_opt_in !== true) return 0;
  const phone = normalizePhoneBR(r.client_phone);
  if (!phone) return 0;
  return await metaEnviarReservado({
    dedupe: `cliente:${kind}:${r.id}:${r.day}:${r.start_min}`,
    bookingId: r.id,
    tipo: "cliente",
    phone,
    template: kind === "confirmed" ? "agendamento_confirmado_cliente" : "agendamento_cancelado_cliente_v",
    payload: clientTemplatePayload(phone, shop, r, kind, config.clientCancelledTemplateHasButton),
  });
}
const linkZap = (tel: string) => { const d = String(tel || "").replace(/\D/g, "").replace(/^55(?=\d{10,11}$)/, ""); return d.length >= 10 ? `https://wa.me/55${d}` : ""; };

// Enquanto o app não tem número próprio, o robô só manda para o contato do dono (platform_config.contato_suporte).
async function numeroDono() {
  const { data } = await sb.from("platform_config").select("valor").eq("chave", "contato_suporte").maybeSingle();
  return telZap(String(data?.valor || ""));
}
// Número próprio do app (platform_config.zap_numero_app). Vazio = o robô ainda está no WhatsApp pessoal do dono.
async function numeroApp() {
  const { data: s } = await sb.rpc("segredos_notificacao");
  if (s?.zapi_instancia && s?.zapi_token) return true;
  const { data } = await sb.from("platform_config").select("valor").eq("chave", "zap_numero_app").maybeSingle();
  return String(data?.valor || "").replace(/\D/g, "").length >= 10;
}
// Anti-spam: nenhum número do app/dono envia WhatsApp (nem robô, nem Z-API). Fica conectado, mas calado.
// Quem conversa é só cliente e barbeiro: o barbeiro recebe pela notificação do app e responde do WhatsApp dele.
const ENVIA_ZAP = false;
async function zap(tel: string, texto: string) {
  if (!ENVIA_ZAP) return 0;
  await segredos();
  const { data: s } = await sb.rpc("segredos_notificacao"); // sempre a chave mais nova
  const n = telZap(tel);
  if (!s || !n) return 0;
  if (!s.zapi_instancia || !s.zapi_token) {
    // Sem Z-API: o robô envia pela fila. Enquanto ele estiver no WhatsApp pessoal do dono
    // (zap_numero_app vazio), só manda para o próprio dono. Com o chip do app, manda para todos.
    if (!s.robo_chave) return 0;
    if (!(await numeroApp()) && n !== (await numeroDono())) return 0;
    const { error } = await sb.from("zap_fila").insert({ phone: "55" + n, texto });
    if (error) { console.error("fila", error); return 0; }
    return 1;
  }
  try {
    const r = await fetch(`https://api.z-api.io/instances/${s.zapi_instancia}/token/${s.zapi_token}/send-text`, {
      method: "POST",
      headers: { "Content-Type": "application/json", "Client-Token": s.zapi_client || "" },
      body: JSON.stringify({ phone: "55" + n, message: texto }),
    });
    if (!r.ok) { console.error("zap falhou", r.status, await r.text()); return 0; }
    return 1;
  } catch (e) { console.error("zap erro", e); return 0; }
}
// Robô manda SÓ para o barbeiro (migração 015): a trava no banco bloqueia qualquer número que não seja de barbeiro cadastrado.
async function zapBarbeiro(shop: any, barberId: string, texto: string, bookingNovo?: any) {
  if (bookingNovo) {
    const viaMeta = await metaBarbeiroNovo(shop, bookingNovo);
    if (viaMeta !== null) return viaMeta; // Meta ligada: não duplica no robô local/Z-API
  }
  const n = telZap(zapDoBarbeiro(shop, barberId));
  if (!n) return 0;
  const { data, error } = await sb.from("zap_fila").insert({ phone: "55" + n, texto }).select("status").single();
  if (error) { console.error("fila barbeiro", error); return 0; }
  return data?.status === "pendente" ? 1 : 0;
}
// Anti-spam (boas práticas): cada aviso sai com palavras diferentes, em tom de conversa, e pede uma resposta.
const sorteia = (l: string[]) => l[Math.floor(Math.random() * l.length)];
const primeiroNome = (t: string) => { const p = String(t || "").trim().split(/\s+/)[0] || ""; return p ? p.charAt(0).toUpperCase() + p.slice(1).toLowerCase() : ""; };
const nomeBonito = (t: string) => String(t || "").trim().toLowerCase().split(/\s+/).filter(Boolean).map((w, i) => i && /^(de|da|do|das|dos|e)$/.test(w) ? w : w.charAt(0).toUpperCase() + w.slice(1)).join(" ");
function avisoNovo(shop: any, r: any, quem: string) {
  const b = primeiroNome(quem), c = primeiroNome(r.client_name) || "Um cliente";
  const oi = sorteia([`Fala, ${b}!`, `Opa, ${b}!`, `E aí, ${b}!`, `Oi, ${b}!`, `Salve, ${b}!`]);
  const abre = sorteia([`Chegou um agendamento novo pra você 💈`, `${c} acabou de marcar um horário com você ✂️`, `Tem cliente novo na sua agenda 💈`, `Mais um horário pedido na ${shop.name} 🔥`, `${c} quer cortar com você 💈`]);
  const pede = sorteia([`Confirma pra ele no seu painel:`, `Dá uma olhada e confirma aqui:`, `Pra aceitar ou recusar, é só tocar:`, `Confirma rapidinho pelo painel:`]);
  const fim = sorteia([`Me manda um 👍 quando vir, pra eu saber que chegou.`, `Responde com um 👍 quando der uma olhada.`, `Viu? Me manda um ok aqui.`, `Manda um 👍 pra eu saber que você recebeu.`]);
  return `${oi} ${abre}\n\n👤 ${nomeBonito(r.client_name)}\n📱 ${fone(r.client_phone)}\n💈 ${r.svc_name}${Number(r.price) ? " · " + brl(r.price) : ""}\n📅 ${dataBR(r.day)} · ⏰ ${hm(r.start_min)} às ${hm(r.start_min + (r.dur || 0))}${r.note ? `\n📝 Recado: ${r.note}` : ""}\n\n${pede}\n${SITE}/${shop.slug}/painel\n\nAo confirmar, seu WhatsApp já abre com a mensagem pronta pro cliente.\n\n${fim}`;
}
function avisoCancelou(shop: any, r: any, quem: string) {
  const b = primeiroNome(quem), c = primeiroNome(r.client_name) || "O cliente";
  const oi = sorteia([`Oi, ${b}.`, `${b}, só avisando:`, `Opa, ${b}.`, `E aí, ${b}.`]);
  const fim = sorteia([`O horário já ficou livre na sua agenda.`, `Já liberei esse horário na agenda.`, `A agenda já está livre nesse horário.`]);
  return `${oi} ${c} cancelou o horário ❌\n\n💈 ${r.svc_name}\n📅 ${dataBR(r.day)} · ⏰ ${hm(r.start_min)}\n📱 ${fone(r.client_phone)}\n\n${fim} Me manda um 👍 quando vir.`;
}
const zapDoBarbeiro = (shop: any, id: string) => ((shop.config?.barbers || []).find((b: any) => b.id === id) || {}).whatsapp || shop.config?.whatsapp || "";
const linhas = (r: any, shop: any, quem: string) => `💈 Serviço: ${r.svc_name}${Number(r.price) ? " · " + brl(r.price) : ""}\n📅 Data: ${dataBR(r.day)}\n⏰ Horário: ${hm(r.start_min)}\n🧔 Barbeiro: ${quem}`;
const nomeBarbeiro = (shop: any, id: string) => ((shop.config?.barbers || []).find((b: any) => b.id === id) || {}).name || "o barbeiro";
const subsBarbeiro = async (shopId: string) => (await sb.from("push_subs").select("id,endpoint,p256dh,auth").eq("papel", "barbeiro").eq("shop_id", shopId)).data || [];
const subsCliente = async (token: string) => (await sb.from("push_subs").select("id,endpoint,p256dh,auth").eq("papel", "cliente").contains("tokens", [token])).data || [];

const SITE = "https://dreewsolution.vercel.app";
// Link para marcar de novo já com o mesmo barbeiro (vale para toda barbearia do app).
const agendar = (shop: any, barbeiro: string) => `/${shop.slug}${barbeiro ? "?b=" + encodeURIComponent(barbeiro) : ""}`;
// O número do app só envia: para falar com alguém, o cliente vai direto no WhatsApp da barbearia.
const falar = (shop: any, barbeiro: string) => { const l = linkZap(zapDoBarbeiro(shop, barbeiro)); return l ? `\nFalar com a barbearia: ${l}` : ""; };
function confirmacao(r: any, shop: any, quem: string) {
  const end = shop.config?.address ? `\n📍 Endereço: ${shop.config.address}` : "";
  return `💈 *AGENDAMENTO CONFIRMADO!*\n\nOlá, ${String(r.client_name || "").split(" ")[0]}! Seu horário na ${shop.name} foi confirmado.\n\nBarbeiro: ${quem}\nServiço: ${r.svc_name}\nData: ${dataBR(r.day)}\nHorário: ${hm(r.start_min)}${end}\n\nEsperamos você! 💈\n\nNão pode vir? Cancele aqui: ${SITE}/${shop.slug}#meus${falar(shop, r.barber_id)}\n\n_Mensagem automática. Este número não recebe respostas._`;
}
async function mudanca(tipo: string, r: any, old: any) {
  const shop = await loja(r.shop_id);
  const linkCli = `/${shop.slug}#meus`, linkPro = `/${shop.slug}/painel#hoje`;
  const q = `${quando(r.day)} às ${hm(r.start_min)}`;
  const quem = nomeBarbeiro(shop, r.barber_id);
  // Rapidez: WhatsApp e notificação no celular saem ao mesmo tempo (não um depois do outro).
  const pushCliente = async (msg: any) => enviar(await subsCliente(r.manage_token), msg);
  const pushBarbeiro = async (msg: any) => enviar(await subsBarbeiro(shop.id), msg);
  if (tipo === "INSERT" && r.status === "pendente") {
    const tel = String(r.client_phone || "").replace(/^(\d{2})(\d{5})(\d{4})$/, "($1) $2-$3");
    const [zapB, barbeiro] = await Promise.all([zapBarbeiro(shop, r.barber_id, avisoNovo(shop, r, quem), r), pushBarbeiro({ title: `Novo agendamento · ${r.client_name}`, body: `${r.svc_name} · ${q} com ${quem}${tel ? ` · ${tel}` : ""}. Toque para ver.`, url: linkPro, tag: "pedido-" + r.id })]);
    return { zap: zapB, barbeiro };
  }
  if (tipo === "INSERT" && r.status === "confirmado" && r.client_phone) {
    return { zap: await metaCliente(shop, r, "confirmed") };
  }
  if (tipo !== "UPDATE" || !old) return {};
  const res: Record<string, Promise<number>> = {};
  if (r.status === "pendente" && (old.status !== "pendente" || old.day !== r.day || old.start_min !== r.start_min)) {
    res.zap = zapBarbeiro(shop, r.barber_id, avisoNovo(shop, r, quem), r);
    res.barbeiro = pushBarbeiro({ title: `Horário remarcado · ${r.client_name}`, body: `${r.svc_name} · ${q} com ${quem}. Toque para confirmar.`, url: linkPro, tag: "pedido-" + r.id });
  }
  if (r.status === "confirmado" && old.status === "pendente") {
    res.cliente = pushCliente({ title: `Confirmado na ${shop.name}`, body: `${r.svc_name} ${q} com ${quem}. Te esperamos!`, url: linkCli, tag: "pedido-" + r.id });
    res.zap = metaCliente(shop, r, "confirmed");
  }
  if (r.status === "concluido" && old.status !== "concluido" && !r.is_example) {
    const g = String(shop.config?.google_review || "");
    const primeiro = String(r.client_name || "").split(" ")[0];
    res.aval = pushCliente({ title: `Como foi seu ${String(r.svc_name || "atendimento").toLowerCase()}?`, body: `Avalie ${shop.name} em menos de 1 minuto.`, url: `/${shop.slug}#meus`, tag: "aval-" + r.id });
    res.zapAval = zapCliente(r.client_phone, `⭐ *${shop.name}*\n\nOi, ${primeiro}! Obrigado pela visita. Gostaria de avaliar o atendimento? Leva menos de 1 minuto.\n\n${g ? `Avalie no Google: ${g}` : `Avalie aqui: ${SITE}/${shop.slug}#meus`}${falar(shop, r.barber_id)}\n\n_Mensagem automática. Este número não recebe respostas._`);
  }
  if (r.status === "recusado" && old.status !== "recusado")
    res.zap = metaCliente(shop, r, "cancelled");
  if (r.status === "recusado")
    res.cliente = pushCliente({ title: `${shop.name} não conseguiu esse horário`, body: `${quem} não pode ${q}. Toque para escolher outro.`, url: agendar(shop, r.barber_id), tag: "pedido-" + r.id });
  if (r.status === "cancelado" && old.status !== "cancelado" && r.cancelado_por === "cliente")
    res.zap = (async () => { const v = await metaBarbeiroCancelou(shop, r); return v !== null ? v : await zapBarbeiro(shop, r.barber_id, avisoCancelou(shop, r, quem)); })();
  if (r.status === "cancelado" && old.status !== "cancelado" && r.cancelado_por !== "cliente" && old.status !== "pendente")
    res.zapCli = metaCliente(shop, r, "cancelled");
  if (r.status === "cancelado" && r.cancelado_por === "cliente")
    res.barbeiro = pushBarbeiro({ title: "Cliente cancelou", body: `${r.client_name} cancelou ${r.svc_name} ${q}. O horário ficou livre.`, url: linkPro });
  if (r.status === "cancelado" && r.cancelado_por !== "cliente")
    res.cliente = pushCliente({
      title: r.motivo ? `${shop.name} não vai abrir ${quando(r.day)}` : `${shop.name} cancelou seu horário`,
      body: r.motivo ? `${r.motivo}. Seu horário das ${hm(r.start_min)} foi cancelado. Toque para marcar outro dia.` : `${r.svc_name} ${q} foi cancelado. Toque para marcar outro.`,
      url: agendar(shop, r.barber_id),
    });
  const out: Record<string, number> = {};
  for (const [k, v] of Object.entries(res)) out[k] = await v;
  return out;
}

async function assinatura(b: any) {
  const shop = await loja(b.shop_id);
  const url = `/${shop.slug}/painel#ajustes`;
  let msg;
  if (b.status === "suspenso") msg = { title: "Conta do app suspensa", body: b.aviso || "Sua mensalidade está em aberto. Toque para pagar e liberar a agenda.", url };
  else if (b.status === "ativo" && b.antes !== "ativo") msg = { title: "Conta liberada", body: "Pagamento confirmado. Sua agenda já está recebendo clientes.", url: `/${shop.slug}/painel#hoje` };
  else if (b.aviso) msg = { title: "Mensalidade do app", body: b.aviso, url };
  if (!msg) return {};
  return { barbeiro: await enviar(await subsBarbeiro(shop.id), msg) };
}

async function lembretes() {
  const amanha = new Date(Date.parse(hojeBR() + "T12:00:00Z") + 864e5).toISOString().slice(0, 10);
  const { data: rows } = await sb.from("bookings").select("*").eq("day", amanha).eq("status", "confirmado").eq("lembrete_enviado", false).eq("is_example", false);
  const porLoja: Record<string, any[]> = {};
  let clientes = 0;
  for (const r of rows || []) {
    (porLoja[r.shop_id] ||= []).push(r);
    const shop = await loja(r.shop_id);
    const [pushOk] = await Promise.all([enviar(await subsCliente(r.manage_token), { title: `Amanhã é dia de ${r.svc_name.toLowerCase()}`, body: `${shop.name}, amanhã às ${hm(r.start_min)} com ${nomeBarbeiro(shop, r.barber_id)}. Não pode ir? Toque para cancelar.`, url: `/${shop.slug}#meus` }), metaLembrete(shop, r)]);
    clientes += pushOk;
    await sb.from("bookings").update({ lembrete_enviado: true }).eq("id", r.id);
  }
  let barbeiros = 0;
  for (const id in porLoja) {
    const l = porLoja[id].sort((a, b) => a.start_min - b.start_min);
    const shop = await loja(id);
    barbeiros += await enviar(await subsBarbeiro(id), { title: `Amanhã: ${l.length} ${l.length === 1 ? "cliente" : "clientes"}`, body: `Primeiro às ${hm(l[0].start_min)} (${l[0].client_name}). Toque para ver a agenda.`, url: `/${shop.slug}/painel#agenda` });
  }
  return { lembretes: rows?.length || 0, clientes, barbeiros };
}

// Manhã do dia (8h de Brasília): lembra o cliente que hoje tem horário e manda ao barbeiro o resumo do dia.
async function lembretesHoje() {
  const hoje = hojeBR();
  const { data: rows } = await sb.from("bookings").select("*").eq("day", hoje).eq("status", "confirmado").eq("lembrete_hoje", false).eq("is_example", false);
  const porLoja: Record<string, any[]> = {};
  let clientes = 0;
  for (const r of rows || []) {
    (porLoja[r.shop_id] ||= []).push(r);
    const shop = await loja(r.shop_id);
    const end = shop.config?.address ? ` ${shop.config.address}.` : "";
    await zapCliente(r.client_phone, `⏰ *Lembrete · ${shop.name}*\n\nBom dia, ${String(r.client_name || "").split(" ")[0]}! Seu horário é *hoje*:\n\n${linhas(r, shop, nomeBarbeiro(shop, r.barber_id))}${shop.config?.address ? `\n📍 Endereço: ${shop.config.address}` : ""}\n\nNão pode vir? Cancele aqui: ${SITE}/${shop.slug}#meus${falar(shop, r.barber_id)}\n\n_Mensagem automática. Este número não recebe respostas._`);
    clientes += await enviar(await subsCliente(r.manage_token), { title: `Hoje é dia de ${r.svc_name.toLowerCase()}!`, body: `${shop.name}, hoje às ${hm(r.start_min)} com ${nomeBarbeiro(shop, r.barber_id)}.${end} Não pode ir? Toque para cancelar.`, url: `/${shop.slug}#meus`, tag: "hoje-" + r.id });
    await sb.from("bookings").update({ lembrete_hoje: true }).eq("id", r.id);
  }
  let barbeiros = 0;
  for (const id in porLoja) {
    const l = porLoja[id].sort((a, b) => a.start_min - b.start_min);
    const shop = await loja(id);
    barbeiros += await enviar(await subsBarbeiro(id), { title: `Hoje: ${l.length} ${l.length === 1 ? "cliente" : "clientes"}`, body: `Primeiro às ${hm(l[0].start_min)} (${l[0].client_name}). Toque para ver e lembrar no WhatsApp.`, url: `/${shop.slug}/painel#hoje` });
  }
  return { hoje: rows?.length || 0, clientes, barbeiros };
}

// 15 minutos depois do fim de cada horário confirmado de hoje: pergunta ao barbeiro se o cliente veio.
async function baixa() {
  const agora = new Date(Date.now() - 3 * 3600e3);
  const hoje = agora.toISOString().slice(0, 10);
  const min = agora.getUTCHours() * 60 + agora.getUTCMinutes();
  const { data: rows } = await sb.from("bookings").select("id,shop_id,barber_id,day,start_min,dur,svc_name,price,client_name").eq("day", hoje).eq("status", "confirmado").eq("baixa_avisada", false).eq("is_example", false);
  let avisos = 0;
  for (const r of rows || []) {
    if (r.start_min + (r.dur || 0) + 15 > min) continue;
    const shop = await loja(r.shop_id);
    await zap(zapDoBarbeiro(shop, r.barber_id), `✂️ *Atendimento terminou · ${shop.name}*\n\n👤 Cliente: ${r.client_name}\n💈 Serviço: ${r.svc_name}${Number(r.price) ? " · " + brl(r.price) : ""}\n⏰ Hoje às ${hm(r.start_min)}\n🧔 Barbeiro: ${nomeBarbeiro(shop, r.barber_id)}\n\nO cliente veio? Marque Atendido ou Não veio aqui: ${SITE}/${shop.slug}/painel`);
    avisos += await enviar(await subsBarbeiro(shop.id), { title: `${String(r.client_name || "O cliente").split(" ")[0]} veio?`, body: `${r.svc_name} às ${hm(r.start_min)} com ${nomeBarbeiro(shop, r.barber_id)}. Toque para marcar Atendido ou Não veio.`, url: `/${shop.slug}/painel#hoje`, tag: "baixa-" + r.id });
    await sb.from("bookings").update({ baixa_avisada: true }).eq("id", r.id);
  }
  return { baixa: avisos };
}

// 30 dias depois de levar um produto: lembra o cliente de separar de novo no próximo corte.
async function recompra() {
  const dia = new Date(Date.parse(hojeBR() + "T12:00:00Z") - 30 * 864e5).toISOString().slice(0, 10);
  const { data: vs } = await sb.from("vendas").select("id,shop_id,itens,booking_id,cliente_nome,cliente_tel").eq("day", dia);
  let n = 0;
  for (const v of vs || []) {
    let b: any = null;
    if (v.booking_id) ({ data: b } = await sb.from("bookings").select("manage_token,client_name,client_phone").eq("id", v.booking_id).maybeSingle());
    else if (v.cliente_tel) {
      const { data: ult } = await sb.from("bookings").select("manage_token,client_name,client_phone").eq("shop_id", v.shop_id).eq("client_phone", v.cliente_tel).order("created_at", { ascending: false }).limit(1);
      b = (ult || [])[0] || { manage_token: null, client_name: v.cliente_nome, client_phone: v.cliente_tel };
    }
    if (!b) continue;
    const shop = await loja(v.shop_id);
    const nomes = (v.itens || []).map((i: any) => i.name).join(", ");
    const primeiro = String(b.client_name || "").split(" ")[0];
    if (b.manage_token) n += await enviar(await subsCliente(b.manage_token), { title: `${nomes} está acabando?`, body: `Faz um mês que você levou na ${shop.name}. Separe para pegar no próximo corte.`, url: `/${shop.slug}`, tag: "recompra-" + (v.booking_id || v.id) });
    await zapCliente(b.client_phone, `🧴 *${shop.name}*\n\nOi, ${primeiro}! Faz um mês que você levou ${nomes}. Está acabando? Separe para pegar no seu próximo corte: ${SITE}/${shop.slug}${falar(shop, "")}\n\n_Mensagem automática. Este número não recebe respostas._`);
  }
  return { recompra: n };
}

Deno.serve(async (req) => {
  try {
    const s = await segredos();
    if (!s.webhook || req.headers.get("x-space-secret") !== s.webhook) return new Response("nao autorizado", { status: 401 });
    const body = await req.json();
    if (body.type === "TESTE_ZAP") return Response.json({ ok: true, zap: await zap(body.phone, "✅ *DreewSolution*\n\nWhatsApp automático ligado. A partir de agora os agendamentos chegam sozinhos. 💈") });
    if (body.type === "ESTOQUE") {
      const shop = await loja(body.shop_id);
      return Response.json({ ok: true, barbeiro: await enviar(await subsBarbeiro(shop.id), { title: `${body.nome} acabando`, body: body.qtd > 0 ? `Restam ${body.qtd} ${body.qtd == 1 ? "unidade" : "unidades"}. Hora de repor o estoque.` : "Esgotou. Ele saiu da vitrine até você repor.", url: `/${shop.slug}/painel#ajustes`, tag: "estoque-" + body.nome }) });
    }
    if (body.type === "RECOMPRA") return Response.json({ ok: true, ...(await recompra()) });
    if (body.type === "SEPAROU") {
      const r = body.record, shop = await loja(r.shop_id);
      const itens = (r.produtos || []).map((i: any) => `${i.q || 1}× ${i.name}`).join(", ");
      const quando = r.day === hojeBR() ? `para ${hm(r.start_min)}` : `para ${dataBR(r.day)} às ${hm(r.start_min)}`;
      return Response.json({ ok: true, barbeiro: await enviar(await subsBarbeiro(shop.id), { title: `${String(r.client_name || "Cliente").split(" ")[0]} separou ${itens}`, body: `Deixe separado ${quando}, com ${nomeBarbeiro(shop, r.barber_id)}.`, url: `/${shop.slug}/painel#hoje`, tag: "separou-" + r.id }) });
    }
    if (body.type === "EDITADO" || body.type === "REMARCADO") {
      const r = body.record, old = body.old || {}, shop = await loja(r.shop_id), rem = body.type === "REMARCADO";
      if (r.status !== "confirmado") return Response.json({ ok: true });
      const quem = nomeBarbeiro(shop, r.barber_id), q = `${quando(r.day)} às ${hm(r.start_min)}`;
      const cliente = await enviar(await subsCliente(r.manage_token), { title: rem ? `Horário remarcado na ${shop.name}` : `Atendimento atualizado na ${shop.name}`, body: `${r.svc_name} ${q} com ${quem}.`, url: `/${shop.slug}#meus`, tag: "pedido-" + r.id });
      const antes = rem ? `${dataBR(old.day)} às ${hm(old.start_min)}` : old.svc_name;
      const texto = `${rem ? "📅 *HORÁRIO REMARCADO*" : "✏️ *AGENDAMENTO ATUALIZADO*"}\n\nOlá, ${String(r.client_name || "").split(" ")[0]}! ${quem} ${rem ? "remarcou seu horário" : "atualizou seu atendimento"} na ${shop.name}.\n\nBarbeiro: ${quem}\nServiço: ${r.svc_name}${Number(r.price) ? " · " + brl(r.price) : ""}\nData: ${dataBR(r.day)}\nHorário: ${hm(r.start_min)} às ${hm(r.start_min + (r.dur || 0))}${antes ? `\n\nAntes era: ${antes}` : ""}\n\nEsperamos você! 💈\n\nNão pode vir? Cancele aqui: ${SITE}/${shop.slug}#meus${falar(shop, r.barber_id)}\n\n_Mensagem automática. Este número não recebe respostas._`;
      return Response.json({ ok: true, cliente, zap: r.client_phone ? await zapCliente(r.client_phone, texto) : 0 });
    }
    if (body.type === "CHEGOU") {
      const r = body.record, shop = await loja(r.shop_id);
      return Response.json({ ok: true, barbeiro: await enviar(await subsBarbeiro(shop.id), { title: `${String(r.client_name || "Cliente").split(" ")[0]} chegou`, body: `Horário das ${hm(r.start_min)} · ${r.svc_name} com ${nomeBarbeiro(shop, r.barber_id)}.`, url: `/${shop.slug}/painel#hoje`, tag: "chegou-" + r.id }) });
    }
    const out = body.type === "BAIXA" ? await baixa() : body.type === "LEMBRETES" ? await lembretes() : body.type === "LEMBRETES_HOJE" ? await lembretesHoje() : body.type === "ASSINATURA" ? await assinatura(body) : await mudanca(body.type, body.record, body.old);
    return Response.json({ ok: true, ...out });
  } catch (e) {
    console.error(e);
    return Response.json({ ok: false, erro: "falha_interna" }, { status: 500 });
  }
});
