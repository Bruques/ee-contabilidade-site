// Teste de ponta a ponta do painel (programa-indicacao/) num Chrome de verdade, contra um Supabase de MENTIRA.
//
// Como rodar (raiz do projeto; precisa de Node 22+ e Google Chrome):
//   node ferramentas/testes/painel_e2e.js
//   CHROME="/caminho/do/chrome" SHOTS=/pasta/para/prints node ferramentas/testes/painel_e2e.js
//
// O que faz: sobe um servidor estático do projeto (porta 8801) e um "Supabase" falso (porta 8802, em
// memória), troca assets/js/supabase-config.js só nessa execução para apontar ao falso, abre o painel e
// percorre: login com senha errada e certa, leitura, indicação vinda do site, criar, editar (só os campos
// mudados), atualizar, excluir cadastro, falha ao gravar, ajustes e sair. NÃO toca no Supabase real.
const http = require("http");
const fs = require("fs");
const os = require("os");
const path = require("path");
const { spawn } = require("child_process");

const RAIZ = path.join(__dirname, "../..");
const CHROME = process.env.CHROME || "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome";
const SHOTS = process.env.SHOTS || "";
const P_SITE = 8801, P_API = 8802, P_CDP = 9333;
const falhas = [];
const confere = (c, m) => { if (!c) { falhas.push(m); console.log("  FALHA:", m); } else console.log("  ok:", m); };
const dorme = (ms) => new Promise((r) => setTimeout(r, ms));

// ---------- Supabase de mentira ----------
const db = { pessoas: [{ id: 1, nome: "Ana Silva", fone: "35999381046", pix: null, cliente: false }], indicacoes: [], seq: 100 };
db.indicacoes.push({ id: 2, pessoa_id: 1, nome: "Sítio do Site", fone: "35988887777", servico: "Livro Caixa", obs: "", etapa: "novo", d_indicada: "2026-12-09",
  d_fechou: null, d_recebido: null, d_pago: null, d_perdida: null, d_reuniao: null, d_reuniao_realizada: null, d_retorno: null, proximo: "",
  etapa_anterior: "", antes_da_reuniao: "novo", previsto: null, forma: "", combinado: null, valor: null, origem: "site", repetida: true, aceite_terceiro: true });
