// Central de ajuda do DreewSolution: IA (Claude) que responde sobre o app e abre chamados.
// Publicar sem verificação de JWT (visitante sem login também pede ajuda). Proteções: limite por IP,
// tamanho de conversa, IA só responde (não acessa contas). Sem a chave ANTHROPIC_API_KEY, funciona só o chamado.
import { createClient } from "npm:@supabase/supabase-js@2.45.4";
import { CONHECIMENTO } from "./conhecimento.ts";
import {
  dadosChamado,
  FERRAMENTA_CHAMADO,
  LIMITES,
  limparContexto,
  limparConversa,
  pedidoDeChamado,
  sistema,
  textoDaResposta,
  type Contexto,
  type Msg,
} from "./logica.ts";

const sb = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!, { auth: { persistSession: false } });
const CHAVE = () => (Deno.env.get("ANTHROPIC_API_KEY") || "").trim();
const MODELO = () => (Deno.env.get("AJUDA_MODELO") || "claude-haiku-5-5").trim();
const ORIGENS = ["https://dreewsolution.vercel.app", "https://dreewsolution.com.br", "https://www.dreewsolution.com.br", "http://localhost:8000", "http://127.0.0.1:8000"];

function cors(req: Request) {
  const o = req.headers.get("origin") || "";
  return {
    "Access-Control-Allow-Origin": ORIGENS.includes(o) ? o : ORIGENS[0],
    "Access-Control-Allow-Headers": "authorization, x-client-info, apikey, content-type",
    "Access-Control-Allow-Methods": "POST, OPTIONS",
    Vary: "Origin",
  };
}

async function ipHash(req: Request) {
  const ip = (req.headers.get("x-forwarded-for") || "").split(",")[0].trim() || "sem-ip";
  const d = await crypto.subtle.digest("SHA-256", new TextEncoder().encode("dreew-ajuda:" + ip));
  return [...new Uint8Array(d)].slice(0, 16).map((b) => b.toString(16).padStart(2, "0")).join("");
}

async function contar(tabela: "ajuda_uso" | "chamados", ip: string) {
  const desde = new Date(Date.now() - 3600e3).toISOString();
  const { count } = await sb.from(tabela).select("id", { count: "exact", head: true }).eq("ip_hash", ip).gte("criado_em", desde);
  return count || 0;
}

async function abrirChamado(ip: string, ctx: Contexto, d: { assunto: string; mensagem: string; nome: string | null; contato: string | null }, conversa: Msg[], origem: "ia" | "formulario") {
  if ((await contar("chamados", ip)) >= LIMITES.chamadosPorHora) return { ok: false, erro: "limite_chamados" };
  const { data, error } = await sb.from("chamados").insert({
    papel: ctx.papel, shop_slug: ctx.slug, nome: d.nome, contato: d.contato, assunto: d.assunto,
    mensagem: d.mensagem, conversa, origem, ip_hash: ip,
  }).select("id").single();
  if (error) { console.error("chamado falhou", error.code); return { ok: false, erro: "falha" }; }
  return { ok: true, numero: String(data.id).slice(0, 8).toUpperCase() };
}

async function claude(body: unknown) {
  const r = await fetch("https://api.anthropic.com/v1/messages", {
    method: "POST",
    headers: { "x-api-key": CHAVE(), "anthropic-version": "2023-06-01", "content-type": "application/json" },
    body: JSON.stringify(body),
  });
  const data = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(`ia_${r.status}_${data?.error?.type || "erro"}`);
  return data;
}

async function conversar(ip: string, ctx: Contexto, conversa: Msg[]) {
  const base = { model: MODELO(), max_tokens: 700, system: sistema(CONHECIMENTO, ctx), tools: [FERRAMENTA_CHAMADO] };
  const r1 = await claude({ ...base, messages: conversa });
  const pedido = pedidoDeChamado(r1);
  if (!pedido) return { resposta: textoDaResposta(r1), chamado: null };
  const ch = await abrirChamado(ip, ctx, dadosChamado(pedido.input, conversa), conversa, "ia");
  const r2 = await claude({
    ...base,
    messages: [...conversa, { role: "assistant", content: r1.content },
      { role: "user", content: [{ type: "tool_result", tool_use_id: pedido.id, content: JSON.stringify(ch) }] }],
  });
  return { resposta: textoDaResposta(r2) || (ch.ok ? `Chamado ${ch.numero} aberto. A equipe DreewSolution vai responder pelo contato informado.` : "Não consegui abrir o chamado agora. Tente de novo em alguns minutos."), chamado: ch.ok ? ch.numero : null };
}

Deno.serve(async (req) => {
  const h = cors(req);
  if (req.method === "OPTIONS") return new Response("ok", { headers: h });
  if (req.method !== "POST") return Response.json({ ok: false }, { status: 405, headers: h });
  try {
    const body = await req.json().catch(() => ({}));
    const ctx = limparContexto(body?.contexto);
    if (body?.acao === "status") return Response.json({ ok: true, ia: !!CHAVE() }, { headers: h });

    const ip = await ipHash(req);
    if (body?.acao === "chamado") {
      const d = dadosChamado({ assunto: body?.assunto, resumo: body?.mensagem, nome: body?.nome, contato: body?.contato }, []);
      if (!String(body?.mensagem || "").trim()) return Response.json({ ok: false, erro: "mensagem_vazia" }, { status: 400, headers: h });
      const ch = await abrirChamado(ip, ctx, d, limparConversa(body?.conversa), "formulario");
      return Response.json(ch, { status: ch.ok ? 200 : 429, headers: h });
    }

    if (!CHAVE()) return Response.json({ ok: false, erro: "ia_desligada" }, { headers: h });
    const conversa = limparConversa(body?.conversa);
    if (!conversa.length) return Response.json({ ok: false, erro: "conversa_vazia" }, { status: 400, headers: h });
    if ((await contar("ajuda_uso", ip)) >= LIMITES.usoPorHora) return Response.json({ ok: false, erro: "limite_uso" }, { status: 429, headers: h });
    await sb.from("ajuda_uso").insert({ ip_hash: ip });
    const out = await conversar(ip, ctx, conversa);
    return Response.json({ ok: true, ...out }, { headers: h });
  } catch (e) {
    console.error("ajuda falhou", String((e as Error)?.message || e).slice(0, 80));
    return Response.json({ ok: false, erro: "falha_interna" }, { status: 500, headers: h });
  }
});
