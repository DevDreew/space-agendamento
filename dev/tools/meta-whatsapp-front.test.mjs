import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync, readdirSync } from "node:fs";

const js = new URL("../src/js/", import.meta.url);
const app = readdirSync(js).sort().map((f) => readFileSync(new URL(f, js), "utf8")).join("");
const migration = readFileSync(new URL("../../supabase/016_meta_whatsapp.sql", import.meta.url), "utf8");
const notificar = readFileSync(new URL("../../supabase/functions/notificar/index.ts", import.meta.url), "utf8");

test("cliente sempre recebe no WhatsApp (decisão do Drew em 17/12) e o aceite é registrado por manage_token", () => {
  assert.doesNotMatch(app, /name="zap_opt_in"/);
  assert.match(app, /U\.zapOptIn=true;/);
  assert.match(app, /Você recebe a confirmação ou o cancelamento deste horário no seu WhatsApp/);
  assert.match(app, /registrar_opt_in_whatsapp/);
  assert.match(app, /p_opt_in:!!o\.whatsappOptIn/);
});

test("link de remarcar importa token válido e abre Meus horários", () => {
  assert.match(app, /AGENDAMENTO_TOKEN/);
  assert.match(app, /rota:AGENDAMENTO_TOKEN\?'meus':'agendar'/);
  assert.match(app, /history\.replaceState\(null,'','\/'\+SLUG\+'#meus'\)/);
});

test("remarcar reaproveita booking e volta para pendente", () => {
  assert.match(app, /data-a="cli-remarcar"/);
  assert.match(app, /remarcar_pedido/);
  assert.match(migration, /create or replace function public\.remarcar_pedido/);
  assert.match(migration, /status = 'pendente'/);
  assert.doesNotMatch(migration, /insert into public\.bookings/);
});

test("barbeiro e barbearia têm opt-in editável", () => {
  assert.match(app, /name="wa_opt_in"/);
  assert.match(app, /name="whatsapp_opt_in"/);
  assert.match(app, /whatsapp_opt_in:!!\(f\.wa_opt_in/);
});

test("migração tem dedupe, cap 30/hora e decisão idempotente", () => {
  assert.match(migration, /dedupe text not null unique/);
  assert.match(migration, /recentes >= 30/);
  assert.match(migration, /message_id text primary key/);
  assert.match(migration, /on conflict \(message_id\) do nothing/);
  assert.match(migration, /remetente_nao_autorizado/);
  assert.match(migration, /whatsapp_opt_in boolean not null default false/);
});

test("notificar só manda cliente com opt-in e template aprovado", () => {
  assert.match(notificar, /r\.whatsapp_opt_in !== true/);
  assert.match(notificar, /clientConfirmedTemplateApproved/);
  assert.match(notificar, /clientCancelledTemplateApproved/);
  assert.match(notificar, /barberTemplateApproved/);
  assert.match(notificar, /não duplica no robô local\/Z-API/);
});
