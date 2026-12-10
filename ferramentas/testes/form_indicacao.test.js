// Teste do formulário Indique e Ganhe (assets/js/indicacao.js), sem navegador e sem rede.
//
// Como rodar (a partir da raiz do projeto, precisa do Node):
//   node ferramentas/testes/form_indicacao.test.js
//
// Ele monta um "DOM de mentira" e um fetch de mentira, carrega o script de verdade e confere:
// botão travado até marcar as duas caixas, corpo enviado ao banco, mensagens de erro e sucesso.
// Se mudar os `name="..."` do formulário (ferramentas/indicacao.py), ajuste aqui também.
const fs = require("fs");
const path = require("path");
const src = fs.readFileSync(path.join(__dirname, "../../assets/js/indicacao.js"), "utf8");

let chamadas = [], resposta, dados = {}, handlers = {};
const status = { textContent: "", classList: { toggle() {} } };
const botao = { disabled: true };
const dica = { hidden: false };
const caixa = (nome) => ({ name: nome, checked: false, ouvintes: {}, addEventListener(e, f) { this.ouvintes[e] = f; } });
const cTerceiro = caixa("aceite_terceiro"), cRegras = caixa("aceite_regras");
const form = {
  hidden: true, dataset: { versao: "v-teste" }, resetado: false, reportValidity: () => true, campoTel: { value: "", ouvintes: {}, addEventListener(e, f) { this.ouvintes[e] = f; } }, querySelectorAll() { return [this.campoTel]; },
  reset() { this.resetado = true; cTerceiro.checked = false; cRegras.checked = false; },
  querySelector(s) {
    return { ".form-status": status, "button[type=submit]": botao,
      "[name=aceite_terceiro]": cTerceiro, "[name=aceite_regras]": cRegras }[s];
  },
  addEventListener: (e, f) => (handlers[e] = f),
};
const aviso = { hidden: false };
global.document = { getElementById: (id) => ({ "form-indicacao": form, "indicacao-indisponivel": aviso, "indicacao-dica": dica }[id]) };
global.window = { EE_SUPABASE: { url: "https://x.supabase.co/", chave: "pub" } };
global.FormData = class { get(k) { return dados[k] ?? null; } };
global.fetch = async (url, opt) => { chamadas.push({ url, opt }); return resposta; };
eval(src);

const ok = { nome: "Ana", fone: "(35) 99938-1046", pix: "", ind_nome: "João", ind_fone: "35 98888-7777", servico: "", obs: "",
  aceite_regras: "on", aceite_terceiro: "on", site: "" };
const marcar = (a, b) => { cTerceiro.checked = a; cRegras.checked = b; cTerceiro.ouvintes.change(); cRegras.ouvintes.change(); };
const enviar = async (d) => { dados = d; chamadas = []; status.textContent = ""; await handlers.submit({ preventDefault() {} }); };

// máscara de digitação do telefone
const digita = (v) => { form.campoTel.value = v; form.campoTel.ouvintes.input(); return form.campoTel.value; };
for (const [entra, sai] of [["35", "(35"], ["359", "(35) 9"], ["3599938", "(35) 9993-8"], ["35999381046", "(35) 99938-1046"], ["+55 35 99938-1046", "(35) 99938-1046"], ["35a99938-1046999", "(35) 99938-1046"], ["", ""]])
  if (digita(entra) !== sai) { console.log("FALHA máscara:", entra, "->", digita(entra), "esperado", sai); process.exitCode = 1; }

(async () => {
  const falhas = [];
  const confere = (c, m) => { if (!c) falhas.push(m); };
  resposta = { ok: true, json: async () => ({}) };

  confere(aviso.hidden && !form.hidden, "com config, mostra o formulário e esconde o aviso");
  confere(botao.disabled === true && dica.hidden === false, "botão nasce travado e a dica aparece");
  marcar(true, false); confere(botao.disabled === true, "só uma caixa marcada: continua travado");
  marcar(false, true); confere(botao.disabled === true, "só a outra caixa marcada: continua travado");
  marcar(true, true); confere(botao.disabled === false && dica.hidden === true, "duas caixas: libera o botão e some a dica");

  await enviar(ok);
  const b = JSON.parse(chamadas[0].opt.body);
  confere(chamadas[0].url === "https://x.supabase.co/rest/v1/rpc/enviar_indicacao", "URL da função: " + chamadas[0].url);
  confere(chamadas[0].opt.headers.apikey === "pub" && chamadas[0].opt.headers.Authorization === "Bearer pub", "cabeçalhos");
  confere(b.p_aceite_regras === true && b.p_aceite_terceiro === true && b.p_versao === "v-teste", "aceites e versão no corpo");
  confere(b.p_ind_nome === "João" && b.p_fone === "(35) 99938-1046", "campos no corpo");
  confere(/recebida/i.test(status.textContent) && form.resetado, "mensagem de sucesso e reset");
  confere(botao.disabled === true, "depois de enviar, o botão trava de novo");

  marcar(true, true);
  await enviar({ ...ok, fone: "123" });
  confere(chamadas.length === 0 && /telefones/i.test(status.textContent), "telefone inválido não envia");

  resposta = { ok: false, status: 400, json: async () => ({ message: "auto_indicacao" }) };
  await enviar(ok);
  confere(/não pode ser o seu/.test(status.textContent), "erro auto_indicacao: " + status.textContent);
  confere(botao.disabled === false, "após erro, com as caixas marcadas, o botão volta a ligar");

  resposta = { ok: false, status: 500, json: async () => { throw new Error("x"); } };
  await enviar(ok);
  confere(/Não foi possível/.test(status.textContent), "erro genérico: " + status.textContent);

  console.log(falhas.length ? "FALHAS:\n- " + falhas.join("\n- ") : "OK: todas as verificações do formulário passaram");
  process.exit(falhas.length ? 1 : 0);
})();
