// Plano anual com débito automático: roda a função "cobranca" de verdade com banco e Mercado Pago falsos.
//   node dev/tools/cobranca-anual.test.mjs
import assert from 'node:assert/strict';
import fs from 'node:fs';
import { stripTypeScriptTypes } from 'node:module';
const ID = '11111111-1111-4111-8111-111111111111';
let t, falhaPut, puts, prefs, handler;
const zera = (extra = {}) => { falhaPut = false; puts = []; prefs = [];
  t = { shops: [{ id: ID, slug: 'x', name: 'X', owner: 'u1', mensalidade: 69.9, status: 'ativo', vence: '2099-01-10', mp_assinatura_id: 'S1', mp_assinatura_status: 'authorized', mp_proxima: '2099-01-10', ...extra }], pagamentos: [], platform_config: [], destaque_pagamentos: [] };
  sub = { id: 'S1', status: 'authorized', date_created: '2026-12-01T10:00:00.000-03:00', auto_recurring: { transaction_amount: 69.9 } }; };
let sub; const pago = { id: 900, status: 'approved', external_reference: 'anual:' + ID, transaction_amount: 699, date_approved: '2026-12-05T10:00:00.000-03:00' };
const tabela = (n) => { let f = [], up = null; const linhas = () => t[n].filter((l) => f.every(([c, v]) => l[c] === v));
  const q = { select: () => q, eq: (c, v) => (f.push([c, v]), q), update: (o) => (up = o, q),
    insert: async (o) => t[n].some((l) => l.id === o.id) ? { error: { code: '23505' } } : (t[n].push(o), { error: null }),
    maybeSingle: async () => ({ data: linhas()[0] ? { ...linhas()[0] } : null }),
    then: (ok) => { if (up) linhas().forEach((l) => Object.assign(l, up)); ok({ data: linhas(), error: null }); } }; return q; };
globalThis.__adm = { from: tabela, rpc: async () => ({ data: { mp_token: 'T', webhook: 'W' } }), auth: { getUser: async () => ({ data: { user: { id: 'u1', email: 'a@b.com' } } }) } };
globalThis.Deno = { env: { get: () => 'http://falso' }, serve: (h) => { handler = h; } };
globalThis.fetch = async (u, i = {}) => { const c = String(u).replace('https://api.mercadopago.com', ''), ok = (o) => new Response(JSON.stringify(o));
  if (c.startsWith('/preapproval/')) { if (i.method === 'PUT') { if (falhaPut) return new Response('{}', { status: 500 }); puts.push(JSON.parse(i.body)); Object.assign(sub, JSON.parse(i.body)); } return ok(sub); }
  if (c.startsWith('/v1/payments/search')) return ok({ results: c.includes('anual') ? [pago] : [] });
  if (c.startsWith('/v1/payments/')) return ok(pago);
  if (c.startsWith('/authorized_payments/search')) return ok({ results: [] });
  if (c === '/checkout/preferences') { prefs.push(JSON.parse(i.body)); return ok({ init_point: 'https://mp/x' }); }
  throw new Error('chamada inesperada ' + c); };
const src = fs.readFileSync(new URL('../../supabase/functions/cobranca/index.ts', import.meta.url), 'utf8').replace(/^import \{ createClient \}.*$/m, 'const createClient = () => globalThis.__adm;');
await import('data:text/javascript;base64,' + Buffer.from(stripTypeScriptTypes(src)).toString('base64'));
const chama = async (qs, body, h = {}) => { const r = await handler(new Request('http://f/' + qs, { method: 'POST', headers: { authorization: 'Bearer j', ...h }, body: JSON.stringify(body) })); return { s: r.status, b: await r.json() }; };
const aviso = () => chama('?src=mp', { type: 'payment', data: { id: 900 } }), cron = () => chama('?src=cron', {}, { 'x-space-secret': 'W' });
const erro = console.error; console.error = () => {};
let r;
zera(); r = await chama('', { acao: 'anual' });
assert.equal(r.s, 200); assert.equal(prefs[0].items[0].unit_price, 699); assert.equal(puts.length, 0); assert.equal(t.shops[0].mp_assinatura_status, 'authorized');
console.log('ok  abre o pagamento com cartão ativo, sem cancelar nada antes de pagar');
r = await aviso(); assert.deepEqual(r.b, { liberado: true, debito_encerrado: true });
assert.deepEqual(puts, [{ status: 'cancelled' }]); assert.equal(t.shops[0].vence, '2100-01-10'); assert.equal(t.shops[0].mp_assinatura_status, 'cancelled'); assert.equal(t.shops[0].mp_proxima, null);
console.log('ok  ano aprovado: soma 12 meses e cancela o débito mensal');
await aviso(); await cron(); assert.equal(puts.length, 1); assert.equal(t.shops[0].vence, '2100-01-10'); assert.equal(t.pagamentos.length, 1);
console.log('ok  aviso repetido não soma nem cancela de novo');
zera(); falhaPut = true; r = await aviso(); assert.equal(r.s, 500); assert.equal(t.shops[0].vence, '2100-01-10');
falhaPut = false; await cron(); assert.equal(puts.length, 1); assert.equal(t.shops[0].mp_assinatura_status, 'cancelled'); assert.equal(t.shops[0].vence, '2100-01-10');
console.log('ok  se o cancelamento falhar, a conferência diária tenta de novo');
zera(); sub.date_created = '2026-12-20T10:00:00.000-03:00'; await aviso(); await cron(); assert.equal(puts.length, 0); assert.equal(t.shops[0].mp_assinatura_status, 'authorized');
console.log('ok  débito ligado depois do pagamento do ano não é cancelado');
zera({ mp_assinatura_id: null, mp_assinatura_status: null }); r = await aviso(); assert.equal(r.b.liberado, true); assert.equal(puts.length, 0);
console.log('ok  quem não tem débito automático continua igual');
zera(); pago.status = 'rejected'; await aviso(); assert.equal(puts.length, 0); assert.equal(t.shops[0].vence, '2099-01-10');
console.log('ok  pagamento recusado não muda nada'); console.error = erro; console.log('COBRANÇA ANUAL OK');
