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
  });
});
