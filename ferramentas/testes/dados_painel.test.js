// Teste da camada de dados do painel (programa-indicacao/dados.js) contra um Supabase de mentira.
//
// Como rodar (da raiz do projeto, precisa do Node):  node ferramentas/testes/dados_painel.test.js
//
// Cobre: login e sessão, tradução banco <-> painel, ids temporários (negativos) virando reais,
// gravação só dos campos alterados, exclusões, renovação de token e propagação de erros.
const path = require("path");
const EEDados = require(path.join(__dirname, "../../programa-indicacao/dados.js"));

function servidor() {
  const db = { pessoas: [], indicacoes: [], seq: { pessoas: 0, indicacoes: 0 } };
  const estado = { token: "t1", refresh: "r1", n: 1, escritas: [], falhaPatch: null };
  const resp = (status, corpo) => ({ ok: status < 400, status, json: async () => corpo });
  const fetch = async (url, opt = {}) => {
    const u = new URL(url), corpo = opt.body ? JSON.parse(opt.body) : undefined, h = opt.headers || {};
    if (u.pathname === "/auth/v1/token") {
      const modo = u.searchParams.get("grant_type");
      if (modo === "password") {
        if (corpo.email !== "equipe@ee.com" || corpo.password !== "certa") return resp(400, { error_description: "Invalid login credentials" });
      } else if (corpo.refresh_token !== estado.refresh) return resp(400, { error_description: "bad refresh" });
      estado.n += 1; estado.token = "t" + estado.n; estado.refresh = "r" + estado.n;
      return resp(200, { access_token: estado.token, refresh_token: estado.refresh, expires_in: 3600, user: { email: "equipe@ee.com" } });
    }
    if (u.pathname === "/auth/v1/logout") return resp(204);
    if (h.Authorization !== `Bearer ${estado.token}`) return resp(401, { message: "JWT expired" });
    const tabela = u.pathname.replace("/rest/v1/", "");
    const id = Number((u.searchParams.get("id") || "").replace("eq.", "")) || null;
    if (opt.method === "GET") return resp(200, db[tabela].slice(Number(u.searchParams.get("offset")), Number(u.searchParams.get("offset")) + Number(u.searchParams.get("limit"))));
    estado.escritas.push({ metodo: opt.method, tabela, id, corpo });
    if (opt.method === "POST" && tabela === "rpc/limpar_dados_antigos") return resp(200, { indicacoes_apagadas: 2, pessoas_apagadas: 1 });
    if (opt.method === "POST") {
      const novas = corpo.map((l) => ({ ...l, id: ++db.seq[tabela] + 100 }));
      db[tabela].push(...novas);
      return h.Prefer === "return=representation" ? resp(201, novas) : resp(204);
    }
    if (opt.method === "PATCH") {
      if (estado.falhaPatch) return resp(400, { message: estado.falhaPatch });
      Object.assign(db[tabela].find((r) => r.id === id), corpo); return resp(204);
    }
    if (opt.method === "DELETE") {
      db[tabela] = db[tabela].filter((r) => r.id !== id);
      if (tabela === "pessoas") db.indicacoes = db.indicacoes.filter((r) => r.pessoa_id !== id);
      return resp(204);
    }
    return resp(404, { message: "?" });
  };
  return { db, estado, fetch };
}

const guardado = {};
const storage = { getItem: (k) => guardado[k] ?? null, setItem: (k, v) => (guardado[k] = v), removeItem: (k) => delete guardado[k] };

