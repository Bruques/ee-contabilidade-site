/* Camada de dados do painel Indique e Ganhe: fala com o Supabase (login + tabelas).
 *
 * Por que existe: o painel (painel.js) trabalha com objetos em memória no formato do painel
 * (camelCase, datas "" quando vazias, ids numéricos). Este arquivo traduz isso para o banco
 * (snake_case, datas null) e cuida de login, leitura e gravação. Sem bibliotecas: só fetch.
 *
 * Regras que NÃO devem ser quebradas:
 *  - Linhas novas no painel nascem com id NEGATIVO (temporário). Ao gravar, o banco devolve o id real
 *    e sincronizar() troca o id na memória. Nunca invente ids positivos no navegador: eles colidiriam
 *    com os do banco (inclusive os que o formulário do site cria).
 *  - A gravação envia só os CAMPOS que mudaram (PATCH), para duas pessoas editando a mesma
 *    indicação não apagarem o trabalho uma da outra.
 *  - Só a chave pública do Supabase passa por aqui. O token do usuário vai em Authorization.
 *
 * Testes (sem rede): node ferramentas/testes/dados_painel.test.js
 * Documentação: docs/supabase.md e docs/painel.md
 */
(function (raiz) {
  const digitos = (s) => String(s ?? "").replace(/\D/g, "");

  /* Telefone como vai ao banco: só dígitos, sem o 55 do país. Válido = 10 ou 11 dígitos (DDD + número). */
  function foneBanco(s) {
    let d = digitos(s);
    if ((d.length === 12 || d.length === 13) && d.startsWith("55")) d = d.slice(2);
    return d;
  }
  const foneValido = (s) => /^\d{10,11}$/.test(foneBanco(s));

  /* "35999381046" -> "(35) 99938-1046" (só para mostrar; no banco vai só dígitos) */
  function formataFone(d) {
    d = digitos(d);
    if (d.length === 11) return `(${d.slice(0, 2)}) ${d.slice(2, 7)}-${d.slice(7)}`;
    if (d.length === 10) return `(${d.slice(0, 2)}) ${d.slice(2, 6)}-${d.slice(6)}`;
    return d;
  }

  // Máscara de digitação: só números, no formato (35) 99999-9999. Aceita colar com +55.
  function mascaraFone(v) {
    let d = digitos(v);
    if (d.length > 11 && d.startsWith("55")) d = d.slice(2);
    d = d.slice(0, 11);
    if (d.length <= 2) return d ? `(${d}` : "";
    if (d.length <= 6) return `(${d.slice(0, 2)}) ${d.slice(2)}`;
    if (d.length <= 10) return `(${d.slice(0, 2)}) ${d.slice(2, 6)}-${d.slice(6)}`;
    return `(${d.slice(0, 2)}) ${d.slice(2, 7)}-${d.slice(7)}`;
  }

  /* ---------- tradução painel <-> banco ---------- */
  const CAMPOS_P = ["nome", "fone", "pix", "cliente"];
  const CAMPOS_I = ["pessoa", "nome", "fone", "servico", "obs", "etapa", "dIndicada", "dFechou", "dRecebido", "dPago",
    "dPerdida", "dReuniao", "dReuniaoRealizada", "dRetorno", "proximo", "etapaAnterior", "antesDaReuniao",
    "previsto", "forma", "combinado", "valor"];
  const COLUNA_I = { pessoa: "pessoa_id", dIndicada: "d_indicada", dFechou: "d_fechou", dRecebido: "d_recebido",
    dPago: "d_pago", dPerdida: "d_perdida", dReuniao: "d_reuniao", dReuniaoRealizada: "d_reuniao_realizada",
    dRetorno: "d_retorno", etapaAnterior: "etapa_anterior", antesDaReuniao: "antes_da_reuniao" };
  const DATAS = new Set(["dIndicada", "dFechou", "dRecebido", "dPago", "dPerdida", "dReuniao", "dReuniaoRealizada", "dRetorno", "previsto"]);
  const coluna = (campo) => COLUNA_I[campo] || campo;

  function valorParaBanco(campo, v) {
    if (campo === "fone") return foneBanco(v);
    if (DATAS.has(campo)) return v ? v : null;
    if (campo === "combinado" || campo === "valor") return v || null;
    if (campo === "cliente") return v === true;
    if (campo === "pessoa") return v;
    return v ?? "";
  }
  const linhaPessoa = (p, campos = CAMPOS_P) => Object.fromEntries(campos.map((c) => [c, valorParaBanco(c, p[c])]));
  const linhaIndicacao = (i, campos = CAMPOS_I) => Object.fromEntries(campos.map((c) => [coluna(c), valorParaBanco(c, i[c])]));

  const doBancoPessoa = (r) => ({ id: r.id, nome: r.nome, fone: formataFone(r.fone), pix: r.pix ?? "", cliente: r.cliente === true });
  const doBancoIndicacao = (r) => ({
    id: r.id, pessoa: r.pessoa_id, nome: r.nome, fone: formataFone(r.fone), servico: r.servico ?? "", obs: r.obs ?? "",
    etapa: r.etapa, dIndicada: r.d_indicada ?? "", dFechou: r.d_fechou ?? "", dRecebido: r.d_recebido ?? "", dPago: r.d_pago ?? "",
    dPerdida: r.d_perdida ?? "", dReuniao: r.d_reuniao ?? "", dReuniaoRealizada: r.d_reuniao_realizada ?? "",
    dRetorno: r.d_retorno ?? "", proximo: r.proximo ?? "", etapaAnterior: r.etapa_anterior ?? "",
    antesDaReuniao: r.antes_da_reuniao ?? "novo", previsto: r.previsto ?? "", forma: r.forma ?? "",
    combinado: r.combinado == null ? null : Number(r.combinado), valor: r.valor == null ? null : Number(r.valor),
    origem: r.origem, repetida: r.repetida === true, aceiteTerceiro: r.aceite_terceiro === true,
  });

  /* Cópia independente do estado, usada para descobrir o que mudou depois. */
  const clona = (o) => JSON.parse(JSON.stringify(o));
  const instantaneo = (S) => ({ p: new Map(S.pessoas.map((x) => [x.id, clona(x)])), i: new Map(S.ind.map((x) => [x.id, clona(x)])) });
  const mudou = (a, b) => JSON.stringify(a ?? null) !== JSON.stringify(b ?? null);

  /* ---------- fábrica ---------- */
  function criar({ url, chave, fetch: _fetch = (...a) => fetch(...a), storage = null, agora = () => Date.now() }) {
    const base = String(url || "").replace(/\/$/, "");
    const CHAVE_SESSAO = "ee-indique-sessao";
    let sessao = null;
    try { sessao = JSON.parse(storage?.getItem(CHAVE_SESSAO) || "null"); } catch { sessao = null; }

    const guarda = (s) => {
      sessao = s;
      try { s ? storage?.setItem(CHAVE_SESSAO, JSON.stringify(s)) : storage?.removeItem(CHAVE_SESSAO); } catch { /* sem storage */ }
    };
    const erroDe = async (res) => {
      const c = await res.json().catch(() => ({}));
      const e = new Error(c.message || c.msg || c.error_description || String(res.status));
      e.status = res.status; e.codigo = c.code || c.error_code || "";
      return e;
    };
    const daResposta = (j) => ({
      access_token: j.access_token, refresh_token: j.refresh_token,
      expires_at: j.expires_at ? j.expires_at * 1000 : agora() + (j.expires_in || 3600) * 1000,
      email: j.user?.email || "",
    });

    async function renova() {
      if (!sessao?.refresh_token) throw Object.assign(new Error("sem_sessao"), { status: 401 });
      const res = await _fetch(`${base}/auth/v1/token?grant_type=refresh_token`, {
        method: "POST", headers: { apikey: chave, "Content-Type": "application/json" },
        body: JSON.stringify({ refresh_token: sessao.refresh_token }),
      });
      if (!res.ok) { guarda(null); throw Object.assign(new Error("sessao_expirada"), { status: 401 }); }
      guarda(daResposta(await res.json()));
    }

    /* Chamada autenticada ao banco. Renova o token se estiver vencendo e tenta de novo se vier 401. */
    async function pede(metodo, caminho, { corpo, prefer, tentou = false } = {}) {
      if (!sessao) throw Object.assign(new Error("sem_sessao"), { status: 401 });
      if (sessao.expires_at - 60000 < agora()) await renova();
      const res = await _fetch(`${base}/rest/v1/${caminho}`, {
        method: metodo,
        headers: { apikey: chave, Authorization: `Bearer ${sessao.access_token}`, "Content-Type": "application/json", ...(prefer ? { Prefer: prefer } : {}) },
        body: corpo === undefined ? undefined : JSON.stringify(corpo),
      });
      if (res.status === 401 && !tentou) { await renova(); return pede(metodo, caminho, { corpo, prefer, tentou: true }); }
      if (!res.ok) throw await erroDe(res);
      return res.status === 204 ? null : res.json().catch(() => null);
    }

    async function lista(tabela) {
      const todas = [];
      for (let de = 0; ; de += 1000) {
        const parte = await pede("GET", `${tabela}?select=*&order=id.asc&limit=1000&offset=${de}`);
        todas.push(...parte);
        if (parte.length < 1000) return todas;
      }
    }

    return {
      temSessao: () => !!sessao,
      email: () => sessao?.email || "",

      async entrar(email, senha) {
        const res = await _fetch(`${base}/auth/v1/token?grant_type=password`, {
          method: "POST", headers: { apikey: chave, "Content-Type": "application/json" },
          body: JSON.stringify({ email: String(email).trim(), password: senha }),
        });
        if (!res.ok) throw await erroDe(res);
        guarda(daResposta(await res.json()));
      },
      async sair() {
        try {
          if (sessao) await _fetch(`${base}/auth/v1/logout`, { method: "POST", headers: { apikey: chave, Authorization: `Bearer ${sessao.access_token}` } });
        } catch { /* sair localmente mesmo sem rede */ }
        guarda(null);
      },

      /* Lê tudo e devolve no formato do painel (ainda precisa passar por normaliza()). */
      async carregar() {
        const [pessoas, ind] = await Promise.all([lista("pessoas"), lista("indicacoes")]);
        return { pessoas: pessoas.map(doBancoPessoa), ind: ind.map(doBancoIndicacao) };
      },

      /* Grava no banco o que mudou em S desde `anterior` e devolve o novo instantâneo.
         Ordem: apagar, criar pessoas, criar indicações, alterar campos. Troca ids negativos pelos reais. */
      async sincronizar(S, anterior) {
        const idsP = new Set(S.pessoas.map((x) => x.id)), idsI = new Set(S.ind.map((x) => x.id));
        for (const id of anterior.i.keys()) if (!idsI.has(id)) await pede("DELETE", `indicacoes?id=eq.${id}`);
        for (const id of anterior.p.keys()) if (!idsP.has(id)) await pede("DELETE", `pessoas?id=eq.${id}`);   // apaga as indicações junto (cascade)

        const novasP = S.pessoas.filter((x) => x.id < 0);
        if (novasP.length) {
          const linhas = await pede("POST", "pessoas", { corpo: novasP.map((x) => linhaPessoa(x)), prefer: "return=representation" });
          const reais = new Map(novasP.map((x, k) => [x.id, linhas[k].id]));
          for (const x of novasP) {
            const antigo = x.id;
            x.id = reais.get(antigo);
            S.ind.forEach((i) => { if (i.pessoa === antigo) i.pessoa = x.id; });
          }
        }
        const novasI = S.ind.filter((x) => x.id < 0);
        if (novasI.length) {
          const linhas = await pede("POST", "indicacoes", { corpo: novasI.map((x) => linhaIndicacao(x)), prefer: "return=representation" });
          novasI.forEach((x, k) => { x.id = linhas[k].id; });
        }

        for (const x of S.pessoas) {
          const antes = anterior.p.get(x.id);
          const campos = antes ? CAMPOS_P.filter((c) => mudou(antes[c], x[c])) : [];
          if (campos.length) await pede("PATCH", `pessoas?id=eq.${x.id}`, { corpo: linhaPessoa(x, campos) });
        }
        for (const x of S.ind) {
          const antes = anterior.i.get(x.id);
          const campos = antes ? CAMPOS_I.filter((c) => mudou(antes[c], x[c])) : [];
          if (campos.length) await pede("PATCH", `indicacoes?id=eq.${x.id}`, { corpo: linhaIndicacao(x, campos) });
        }
        return instantaneo(S);
      },

      /* Apaga "Não fechou" antigas e pessoas sem indicação (função do banco; só a equipe logada). */
      limparAntigas: (meses = 12) => pede("POST", "rpc/limpar_dados_antigos", { corpo: { p_meses: meses } }),
    };
  }

  const api = { criar, instantaneo, formataFone, mascaraFone, digitos, foneBanco, foneValido, linhaIndicacao, linhaPessoa, doBancoIndicacao, doBancoPessoa };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else raiz.EEDados = api;
})(typeof window !== "undefined" ? window : globalThis);