const api = { token: "tok", escritas: [], falhaPatch: false, saiu: false };
function servidorApi() {
  return http.createServer((req, res) => {
    const cors = { "Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "apikey, authorization, content-type, prefer", "Access-Control-Allow-Methods": "GET,POST,PATCH,DELETE,OPTIONS" };
    const fim = (status, corpo) => { res.writeHead(status, { ...cors, "Content-Type": "application/json" }); res.end(corpo === undefined ? "" : JSON.stringify(corpo)); };
    if (req.method === "OPTIONS") return fim(204);
    let b = ""; req.on("data", (d) => (b += d)); req.on("end", () => {
      const u = new URL(req.url, "http://x"), corpo = b ? JSON.parse(b) : undefined;
      if (u.pathname === "/auth/v1/token") {
        if (u.searchParams.get("grant_type") === "password" && !(corpo.email === "equipe@ee.com" && corpo.password === "certa"))
          return fim(400, { error_description: "Invalid login credentials" });
        return fim(200, { access_token: api.token, refresh_token: "ref", expires_in: 3600, user: { email: "equipe@ee.com" } });
      }
      if (u.pathname === "/auth/v1/logout") { api.saiu = true; return fim(204); }
      if (req.headers.authorization !== `Bearer ${api.token}`) return fim(401, { message: "JWT expired" });
      const t = u.pathname.replace("/rest/v1/", ""), id = Number((u.searchParams.get("id") || "").replace("eq.", "")) || null;
      if (req.method === "GET") { const o = Number(u.searchParams.get("offset")); return fim(200, db[t].slice(o, o + Number(u.searchParams.get("limit")))); }
      api.escritas.push({ metodo: req.method, tabela: t, id, corpo });
      if (req.method === "POST") {
        const novas = corpo.map((l) => ({ id: ++db.seq, origem: "painel", repetida: false, aceite_terceiro: false, ...l }));
        db[t].push(...novas); return fim(201, novas);
      }
      if (req.method === "PATCH") {
        if (api.falhaPatch) { api.falhaPatch = false; return fim(400, { message: "violates check constraint" }); }
        Object.assign(db[t].find((r) => r.id === id), corpo); return fim(204);
      }
      if (req.method === "DELETE") {
        db[t] = db[t].filter((r) => r.id !== id);
        if (t === "pessoas") db.indicacoes = db.indicacoes.filter((r) => r.pessoa_id !== id);
        return fim(204);
      }
      fim(404, { message: "?" });
    });
  });
}

// ---------- servidor estático do projeto (config do Supabase trocada só aqui) ----------
function servidorSite() {
  const tipos = { ".html": "text/html; charset=utf-8", ".js": "text/javascript", ".css": "text/css", ".png": "image/png", ".jpg": "image/jpeg", ".svg": "image/svg+xml", ".webp": "image/webp" };
  return http.createServer((req, res) => {
    let p = decodeURIComponent(new URL(req.url, "http://x").pathname);
    if (p.endsWith("/")) p += "index.html";
    if (p === "/assets/js/supabase-config.js") {
      res.writeHead(200, { "Content-Type": "text/javascript" });
      return res.end(`window.EE_SUPABASE = { url: "http://127.0.0.1:${P_API}", chave: "chave-de-teste" };`);
    }
    const arq = path.join(RAIZ, p);
    if (!arq.startsWith(RAIZ) || !fs.existsSync(arq) || fs.statSync(arq).isDirectory()) { res.writeHead(404); return res.end(); }
    res.writeHead(200, { "Content-Type": tipos[path.extname(arq)] || "application/octet-stream" });
    fs.createReadStream(arq).pipe(res);
  });
}

// ---------- controle do Chrome (CDP) ----------
async function abreChrome() {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), "ee-e2e-"));
  const proc = spawn(CHROME, ["--headless=new", `--remote-debugging-port=${P_CDP}`, `--user-data-dir=${dir}`, "--no-first-run", "--disable-gpu",
    "--force-prefers-reduced-motion", "--window-size=1280,1000", "about:blank"], { stdio: "ignore" });
  for (let k = 0; k < 50; k++) {
    try {
      const alvos = await (await fetch(`http://127.0.0.1:${P_CDP}/json/list`)).json();
      const pag = alvos.find((a) => a.type === "page");
      if (pag) return { proc, ws: new WebSocket(pag.webSocketDebuggerUrl) };
    } catch { /* ainda subindo */ }
    await dorme(200);
  }
  throw new Error("Chrome não abriu");
}

