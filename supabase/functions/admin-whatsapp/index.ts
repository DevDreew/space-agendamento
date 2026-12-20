// Resposta do dono da plataforma, pelo /admin > Chamados, para quem escreveu no número do app.
// Sai pelo WhatsApp oficial como texto livre: a Meta só aceita até 24 h depois da última
// mensagem da pessoa. Só o dono (tabela platform_admins) pode usar. Migração 023.
import { createClient } from "npm:@supabase/supabase-js@2.45.4";
import { inboxWindowOpen, metaConfig, sendMetaTemplate, textPayload } from "../_shared/meta-whatsapp.ts";

const adm = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!, {
  auth: { persistSession: false },
});
const CORS = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Headers": "authorization, apikey, content-type, x-client-info",
  "Access-Control-Allow-Methods": "POST, OPTIONS",
};
const resposta = (body: unknown, status = 200) => Response.json(body, { status, headers: CORS });

async function ehDono(req: Request) {
  const jwt = (req.headers.get("authorization") || "").replace(/^Bearer\s+/i, "");
  if (!jwt) return false;
  const { data } = await adm.auth.getUser(jwt);
  if (!data.user) return false;
  const { data: a } = await adm.from("platform_admins").select("user_id").eq("user_id", data.user.id).maybeSingle();
  return !!a;
}

Deno.serve(async (req) => {
  if (req.method === "OPTIONS") return new Response("ok", { headers: CORS });
  if (req.method !== "POST") return resposta({ ok: false, erro: "metodo" }, 405);
  if (!(await ehDono(req))) return resposta({ ok: false, erro: "sem_permissao" }, 403);

  let body: any = {};
  try { body = await req.json(); } catch { /* corpo vazio */ }
  const id = String(body?.chamado_id || "");
  const texto = String(body?.texto || "").trim().slice(0, 4000);
  if (!/^[0-9a-f-]{36}$/i.test(id) || !texto) return resposta({ ok: false, erro: "dados_invalidos" }, 400);

  const { data: ch } = await adm.from("chamados").select("id,origem,contato,status,ultima_entrada").eq("id", id).maybeSingle();
  if (!ch || ch.origem !== "whatsapp" || !ch.contato) return resposta({ ok: false, erro: "nao_e_whatsapp" }, 404);
  if (!inboxWindowOpen(ch.ultima_entrada)) return resposta({ ok: false, erro: "janela_fechada" });

  const config = metaConfig(Deno.env.toObject());
  const r = await sendMetaTemplate(config, textPayload(ch.contato, texto));
  const { data: msg } = await adm.from("chamado_mensagens").insert({
    chamado_id: id, direcao: "saida", texto,
    wamid: r.ok ? r.messageId || null : null,
    status: r.ok ? "enviada" : "falhou",
    erro: r.ok ? null : r.error,
  }).select("*").maybeSingle();
  if (r.ok) {
    await adm.from("chamados").update({
      status: ch.status === "aberto" ? "andamento" : ch.status,
      atualizado_em: new Date().toISOString(),
    }).eq("id", id);
  }
  return resposta(r.ok ? { ok: true, mensagem: msg } : { ok: false, erro: r.error, mensagem: msg });
});
