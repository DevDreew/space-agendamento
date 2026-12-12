import { createClient } from "jsr:@supabase/supabase-js@2";

// Converte o endereço de cada barbearia em um ponto no mapa (lat/lng).
// Ordem: endereço completo -> rua + número na cidade do CEP -> rua na cidade -> bairro.
// Só aceita resultado que caia na cidade certa. Ponto aproximado (bairro/cidade) é marcado e tentado de novo depois.
const sb = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!);
const UA = { "User-Agent": "DreewSolution/1.0 (agendamento de barbearias; dreewsolution.vercel.app)", "Accept-Language": "pt-BR" };
const cors = { "Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "authorization, x-client-info, apikey, content-type" };
const espera = (ms: number) => new Promise((r) => setTimeout(r, ms));
const limpa = (a: string) => String(a || "").replace(/·/g, ",").replace(/\s+/g, " ").trim();
const semAcento = (a: string) => a.normalize("NFD").replace(/[\u0300-\u036f]/g, "");
const igual = (a: string, b: string) => semAcento(String(a || "")).toLowerCase().trim() === semAcento(String(b || "")).toLowerCase().trim();
const expande = (a: string) => a
  .replace(/\bR\.\s*/gi, "Rua ").replace(/\bAv\.\s*/gi, "Avenida ").replace(/\bAl\.\s*/gi, "Alameda ")
  .replace(/\bJd\.\s*/gi, "Jardim ").replace(/\bPq\.\s*/gi, "Parque ").replace(/\bVl\.\s*/gi, "Vila ").replace(/\bEstr\.\s*/gi, "Estrada ")
  .replace(/\bTv\.\s*/gi, "Travessa ").replace(/\bPça\.\s*/gi, "Praça ");

let ultima = 0;
const diag: string[] = [];
async function nominatim(params: Record<string, string>, cidade: string) {
  const d = Date.now() - ultima; if (d < 1100) await espera(1100 - d); ultima = Date.now();
  const u = new URL("https://nominatim.openstreetmap.org/search");
  u.search = new URLSearchParams({ format: "json", countrycodes: "br", limit: "5", addressdetails: "1", ...params }).toString();
  try {
    const r = await fetch(u, { headers: UA });
    if (!r.ok) { diag.push(`nominatim ${r.status}`); return null; }
    const j = await r.json(); if (!Array.isArray(j) || !j.length) diag.push("nominatim vazio");
    for (const x of j || []) {
      const a = x.address || {};
      const c = a.city || a.town || a.municipality || a.village || "";
      if (cidade && !igual(c, cidade) && !igual(a.city || "", cidade) && !igual(a.town || "", cidade)) continue;
      return { lat: +(+x.lat).toFixed(6), lng: +(+x.lon).toFixed(6) };
    }
  } catch (e) { diag.push("nominatim erro " + String((e as Error).message || e).slice(0, 80)); }
  return null;
}
const so = (g: any, fonte: string) => g ? { lat: g.lat, lng: g.lng, fonte, aprox: fonte === "bairro" || fonte === "cidade" } : null;

async function localiza(endereco: string) {
  const a = expande(limpa(endereco));
  const cep = (a.match(/\d{5}-?\d{3}/) || [])[0];
  const semCep = a.replace(/,?\s*\d{5}-?\d{3}/, "").replace(/\s*-\s*([A-Z]{2})\b/, ", $1").trim();
  const partes = semCep.split(",").map((s) => s.trim()).filter(Boolean);
  const rua = partes[0] || ""; const num = (partes.find((p) => /^\d+/.test(p)) || "").match(/^\d+/)?.[0] || "";
  let j: any = null;
  if (cep) { try { j = await (await fetch("https://brasilapi.com.br/api/cep/v2/" + cep.replace(/\D/g, ""))).json(); } catch (_) { j = null; } }
  const cidade = j?.city || partes[partes.length - 2] || ""; const uf = j?.state || partes[partes.length - 1] || "";
  const ruaOk = j?.street || rua; const bairro = j?.neighborhood || "";
  let g = null;
  if (ruaOk && cidade) {
    for (const r of [ruaOk, semAcento(ruaOk)]) {
      if (num) { g = await nominatim({ street: `${num} ${r}`, city: cidade, state: uf }, cidade); if (g) return so(g, "endereco"); }
      g = await nominatim({ street: r, city: cidade, state: uf }, cidade); if (g) return so(g, "rua");
      g = await nominatim({ q: [r, bairro, cidade, uf].filter(Boolean).join(", ") }, cidade); if (g) return so(g, "rua");
    }
  }
  g = await nominatim({ q: semCep }, cidade); if (g) return so(g, "rua");
  if (bairro && cidade) { g = await nominatim({ q: [bairro, cidade, uf].join(", ") }, cidade); if (g) return so(g, "bairro"); }
  // Último recurso: o ponto do CEP (costuma ser o centro da cidade). Fica marcado como aproximado.
  const c = j?.location?.coordinates; if (c?.latitude) return { lat: +(+c.latitude).toFixed(6), lng: +(+c.longitude).toFixed(6), fonte: "cidade", aprox: true };
  return null;
}

Deno.serve(async (req) => {
  if (req.method === "OPTIONS") return new Response("ok", { headers: cors });
  // Só roda com o segredo do webhook (o mapa já é preenchido pelo banco; esta função ficou de reserva).
  const { data: sg } = await sb.rpc("segredos_notificacao");
  if (!sg?.webhook || req.headers.get("x-space-secret") !== sg.webhook) return new Response(JSON.stringify({ erro: "sem_permissao" }), { status: 403, headers: { ...cors, "Content-Type": "application/json" } });
  let corpo: any = {}; try { corpo = await req.json(); } catch (_) { /* vazio */ }
  let q = sb.from("shops").select("id,slug,config").neq("status", "suspenso");
  if (corpo.slug) q = q.eq("slug", String(corpo.slug).toLowerCase());
  const { data, error } = await q;
  if (error) return new Response(JSON.stringify({ erro: "falha_interna" }), { status: 500, headers: { ...cors, "Content-Type": "application/json" } });
  const feitos: any[] = []; const agora = Date.now();
  for (const s of data || []) {
    const c = s.config || {}; const end = limpa(c.address);
    if (!end) continue;
    const geo = c.geo || {};
    if (geo.fonte === "gps") continue;
    // ponto antigo vindo do CEP é o centro da cidade: conta como aproximado
    const aprox = geo.aprox || geo.fonte === "cep" || geo.fonte === "cidade" || geo.fonte === "bairro";
    if (geo.lat && geo.addr === end && !aprox && !(corpo.refazer && corpo.slug)) continue;
    if (!corpo.forcar && c.geo_tentou && c.geo_tentou.addr === end && agora - c.geo_tentou.em < 6 * 3600e3) continue;
    if (feitos.length >= 15) break;
    const g = await localiza(end);
    const { data: atual } = await sb.from("shops").select("config").eq("id", s.id).single();
    const cfg: any = { ...(atual?.config || c) };
    if (cfg.geo?.fonte === "gps") continue;
    if (g) { cfg.geo = { ...g, addr: end }; if (g.aprox) cfg.geo_tentou = { addr: end, em: agora }; else delete cfg.geo_tentou; }
    else cfg.geo_tentou = { addr: end, em: agora };
    await sb.from("shops").update({ config: cfg }).eq("id", s.id);
    feitos.push({ slug: s.slug, achou: !!g, ...(g || {}), diag: diag.splice(0).slice(0, 8) });
  }
  return new Response(JSON.stringify({ feitos }), { headers: { ...cors, "Content-Type": "application/json" } });
});