(async () => {
  const sApi = servidorApi().listen(P_API), sSite = servidorSite().listen(P_SITE);
  const { proc, ws } = await abreChrome();
  await new Promise((r) => (ws.onopen = r));
  let n = 0; const pend = new Map();
  ws.onmessage = (m) => {
    const d = JSON.parse(m.data);
    if (d.id && pend.has(d.id)) { pend.get(d.id)(d); pend.delete(d.id); }
    // erros de JavaScript da própria página aparecem aqui: ajudam a achar a causa de uma falha
    if (d.method === "Runtime.exceptionThrown") console.log("  [erro na página]", d.params.exceptionDetails.exception?.description || d.params.exceptionDetails.text);
  };
  const send = (method, params = {}) => new Promise((r) => { const i = ++n; pend.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
  const ev = async (expr) => {
    const r = await send("Runtime.evaluate", { expression: expr, awaitPromise: true, returnByValue: true });
    if (r.result?.exceptionDetails) throw new Error("JS na página: " + JSON.stringify(r.result.exceptionDetails.exception?.description || r.result.exceptionDetails));
    return r.result.result.value;
  };
  const espera = async (expr, rotulo) => { for (let k = 0; k < 60; k++) { if (await ev(expr)) return true; await dorme(150); } falhas.push("tempo esgotado: " + rotulo); console.log("  FALHA: tempo esgotado:", rotulo, "| estado da página:", await ev(`JSON.stringify({ estado: document.body.dataset.estado, erroLogin: document.querySelector('#entrar-erro')?.textContent, toast: document.querySelector('#toast')?.textContent })`)); return false; };
  const print = async (nome) => { if (!SHOTS) return; const r = await send("Page.captureScreenshot", { format: "png" }); fs.writeFileSync(path.join(SHOTS, nome), Buffer.from(r.result.data, "base64")); };
  const preenche = (sel, v) => `(() => { const e = document.querySelector(${JSON.stringify(sel)}); e.value = ${JSON.stringify(v)}; e.dispatchEvent(new Event('input', {bubbles:true})); })()`;
  const envia = (sel) => ev(`document.querySelector(${JSON.stringify(sel)}).requestSubmit()`);

  try {
    await send("Page.enable"); await send("Runtime.enable");
    await send("Page.navigate", { url: `http://127.0.0.1:${P_SITE}/programa-indicacao/` });

    console.log("Login");
    await espera(`document.body.dataset.pronto === '1' && document.body.dataset.estado === 'deslogado'`, "tela de login");
    confere(await ev(`getComputedStyle(document.querySelector('#entrar')).display !== 'none' && getComputedStyle(document.querySelector('#view')).display === 'none' && getComputedStyle(document.querySelector('#nav')).display === 'none'`), "deslogado: só o login aparece");
    await print("1-login.png");
    await ev(preenche("#e-email", "equipe@ee.com")); await ev(preenche("#e-senha", "errada")); await envia("#form-entrar");
    await espera(`document.querySelector('#entrar-erro').textContent.includes('incorretos')`, "mensagem de senha errada");
    await ev(preenche("#e-senha", "certa")); await envia("#form-entrar");
    await espera(`document.body.dataset.estado === 'logado'`, "entrou");
    confere(await ev(`!!localStorage.getItem('ee-indique-sessao')`), "sessão guardada no navegador");

    console.log("Leitura e indicação vinda do site");
    await espera(`document.querySelector('#view').textContent.includes('Sítio do Site')`, "indicação do site na tela");
    confere(await ev(`document.querySelector('#view').textContent.includes('Pelo site') && document.querySelector('#view').textContent.includes('Telefone já indicado')`), "mostra os selos 'Pelo site' e 'Telefone já indicado'");
    confere(await ev(`document.querySelector('#nav a[href="#indicacoes"] .n')?.textContent === '1'`), "menu avisa 1 indicação a contatar");
    await print("2-visao-geral.png");

    console.log("Criar indicação (ids temporários viram reais)");
    await ev(`document.querySelector('.topo [data-act=nova]').click()`);
    await espera(`!!document.querySelector('#modal form #m-quem')`, "formulário de nova indicação");
    const erroDaJanela = () => ev(`document.querySelector('#modal .erro').textContent`);
    // telefone é obrigatório: indicado incompleto, e quem indicou (pessoa nova) sem telefone, são recusados
    for (const [s, v] of [["#m-quem", "Carla Nova"], ["#m-nome", "Rancho Teste"], ["#m-fone", "123"]]) await ev(preenche(s, v));
    await envia("#modal form");
    confere(/telefone do indicado/i.test(await erroDaJanela()), "recusa telefone incompleto do indicado");
    await ev(preenche("#m-fone", "(35) 96666-2222")); await envia("#modal form");
    confere(/WhatsApp de quem indicou/i.test(await erroDaJanela()), "recusa pessoa nova sem WhatsApp de quem indicou");
    confere(!db.indicacoes.some((i) => i.nome === "Rancho Teste"), "nada foi gravado enquanto faltava telefone");
    await ev(preenche("#m-quemFone", "(35) 97777-1111"));
    await envia("#modal form");
    await espera(`document.querySelector('#toast').textContent.includes('Indicação registrada')`, "indicação registrada");
    const carla = db.pessoas.find((p) => p.nome === "Carla Nova"), rancho = db.indicacoes.find((i) => i.nome === "Rancho Teste");
    confere(carla && rancho && rancho.pessoa_id === carla.id, "banco recebeu a pessoa e a indicação ligadas");
    confere(carla.fone === "35977771111" && rancho.fone === "35966662222", "telefones gravados só com dígitos");
    confere(await ev(`S.pessoas.every(p => p.id > 0) && S.ind.every(i => i.id > 0)`), "na tela todos os ids são reais (nenhum temporário sobrou)");

    console.log("Editar grava só o que mudou");
    api.escritas.length = 0;
    await ev(`document.querySelector('[data-act=ver][data-id="2"]').click()`);
    await espera(`!!document.querySelector('#modal [data-act=negociar]')`, "janela da indicação");
    await ev(`document.querySelector('#modal [data-act=negociar]').click()`);
    await espera(`!!document.querySelector('#modal #m-proximo')`, "formulário de negociação");
    await ev(preenche("#m-proximo", "ligar amanhã")); await envia("#modal form");
    await espera(`document.querySelector('#toast').textContent.includes('negociação')`, "negociação iniciada");
    const patch = api.escritas.find((e) => e.metodo === "PATCH" && e.tabela === "indicacoes" && e.id === 2);
    confere(patch && JSON.stringify(Object.keys(patch.corpo).sort()) === '["etapa","proximo"]', "PATCH só com etapa e proximo: " + JSON.stringify(patch?.corpo));
    confere(db.indicacoes.find((i) => i.id === 2).etapa === "contato", "banco: indicação foi para 'contato'");

    console.log("Atualizar traz mudanças de outra pessoa da equipe");
    db.indicacoes.find((i) => i.id === 2).obs = "alterado por outra funcionária";
    await ev(`document.querySelector('[data-act=atualizar]').click()`);
    await espera(`S.ind.find(i => i.id === 2).obs === 'alterado por outra funcionária'`, "atualização manual");

    console.log("Falha ao gravar volta para a verdade do banco");
    api.falhaPatch = true;
    await ev(`document.querySelector('[data-act=ver][data-id="2"]').click()`);
    await espera(`!!document.querySelector('#modal [data-act=retorno]')`, "janela da indicação 2");
    await ev(`document.querySelector('#modal [data-act=retorno]').click()`);
    await espera(`!!document.querySelector('#modal #m-proximo')`, "formulário de retorno");
    await ev(preenche("#m-proximo", "texto que não vai salvar")); await envia("#modal form");
    await espera(`document.querySelector('#toast').textContent.includes('Não foi possível salvar')`, "aviso de falha ao salvar");
    confere(await ev(`S.ind.find(i => i.id === 2).proximo === 'ligar amanhã'`), "a tela voltou ao que está no banco");

    console.log("Excluir cadastro apaga a pessoa e as indicações");
    await ev(`window.confirm = () => true`);
    await ev(`ACOES['excluir-pessoa'](${carla.id})`);
    await espera(`document.querySelector('#toast').textContent.includes('Cadastro excluído')`, "cadastro excluído");
    confere(!db.pessoas.some((p) => p.id === carla.id) && !db.indicacoes.some((i) => i.nome === "Rancho Teste"), "banco: pessoa e indicação sumiram");

    console.log("Ajustes e sair");
    await ev(`location.hash = '#ajustes'`);
    await espera(`document.querySelector('#view').textContent.includes('Cópia de segurança') && document.querySelector('#view').textContent.includes('Privacidade')`, "tela de ajustes");
    await print("3-ajustes.png");
    await ev(`document.querySelector('[data-act=sair]').click()`);
    await espera(`document.body.dataset.estado === 'deslogado'`, "voltou ao login");
    confere(api.saiu && (await ev(`!localStorage.getItem('ee-indique-sessao')`)), "logout chamou o servidor e apagou a sessão");
    confere(await ev(`!document.querySelector('#view').textContent.includes('Ana Silva')`) || await ev(`getComputedStyle(document.querySelector('#view')).display === 'none'`), "dados não ficam visíveis depois de sair");
  } catch (e) {
    falhas.push("exceção: " + e.message); console.log("  EXCEÇÃO:", e.message);
  } finally {
    ws.close(); proc.kill(); sApi.close(); sSite.close();
  }
  console.log(falhas.length ? `\n${falhas.length} FALHA(S)` : "\nOK: o painel passou de ponta a ponta");
  process.exit(falhas.length ? 1 : 0);
})();
