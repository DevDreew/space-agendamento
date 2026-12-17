import test from "node:test";
import assert from "node:assert/strict";
import { dadosChamado, LIMITES, limparContexto, limparConversa, pedidoDeChamado, sistema, textoDaResposta } from "./logica.ts";

test("limparConversa corta tamanho, quantidade e começa pelo usuário", () => {
  const muitas = Array.from({ length: 30 }, (_, i) => ({ role: i % 2 ? "assistant" : "user", content: "m" + i }));
  const c = limparConversa([{ role: "assistant", content: "oi" }, ...muitas, { role: "system", content: "x" }, { role: "user", content: "" }]);
  assert.ok(c.length <= LIMITES.mensagens);
  assert.equal(c[0].role, "user");
  assert.ok(c.every((m) => m.role === "user" || m.role === "assistant"));
  assert.equal(limparConversa([{ role: "user", content: "a".repeat(5000) }])[0].content.length, LIMITES.caracteres);
  assert.deepEqual(limparConversa("lixo"), []);
});

test("limparContexto aceita só papéis conhecidos e slug limpo", () => {
  assert.deepEqual(limparContexto({ papel: "admin", slug: "Barbearia-Bryan/../x" }), { papel: "visitante", slug: "barbearia-bryanx", pagina: null });
  assert.equal(limparContexto({ papel: "barbeiro" }).papel, "barbeiro");
});

test("dadosChamado usa o resumo ou a última fala do usuário", () => {
  const conv = [{ role: "user" as const, content: "meu WhatsApp não chega" }];
  assert.equal(dadosChamado({ assunto: "Aviso" }, conv).mensagem, "meu WhatsApp não chega");
  const d = dadosChamado({ assunto: "", resumo: "detalhe", nome: " Ana ", contato: "" }, conv);
  assert.equal(d.assunto, "Pedido de ajuda");
  assert.equal(d.nome, "Ana");
  assert.equal(d.contato, null);
});

test("lê texto e pedido de chamado da resposta da IA", () => {
  const data = { content: [{ type: "text", text: "Vou abrir." }, { type: "tool_use", id: "t1", name: "abrir_chamado", input: { assunto: "x", resumo: "y" } }] };
  assert.equal(textoDaResposta(data), "Vou abrir.");
  assert.equal(pedidoDeChamado(data).id, "t1");
  assert.equal(pedidoDeChamado({ content: [{ type: "text", text: "ok" }] }), null);
});

test("sistema inclui contexto da conversa", () => {
  const s = sistema("BASE", { papel: "barbeiro", slug: "teste", pagina: "painel" });
  assert.match(s, /BASE/);
  assert.match(s, /barbeiro/);
  assert.match(s, /teste/);
});