(async () => {
  const falhas = [];
  const confere = (c, m) => { if (!c) falhas.push(m); };
  const sv = servidor();
  let relogio = 1_000_000;
  const DB = EEDados.criar({ url: "https://x.supabase.co/", chave: "pub", fetch: sv.fetch, storage, agora: () => relogio });

  // --- telefone: só dígitos, sem 55; válido = 10 ou 11 dígitos
  confere(EEDados.foneBanco("+55 (35) 99938-1046") === "35999381046", "tira o 55 do país");
  confere(EEDados.foneValido("(35) 99938-1046") && EEDados.foneValido("35 3333-4444"), "aceita celular (11) e fixo (10)");
  confere(!EEDados.foneValido("") && !EEDados.foneValido("9938-1046") && !EEDados.foneValido("123"), "recusa vazio e incompleto");
  confere(EEDados.linhaPessoa({ nome: "A", fone: "55 35 99938-1046", pix: "", cliente: false }).fone === "35999381046", "pessoa vai ao banco sem 55 e só com dígitos");

  // --- login
  confere(!DB.temSessao(), "começa sem sessão");
  let erro = null; try { await DB.entrar("equipe@ee.com", "errada"); } catch (e) { erro = e; }
  confere(erro && erro.status === 400 && /credentials/i.test(erro.message), "senha errada deve falhar");
  await DB.entrar("equipe@ee.com", "certa");
  confere(DB.temSessao() && DB.email() === "equipe@ee.com" && guardado["ee-indique-sessao"], "login guarda a sessão");
  const outra = EEDados.criar({ url: "https://x.supabase.co", chave: "pub", fetch: sv.fetch, storage, agora: () => relogio });
  confere(outra.temSessao(), "nova página reaproveita a sessão guardada");

  // --- leitura (linhas como vêm do banco)
  sv.db.pessoas.push({ id: 1, nome: "Ana", fone: "35999381046", pix: null, cliente: false });
  sv.db.indicacoes.push({ id: 2, pessoa_id: 1, nome: "Sítio X", fone: "", servico: "", obs: "", etapa: "novo", d_indicada: "2026-12-09",
    d_fechou: null, d_recebido: null, d_pago: null, d_perdida: null, d_reuniao: null, d_reuniao_realizada: null, d_retorno: null,
    proximo: "", etapa_anterior: "", antes_da_reuniao: "novo", previsto: null, forma: "", combinado: null, valor: "1000.50",
    origem: "site", repetida: true, aceite_terceiro: true });
  let S = await DB.carregar();
  confere(S.pessoas[0].fone === "(35) 99938-1046" && S.pessoas[0].pix === "", "pessoa: telefone formatado, pix nulo vira ''");
  confere(S.ind[0].dFechou === "" && S.ind[0].valor === 1000.5 && S.ind[0].combinado === null, "indicação: datas nulas viram '', numeric vira número");
  confere(S.ind[0].origem === "site" && S.ind[0].repetida === true && S.ind[0].pessoa === 1, "origem, repetida e pessoa");
  let base = EEDados.instantaneo(S);

  // --- sem mudança, nenhuma escrita
  sv.estado.escritas.length = 0;
  base = await DB.sincronizar(S, base);
  confere(sv.estado.escritas.length === 0, "sem mudança não grava nada");

  // --- alterar: só os campos mudados vão no PATCH
  S.ind[0].etapa = "contato"; S.ind[0].proximo = "ligar";
  base = await DB.sincronizar(S, base);
  const patch = sv.estado.escritas.find((e) => e.metodo === "PATCH");
  confere(patch && patch.tabela === "indicacoes" && patch.id === 2, "PATCH na indicação certa");
  confere(JSON.stringify(Object.keys(patch.corpo).sort()) === '["etapa","proximo"]', "PATCH só com campos mudados: " + JSON.stringify(patch?.corpo));
  confere(sv.db.indicacoes[0].etapa === "contato", "banco recebeu a mudança");

  // --- criar pessoa e indicação com ids temporários
  sv.estado.escritas.length = 0;
  S.pessoas.push({ id: -1, nome: "Beto", fone: "(35) 98888-7777", pix: "beto@pix", cliente: true });
  S.ind.push({ id: -2, pessoa: -1, nome: "Fazenda Y", fone: "", servico: "Livro Caixa", obs: "", etapa: "novo", dIndicada: "2026-12-09",
    dFechou: "", dRecebido: "", dPago: "", dPerdida: "", dReuniao: "", dReuniaoRealizada: "", dRetorno: "", proximo: "",
    etapaAnterior: "", antesDaReuniao: "novo", previsto: "", forma: "", combinado: null, valor: null });
  base = await DB.sincronizar(S, base);
  const pp = sv.estado.escritas.find((e) => e.tabela === "pessoas"), pi = sv.estado.escritas.find((e) => e.tabela === "indicacoes");
  confere(pp.corpo[0].fone === "35988887777" && pp.corpo[0].cliente === true, "pessoa nova: telefone só com dígitos");
  confere(pi.corpo[0].d_fechou === null && pi.corpo[0].combinado === null && pi.corpo[0].fone === "", "indicação nova: datas '' viram null, fone vazio fica ''");
  confere(!("id" in pi.corpo[0]) && !("origem" in pi.corpo[0]), "não manda id nem origem (o banco decide)");
  confere(S.pessoas[1].id > 0 && S.ind[1].id > 0 && S.ind[1].pessoa === S.pessoas[1].id, "ids temporários viraram reais e a ligação foi refeita");
  confere(sv.db.indicacoes.at(-1).pessoa_id === S.pessoas[1].id, "banco guardou a indicação ligada à pessoa nova");

  // --- excluir
  sv.estado.escritas.length = 0;
  const idInd = S.ind[1].id; S.ind = S.ind.filter((i) => i.id !== idInd);
  base = await DB.sincronizar(S, base);
  confere(sv.estado.escritas.some((e) => e.metodo === "DELETE" && e.tabela === "indicacoes" && e.id === idInd), "exclui indicação");
  const idPes = S.pessoas[1].id; S.pessoas = S.pessoas.filter((p) => p.id !== idPes);
  base = await DB.sincronizar(S, base);
  confere(sv.estado.escritas.some((e) => e.metodo === "DELETE" && e.tabela === "pessoas" && e.id === idPes), "exclui pessoa");

  // --- token vencido: renova e repete
  sv.estado.token = "invalidado";
  S.pessoas[0].pix = "novo-pix";
  base = await DB.sincronizar(S, base);
  confere(sv.db.pessoas[0].pix === "novo-pix", "com token vencido, renova a sessão e grava mesmo assim");

  // --- expiração por relógio
  relogio += 4_000_000; S.pessoas[0].nome = "Ana Maria";
  base = await DB.sincronizar(S, base);
  confere(sv.db.pessoas[0].nome === "Ana Maria", "renova antes de vencer pelo relógio");

  // --- erro do banco chega ao painel
  sv.estado.falhaPatch = "violates check constraint"; S.pessoas[0].nome = "A";
  erro = null; try { await DB.sincronizar(S, base); } catch (e) { erro = e; }
  confere(erro && /check constraint/.test(erro.message), "erro do banco é repassado");
  sv.estado.falhaPatch = null;

  // --- limpeza de dados antigos e saída
  const r = await DB.limparAntigas(12);
  confere(r.indicacoes_apagadas === 2, "limparAntigas chama a função do banco");
  await DB.sair();
  confere(!DB.temSessao() && !guardado["ee-indique-sessao"], "sair apaga a sessão");

  console.log(falhas.length ? "FALHAS:\n- " + falhas.join("\n- ") : "OK: todas as verificações da camada de dados passaram");
  process.exit(falhas.length ? 1 : 0);
})();
