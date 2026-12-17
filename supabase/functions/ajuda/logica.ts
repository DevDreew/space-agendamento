// Regras puras da central de ajuda (testáveis sem rede).

export type Msg = { role: "user" | "assistant"; content: string };
export type Contexto = { papel: "cliente" | "barbeiro" | "visitante"; slug: string | null; pagina: string | null };

export const LIMITES = {
  mensagens: 20, // máximo de mensagens na conversa enviada
  caracteres: 1000, // por mensagem
  usoPorHora: 30, // chamadas à IA por IP por hora
  chamadosPorHora: 5, // chamados por IP por hora
};

const limpa = (v: unknown, max: number) => String(v ?? "").replace(/[\u0000-\u0008\u000B\u000C\u000E-\u001F]/g, "").trim().slice(0, max);

/** Mantém só mensagens válidas, as últimas N, começando por uma do usuário. */
export function limparConversa(raw: unknown): Msg[] {
  const lista = Array.isArray(raw) ? raw : [];
  const out: Msg[] = [];
  for (const m of lista) {
    const role = m?.role === "assistant" ? "assistant" : m?.role === "user" ? "user" : null;
    const content = limpa(m?.content, LIMITES.caracteres);
    if (role && content) out.push({ role, content });
  }
  let ult = out.slice(-LIMITES.mensagens);
  while (ult.length && ult[0].role !== "user") ult = ult.slice(1);
  return ult;
}

export function limparContexto(raw: any): Contexto {
  const papel = ["cliente", "barbeiro", "visitante"].includes(raw?.papel) ? raw.papel : "visitante";
  const slug = limpa(raw?.slug, 80).toLowerCase().replace(/[^a-z0-9-]/g, "") || null;
  const pagina = limpa(raw?.pagina, 40) || null;
  return { papel, slug, pagina };
}

export const FERRAMENTA_CHAMADO = {
  name: "abrir_chamado",
  description:
    "Abre um chamado para a equipe DreewSolution quando a pessoa pede, reclama de um erro, precisa de algo que só a equipe resolve, ou a dúvida não foi resolvida.",
  input_schema: {
    type: "object",
    properties: {
      assunto: { type: "string", description: "Título curto do problema (até 100 caracteres)." },
      resumo: { type: "string", description: "Resumo claro do que a pessoa precisa, com detalhes úteis." },
      nome: { type: "string", description: "Nome da pessoa, se ela informou." },
      contato: { type: "string", description: "WhatsApp ou e-mail para retorno, se ela informou." },
    },
    required: ["assunto", "resumo"],
  },
};

export function sistema(conhecimento: string, ctx: Contexto) {
  const quem = ctx.papel === "barbeiro" ? "um barbeiro (dono ou funcionário de barbearia)" : ctx.papel === "cliente" ? "um cliente de barbearia" : "um visitante do site";
  return `${conhecimento}\n\n# Contexto desta conversa\n- Quem está falando: ${quem}.\n- Barbearia aberta: ${ctx.slug || "nenhuma"}.\n- Tela: ${ctx.pagina || "não informada"}.`;
}

export type DadosChamado = { assunto: string; mensagem: string; nome: string | null; contato: string | null };

export function dadosChamado(input: any, conversa: Msg[]): DadosChamado {
  const assunto = limpa(input?.assunto, 140) || "Pedido de ajuda";
  const resumo = limpa(input?.resumo, 3000);
  const ultimaUser = [...conversa].reverse().find((m) => m.role === "user")?.content || "";
  return {
    assunto,
    mensagem: resumo || ultimaUser || assunto,
    nome: limpa(input?.nome, 80) || null,
    contato: limpa(input?.contato, 120) || null,
  };
}

/** Texto final da resposta da Messages API. */
export function textoDaResposta(data: any) {
  return (data?.content || []).filter((b: any) => b?.type === "text").map((b: any) => b.text).join("\n").trim();
}

export function pedidoDeChamado(data: any) {
  return (data?.content || []).find((b: any) => b?.type === "tool_use" && b?.name === "abrir_chamado") || null;
}
