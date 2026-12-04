/* Painel Indique e Ganhe. Recompensa = valor integral do 1º honorário pago pelo indicado. */
const KEY = "ee-indique-ganhe-v2", KEY_ANTIGA = "ee-indique-ganhe-demo-v1";

const ETAPAS = { contato: "Em conversa", fechou: "Aguardando honorário", pagar: "A pagar", pago: "Recompensa paga", perdida: "Não fechou" };
const SERVICOS = ["Assessoria rural", "Nota fiscal", "Livro Caixa", "Imposto de Renda", "Gestão tributária", "Holding rural", "Certificado digital", "Outro"];
const FORMAS = ["Pix", "Dinheiro", "Transferência"];

/* ---------- utilidades ---------- */
const $ = (s, el = document) => el.querySelector(s);
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const brl = v => (v || 0).toLocaleString("pt-BR", { style: "currency", currency: "BRL" });
const iso = d => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
const hoje = () => iso(new Date());          // data local: toISOString() viraria o dia depois das 21h
const somaDias = (data, n) => { const d = new Date(data + "T12:00"); d.setDate(d.getDate() + n); return iso(d); };
const dias = data => Math.round((new Date(hoje() + "T12:00") - new Date(data + "T12:00")) / 864e5);
const dt = d => d ? d.split("-").reverse().join("/") : "—";
const plano = s => String(s ?? "").normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase().trim();
const digitos = s => String(s ?? "").replace(/\D/g, "");
const soma = (lista, campo = "valor") => lista.reduce((t, x) => t + (x[campo] || 0), 0);
const plural = (n, um, varios) => `${n} ${n === 1 ? um : varios}`;
/* Aceita "1000", "1.000", "1.000,50" e "1000.50". */
function dinheiro(texto) {
  let s = String(texto).replace(/[^\d.,]/g, "");
  if (s.includes(",")) s = s.replace(/\./g, "").replace(",", ".");
  else if (/^\d{1,3}(\.\d{3})+$/.test(s)) s = s.replace(/\./g, "");
  const n = Number(s);
  return s && Number.isFinite(n) && n > 0 ? Math.round(n * 100) / 100 : null;
}
const campoValor = v => v ? v.toLocaleString("pt-BR", { minimumFractionDigits: 2 }) : "";

/* ---------- dados ---------- */
const vazio = () => ({ v: 2, seq: 0, exemplo: false, pessoas: [], ind: [] });

/* Garante tipos: protege contra cópia de segurança adulterada ou incompleta. */
function normaliza(d) {
  if (!d || !Array.isArray(d.pessoas) || !Array.isArray(d.ind)) throw new Error("formato");
  const txt = s => String(s ?? "").slice(0, 300);
  const data = s => /^\d{4}-\d{2}-\d{2}$/.test(s) ? s : "";
  const num = v => Number(v) > 0 ? Number(v) : null;
  const S = vazio();
  S.exemplo = d.exemplo === true;
  S.pessoas = d.pessoas.map(p => ({ id: Number(p.id), nome: txt(p.nome), fone: txt(p.fone), pix: txt(p.pix), cliente: p.cliente === true }));
  S.ind = d.ind.map(i => ({
    id: Number(i.id), pessoa: Number(i.pessoa), nome: txt(i.nome), fone: txt(i.fone), servico: txt(i.servico), obs: txt(i.obs),
    etapa: Object.hasOwn(ETAPAS, i.etapa) ? i.etapa : "contato",
    dIndicada: data(i.dIndicada) || hoje(), dFechou: data(i.dFechou), dRecebido: data(i.dRecebido), dPago: data(i.dPago), dPerdida: data(i.dPerdida),
    previsto: data(i.previsto), forma: txt(i.forma), combinado: num(i.combinado), valor: num(i.valor),
  }));
  S.seq = Math.max(0, ...S.pessoas.map(p => p.id), ...S.ind.map(i => i.id));
  return S;
}

/* Converte o que foi registrado na primeira versão. A chave antiga não é apagada. */
function migra(a) {
  const etapa = { contato: "contato", fechou: "fechou", pagou: "pagar", final: "pago" };
  return normaliza({
    pessoas: a.indicadores,
    ind: a.indicacoes.map(i => {
      const e = etapa[i.etapa] || "contato", recebeu = e === "pagar" || e === "pago";
      return { id: i.id, pessoa: i.ind, nome: i.nome, etapa: e, dIndicada: i.data, dRecebido: recebeu ? i.data : "", combinado: i.hon, valor: recebeu ? i.hon : null };
    }),
  });
}

function carrega() {
  try {
    const atual = localStorage.getItem(KEY);
    if (atual) return normaliza(JSON.parse(atual));
    const antiga = localStorage.getItem(KEY_ANTIGA);
    if (antiga) return migra(JSON.parse(antiga));
  } catch (e) { console.warn("Não foi possível ler os dados salvos", e); }
  return vazio();
}

let S = carrega();
function salva() {
  try { localStorage.setItem(KEY, JSON.stringify(S)); }
  catch (e) { toast("Atenção: o navegador não salvou os dados"); }
}

const pessoa = id => S.pessoas.find(p => p.id === id) || { id: 0, nome: "?", fone: "", pix: "" };
const indicacao = id => S.ind.find(i => i.id === id);
const de = etapa => S.ind.filter(i => i.etapa === etapa);
/* O prazo ainda não foi definido: a data é opcional e só há atraso quando ela existe. */
const atrasada = i => i.etapa === "pagar" && i.previsto !== "" && i.previsto < hoje();
const fechadas = lista => lista.filter(i => ["fechou", "pagar", "pago"].includes(i.etapa));

function exemplo() {
  const d = n => somaDias(hoje(), -n);
  const p = (id, nome, cliente, pix) => ({ id, nome, cliente, pix, fone: "" });
  return normaliza({
    exemplo: true,
    pessoas: [p(1, "João (exemplo)", true, "joao@exemplo.com"), p(2, "Maria (exemplo)", false, "maria@exemplo.com"), p(3, "Pedro (exemplo)", false, "")],
    ind: [
      { id: 4, pessoa: 1, nome: "Sítio Esperança", previsto: d(4), servico: "Livro Caixa", etapa: "pagar", dIndicada: d(40), dFechou: d(30), dRecebido: d(9), valor: 1000, combinado: 1000 },
      { id: 5, pessoa: 1, nome: "Fazenda Boa Vista", servico: "Assessoria rural", etapa: "fechou", dIndicada: d(20), dFechou: d(6), combinado: 800 },
      { id: 6, pessoa: 2, nome: "Chácara das Flores", servico: "Imposto de Renda", etapa: "pagar", dIndicada: d(25), dFechou: d(15), dRecebido: d(1), valor: 600, combinado: 600 },
      { id: 7, pessoa: 3, nome: "Sítio São José", servico: "Nota fiscal", etapa: "contato", dIndicada: d(22) },
      { id: 8, pessoa: 2, nome: "Rancho Alegre", servico: "Holding rural", etapa: "pago", dIndicada: d(70), dFechou: d(60), dRecebido: d(45), dPago: d(43), forma: "Pix", valor: 1200, combinado: 1200 },
      { id: 9, pessoa: 3, nome: "Sítio Primavera", servico: "Certificado digital", etapa: "perdida", dIndicada: d(35), dPerdida: d(28) },
    ],
  });
}

/* ---------- mensagens ---------- */
function mensagem(i) {
  const quem = pessoa(i.pessoa).nome.replace(/\s*\(.*\)/, "").split(" ")[0];
  if (i.etapa === "pago") return `Olá, ${quem}! A recompensa de ${brl(i.valor)} pela indicação de ${i.nome} foi paga em ${dt(i.dPago)}${i.forma ? ` (${i.forma})` : ""}. Obrigada pela confiança! — E&E Contabilidade`;
  if (i.etapa === "pagar") return `Olá, ${quem}! ${i.nome}, que você indicou, já pagou o primeiro honorário. Sua recompensa é de ${brl(i.valor)}${i.previsto ? `, com pagamento previsto para ${dt(i.previsto)}` : ""}. — E&E Contabilidade`;
  if (i.etapa === "fechou") return `Olá, ${quem}! ${i.nome}, que você indicou, fechou com a gente. Assim que o primeiro honorário for pago, avisamos sobre a sua recompensa. — E&E Contabilidade`;
  return `Olá, ${quem}! Recebemos a sua indicação de ${i.nome}. Obrigada! Vamos avisando sobre o andamento. — E&E Contabilidade`;
}
function linkZap(i) {
  let n = digitos(pessoa(i.pessoa).fone);
  if (n.length === 10 || n.length === 11) n = "55" + n;
  return n.length >= 12 ? `https://wa.me/${n}?text=${encodeURIComponent(mensagem(i))}` : "";
}
const botaoAviso = i => linkZap(i)
  ? `<a class="btn" href="${linkZap(i)}" target="_blank" rel="noopener">Avisar no WhatsApp</a>`
  : `<button type="button" class="btn" data-act="copiar" data-id="${i.id}">Copiar mensagem</button>`;

/* ---------- telas ---------- */
const tag = i => atrasada(i) ? `<span class="tag t-atraso">Pagamento atrasado</span>` : `<span class="tag t-${i.etapa}">${ETAPAS[i.etapa]}</span>`;
const PROXIMO = { contato: ["fechou", "Fechou contrato"], fechou: ["pagar", "Honorário recebido"], pagar: ["pago", "Registrar pagamento"] };
const botaoProximo = i => PROXIMO[i.etapa] ? `<button type="button" class="btn forte" data-act="avancar" data-id="${i.id}">${PROXIMO[i.etapa][1]}</button>` : "";
const abrir = i => `<button type="button" class="link" data-act="ver" data-id="${i.id}">${esc(i.nome)}</button>`;
const nomePessoa = p => `<button type="button" class="link" data-act="pessoa" data-id="${p.id}">${esc(p.nome)}</button>`;

function emAndamento(i) {
  const n = S.ind.filter(x => x.pessoa === i.pessoa && x.id !== i.id && ["contato", "fechou"].includes(x.etapa)).length;
  return n ? ` · tem mais ${plural(n, "indicação", "indicações")} em andamento` : "";
}

function kpis() {
  const pagar = de("pagar"), fechou = de("fechou"), mes = hoje().slice(0, 7);
  const pagasMes = de("pago").filter(i => i.dPago.startsWith(mes));
  const atrasos = pagar.filter(atrasada).length;
  const card = (rotulo, valor, nota, cls = "") => `<div class="kpi ${cls}"><small>${rotulo}</small><strong>${valor}</strong><span>${nota}</span></div>`;
  return `<div class="kpis">
    ${card("Para pagar agora", brl(soma(pagar)), `${plural(pagar.length, "recompensa", "recompensas")}${atrasos ? ` · ${atrasos} em atraso` : ""}`, "dest")}
    ${card("Previsto para depois", brl(soma(fechou, "combinado")), `${plural(fechou.length, "contrato aguardando", "contratos aguardando")} honorário`)}
    ${card("Pago neste mês", brl(soma(pagasMes)), `${brl(soma(de("pago")))} desde o início`)}
    ${card("Indicações que fecharam", `${fechadas(S.ind).length} de ${S.ind.length}`, plural(de("contato").length, "ainda em conversa", "ainda em conversa"))}
  </div>`;
}

function fila(titulo, ajuda, lista, linha, semNada) {
  return `<section class="card"><h2>${titulo} <span class="conta">${lista.length}</span></h2><p class="sub">${ajuda}</p>
    ${lista.length ? lista.map(linha).join("") : `<p class="vazio">${semNada}</p>`}</section>`;
}

function telaInicio() {
  if (!S.ind.length) return `<section class="card"><h2>Como funciona</h2>
    <p class="sub">1. Registre quem indicou e quem foi indicado. 2. Marque quando o contrato fechar. 3. Quando o primeiro honorário cair, o painel coloca a recompensa na fila de pagamento. 4. Registre o pagamento.</p>
    <div class="rodape" style="justify-content:flex-start"><button class="btn forte" data-act="nova">Registrar a primeira indicação</button><button class="btn" data-act="exemplo">Ver com dados de exemplo</button></div></section>`;
  const pagar = de("pagar").sort((a, b) => (a.previsto || a.dRecebido).localeCompare(b.previsto || b.dRecebido));
  const fechou = de("fechou").sort((a, b) => (a.dFechou || a.dIndicada).localeCompare(b.dFechou || b.dIndicada));
  const contato = de("contato").sort((a, b) => a.dIndicada.localeCompare(b.dIndicada));
  return kpis()
    + fila("1. Pagar quem indicou", "O honorário já caiu. A recompensa é o valor inteiro.", pagar, i => {
      const p = pessoa(i.pessoa), v = i.previsto, d = v ? dias(v) : 0;
      const prazo = !v ? `a pagar` : d > 0 ? `<span class="tag t-atraso">atrasado há ${plural(d, "dia", "dias")}</span>` : d === 0 ? `<span class="tag t-pagar">pagar hoje</span>` : `pagar até ${dt(v)}`;
      return `<div class="item"><div>${nomePessoa(p)} indicou ${abrir(i)}
        <p>${prazo} · Pix: ${p.pix ? `${esc(p.pix)} <button type="button" class="link" data-act="pix" data-id="${p.id}">copiar</button>` : "<b>falta cadastrar</b>"} · honorário recebido em ${dt(i.dRecebido)}${emAndamento(i)}</p></div>
        <div class="acoes"><span class="valor">${brl(i.valor)}</span>${botaoAviso(i)}${botaoProximo(i)}</div></div>`;
    }, "Nenhum pagamento pendente.")
    + fila("2. Aguardando o 1º honorário", "Contrato fechado. Quando o dinheiro cair, marque aqui.", fechou, i => `<div class="item"><div>${abrir(i)}
      <p>Indicado por ${esc(pessoa(i.pessoa).nome)} · fechou em ${dt(i.dFechou)}${i.combinado ? ` · honorário combinado ${brl(i.combinado)}` : ""}</p></div>
      <div class="acoes">${botaoProximo(i)}</div></div>`, "Nenhum contrato aguardando pagamento.")
    + fila("3. Em conversa", "Indicados que ainda não decidiram.", contato, i => {
      const d = dias(i.dIndicada);
      return `<div class="item"><div>${abrir(i)}
      <p>Indicado por ${esc(pessoa(i.pessoa).nome)} · há ${plural(d, "dia", "dias")}${d >= 15 ? ` <span class="tag t-atraso">vale retomar o contato</span>` : ""}</p></div>
      <div class="acoes"><button type="button" class="btn" data-act="perdida" data-id="${i.id}">Não fechou</button>${botaoProximo(i)}</div></div>`;
    }, "Nenhuma conversa em aberto.");
}

const F = { busca: "", etapa: "", servico: "", mes: "", ordem: "recentes", buscaPessoa: "", tipo: "" };

function filtradas() {
  const q = plano(F.busca), qd = digitos(F.busca);
  const ordens = {
    recentes: (a, b) => b.dIndicada.localeCompare(a.dIndicada) || b.id - a.id,
    antigas: (a, b) => a.dIndicada.localeCompare(b.dIndicada) || a.id - b.id,
    valor: (a, b) => (b.valor || b.combinado || 0) - (a.valor || a.combinado || 0),
    nome: (a, b) => a.nome.localeCompare(b.nome, "pt-BR"),
  };
  return S.ind.filter(i => {
    const p = pessoa(i.pessoa);
    return (!F.etapa || i.etapa === F.etapa)
      && (!F.servico || i.servico === F.servico)
      && (!F.mes || i.dIndicada.startsWith(F.mes))
      && (!q || plano(`${i.nome} ${p.nome} ${p.pix} ${i.obs}`).includes(q) || (qd.length >= 4 && digitos(i.fone + " " + p.fone).includes(qd)));
  }).sort(ordens[F.ordem]);
}

const opcoes = (lista, atual) => lista.map(([v, r]) => `<option value="${esc(v)}"${v === atual ? " selected" : ""}>${esc(r)}</option>`).join("");

function resultadoIndicacoes() {
  const l = filtradas();
  if (!l.length) return `<p class="vazio">Nada encontrado com esses filtros. <button class="link" data-act="limpar">Limpar filtros</button></p>`;
  return `<p class="sub">${plural(l.length, "indicação", "indicações")} · ${brl(soma(l))} em honorários recebidos</p><div class="tabela"><table>
    <tr><th>Indicado</th><th>Quem indicou</th><th>Serviço</th><th>Indicado em</th><th class="num">Valor</th><th>Situação</th><th></th></tr>
    ${l.map(i => `<tr><td>${abrir(i)}</td><td>${nomePessoa(pessoa(i.pessoa))}</td><td>${esc(i.servico || "—")}</td><td>${dt(i.dIndicada)}</td>
      <td class="num">${i.valor ? brl(i.valor) : i.combinado ? `${brl(i.combinado)}<small>previsto</small>` : "—"}</td><td>${tag(i)}</td><td class="num">${botaoProximo(i)}</td></tr>`).join("")}
    </table></div>`;
}

function telaIndicacoes() {
  const meses = [...new Set(S.ind.map(i => i.dIndicada.slice(0, 7)))].sort().reverse();
  const chips = [["", "Todas"], ...Object.entries(ETAPAS)].map(([v, r]) =>
    `<button type="button" data-act="etapa" data-v="${v}" aria-pressed="${F.etapa === v}">${r} (${v ? de(v).length : S.ind.length})</button>`).join("");
  return `<section class="card"><h2>Indicações</h2>
    <div class="filtros">
      <input type="search" data-f="busca" value="${esc(F.busca)}" placeholder="Buscar por nome, telefone ou Pix" aria-label="Buscar indicação">
      <select data-f="servico" aria-label="Serviço">${opcoes([["", "Todos os serviços"], ...SERVICOS.map(s => [s, s])], F.servico)}</select>
      <select data-f="mes" aria-label="Mês">${opcoes([["", "Todos os meses"], ...meses.map(m => [m, m.split("-").reverse().join("/")])], F.mes)}</select>
      <select data-f="ordem" aria-label="Ordenar">${opcoes([["recentes", "Mais recentes"], ["antigas", "Mais antigas"], ["valor", "Maior valor"], ["nome", "Nome (A–Z)"]], F.ordem)}</select>
      <button class="btn" data-act="csv">Baixar planilha</button>
    </div>
    <div class="chips">${chips}</div>
    <div id="resultado">${resultadoIndicacoes()}</div></section>`;
}

function resumoPessoa(p) {
  const l = S.ind.filter(i => i.pessoa === p.id);
  return { p, l, fechou: fechadas(l).length, aReceber: soma(l.filter(i => i.etapa === "pagar")), recebido: soma(l.filter(i => i.etapa === "pago")) };
}

function resultadoPessoas() {
  const q = plano(F.buscaPessoa);
  const l = S.pessoas.map(resumoPessoa)
    .filter(r => (!q || plano(`${r.p.nome} ${r.p.pix} ${r.p.fone}`).includes(q)) && (!F.tipo || (F.tipo === "cliente") === r.p.cliente))
    .sort((a, b) => b.aReceber - a.aReceber || b.fechou - a.fechou || b.l.length - a.l.length);
  if (!l.length) return `<p class="vazio">Ninguém encontrado.</p>`;
  return `<div class="tabela"><table><tr><th>Pessoa</th><th class="num">Indicou</th><th class="num">Fecharam</th><th class="num">A receber</th><th class="num">Já recebeu</th></tr>
    ${l.map(r => `<tr><td>${nomePessoa(r.p)}<small>${r.p.cliente ? "Cliente da E&E" : "Não é cliente"}${r.p.pix ? "" : " · sem Pix"}</small></td>
      <td class="num">${r.l.length}</td><td class="num">${r.fechou}</td><td class="num">${brl(r.aReceber)}</td><td class="num">${brl(r.recebido)}</td></tr>`).join("")}</table></div>`;
}

function telaPessoas() {
  return `<section class="card"><h2>Quem indica</h2><p class="sub">Clientes ou não. Clique no nome para ver o histórico e atualizar Pix e telefone.</p>
    <div class="filtros">
      <input type="search" data-f="buscaPessoa" value="${esc(F.buscaPessoa)}" placeholder="Buscar pessoa" aria-label="Buscar pessoa">
      <select data-f="tipo" aria-label="Vínculo">${opcoes([["", "Todos"], ["cliente", "Clientes da E&E"], ["nao", "Não clientes"]], F.tipo)}</select>
    </div><div id="resultado">${resultadoPessoas()}</div></section>`;
}

function telaAjustes() {
  return `<section class="card"><h2>Cópia de segurança</h2><p class="sub">Os dados existem só neste navegador. Baixe uma cópia com frequência. Ela também serve para levar os dados a outro computador.</p>
      <div class="rodape" style="justify-content:flex-start">
        <button class="btn forte" data-act="backup">Baixar cópia</button>
        <label class="btn" style="margin:0">Restaurar de um arquivo<input type="file" id="restaurar" accept="application/json,.json" hidden></label>
        <button class="btn perigo" data-act="apagar">Apagar tudo</button>
      </div></section>`;
}

const TELAS = { inicio: telaInicio, indicacoes: telaIndicacoes, pessoas: telaPessoas, ajustes: telaAjustes };
const telaAtual = () => Object.hasOwn(TELAS, location.hash.slice(1)) ? location.hash.slice(1) : "inicio";

function desenha() {
  const t = telaAtual();
  $("#view").innerHTML = (S.exemplo ? `<p class="aviso">Você está vendo <b>dados de exemplo</b>. <button class="link" data-act="sair-exemplo">Apagar exemplo e começar</button></p>` : "") + TELAS[t]();
  const n = de("pagar").length;
  document.querySelectorAll("#nav a").forEach(a => {
    const alvo = a.hash.slice(1);
    alvo === t ? a.setAttribute("aria-current", "page") : a.removeAttribute("aria-current");
    if (alvo === "inicio") a.innerHTML = `O que fazer${n ? `<span class="n">${n}</span>` : ""}`;
  });
}

/* ---------- janelas ---------- */
const modal = $("#modal");
function janela(titulo, corpo, aoEnviar) {
  modal.innerHTML = `<form class="caixa" novalidate><header><h2>${titulo}</h2><button type="button" class="btn" data-act="fechar">Fechar</button></header>${corpo}<p class="erro" role="alert"></p></form>`;
  $("form", modal).onsubmit = e => {
    e.preventDefault();
    if (!aoEnviar) return;
    const f = Object.fromEntries(new FormData(e.target));
    const erro = aoEnviar(f);
    if (erro) $(".erro", modal).textContent = erro;
  };
  if (!modal.open) modal.showModal();
}
const campo = (nome, rotulo, valor = "", extra = "", cls = "") => `<div class="${cls}"><label for="m-${nome}">${rotulo}</label><input id="m-${nome}" name="${nome}" value="${esc(valor)}" maxlength="120" ${extra}></div>`;
const escolha = (nome, rotulo, lista, atual, cls = "") => `<div class="${cls}"><label for="m-${nome}">${rotulo}</label><select id="m-${nome}" name="${nome}">${opcoes(lista.map(x => [x, x || "—"]), atual)}</select></div>`;
const enviar = rotulo => `<div class="rodape"><button class="btn forte">${rotulo}</button></div>`;
const fim = texto => { salva(); modal.close(); desenha(); toast(texto); };

function formIndicacao(i) {
  const p = i ? pessoa(i.pessoa) : null;
  let avisado = "";
  const corpo = `<div class="campos">
    ${i ? "" : campo("quem", "Quem indicou *", "", `list="lista-pessoas" autocomplete="off"`, "inteiro") + `<datalist id="lista-pessoas">${S.pessoas.map(x => `<option value="${esc(x.nome)}">`).join("")}</datalist>
      ${campo("quemFone", "WhatsApp de quem indicou", "", `type="tel" placeholder="(35) 9…"`)}${campo("pix", "Pix de quem indicou")}
      <div class="inteiro"><label><input type="checkbox" name="cliente">Quem indicou já é cliente da E&E</label></div>`}
    ${campo("nome", "Quem foi indicado *", i?.nome)}${campo("fone", "Telefone do indicado", i?.fone, `type="tel"`)}
    ${escolha("servico", "Serviço de interesse", ["", ...SERVICOS], i?.servico || "")}
    ${campo("combinado", "Honorário combinado (se já souber)", campoValor(i?.combinado), `inputmode="decimal" placeholder="1.000,00"`)}
    ${campo("dIndicada", "Data da indicação", i?.dIndicada || hoje(), `type="date"`)}
    ${campo("obs", "Observação", i?.obs)}
  </div>${enviar(i ? "Salvar" : "Registrar indicação")}`;
  janela(i ? `Editar indicação` : "Nova indicação", corpo, f => {
    const nome = f.nome.trim();
    if (!nome || (!i && !f.quem.trim())) return "Preencha quem indicou e quem foi indicado.";
    const igual = S.ind.find(x => x.id !== i?.id && (plano(x.nome) === plano(nome) || (digitos(f.fone).length >= 8 && digitos(x.fone) === digitos(f.fone))));
    if (igual && avisado !== plano(nome)) {
      avisado = plano(nome);
      return `Atenção: ${igual.nome} já foi indicado por ${pessoa(igual.pessoa).nome} em ${dt(igual.dIndicada)}. Se for outra pessoa, clique em salvar de novo.`;
    }
    const dados = { nome, fone: f.fone.trim(), servico: f.servico, combinado: dinheiro(f.combinado), obs: f.obs.trim(), dIndicada: f.dIndicada || hoje() };
    if (i) Object.assign(i, dados);
    else {
      let quem = S.pessoas.find(x => plano(x.nome) === plano(f.quem));
      if (!quem) { quem = { id: ++S.seq, nome: f.quem.trim(), fone: "", pix: "", cliente: false }; S.pessoas.push(quem); }
      quem.fone = f.quemFone.trim() || quem.fone;
      quem.pix = f.pix.trim() || quem.pix;
      quem.cliente = quem.cliente || f.cliente === "on";
      S.ind.push({ id: ++S.seq, pessoa: quem.id, etapa: "contato", dFechou: "", dRecebido: "", dPago: "", dPerdida: "", previsto: "", forma: "", valor: null, ...dados });
    }
    fim(i ? "Alterações salvas" : "Indicação registrada");
  });
}

function formAvancar(i) {
  const quem = pessoa(i.pessoa), data = rotulo => campo("data", rotulo, hoje(), `type="date" max="${hoje()}"`);
  if (i.etapa === "contato") janela(`${esc(i.nome)} fechou contrato`, `<div class="campos">${data("Data do fechamento")}
    ${campo("combinado", "Honorário combinado (se já souber)", campoValor(i.combinado), `inputmode="decimal"`)}</div>${enviar("Confirmar")}`, f => {
    Object.assign(i, { etapa: "fechou", dFechou: f.data || hoje(), combinado: dinheiro(f.combinado) });
    fim("Agora é aguardar o primeiro honorário");
  });
  else if (i.etapa === "fechou") janela("1º honorário recebido", `<p class="sub">O valor recebido é a recompensa de ${esc(quem.nome)}.</p><div class="campos">
    ${campo("valor", "Valor recebido (R$) *", campoValor(i.combinado), `inputmode="decimal"`)}${data("Data em que caiu")}
    ${campo("previsto", "Data para pagar a recompensa (opcional)", "", `type="date"`)}</div>${enviar("Colocar na fila de pagamento")}`, f => {
    const valor = dinheiro(f.valor);
    if (!valor) return "Informe o valor recebido.";
    Object.assign(i, { etapa: "pagar", valor, dRecebido: f.data || hoje(), previsto: f.previsto });
    fim("Recompensa na fila de pagamento");
  });
  else if (i.etapa === "pagar") janela("Registrar pagamento", `<p class="sub">Pagar <b>${brl(i.valor)}</b> a <b>${esc(quem.nome)}</b>${quem.pix ? ` · Pix: ${esc(quem.pix)}` : ""}</p><div class="campos">
    ${escolha("forma", "Como foi pago", FORMAS, "Pix")}${data("Data do pagamento")}</div>${enviar("Confirmar pagamento")}`, f => {
    Object.assign(i, { etapa: "pago", forma: f.forma, dPago: f.data || hoje() });
    salva(); desenha(); verIndicacao(i); toast("Pagamento registrado. Avise quem indicou.");
  });
}

function desfaz(i) {
  if (i.etapa === "pago") Object.assign(i, { etapa: "pagar", dPago: "", forma: "" });
  else if (i.etapa === "pagar") Object.assign(i, { etapa: "fechou", dRecebido: "", previsto: "", valor: null });
  else if (i.etapa === "fechou") Object.assign(i, { etapa: "contato", dFechou: "" });
  else if (i.etapa === "perdida") Object.assign(i, { etapa: "contato", dPerdida: "" });
}

function verIndicacao(i) {
  const p = pessoa(i.pessoa);
  const passo = (rotulo, data, ok) => `<li class="${ok ? "ok" : ""}">${rotulo}<span>${data ? dt(data) : ""}</span></li>`;
  const linha = (r, v) => v ? `<dt>${r}</dt><dd>${v}</dd>` : "";
  const passos = i.etapa === "perdida"
    ? passo("Indicado", i.dIndicada, true) + passo("Não fechou", i.dPerdida, true)
    : passo("Indicado", i.dIndicada, true) + passo("Fechou contrato", i.dFechou, i.etapa !== "contato")
      + passo("Pagou o 1º honorário", i.dRecebido, ["pagar", "pago"].includes(i.etapa)) + passo("Recompensa paga", i.dPago, i.etapa === "pago");
  janela(esc(i.nome), `<p>${tag(i)}</p><ol class="passos">${passos}</ol><dl class="dados">
    ${linha("Quem indicou", nomePessoa(p))}${linha("Telefone do indicado", esc(i.fone))}${linha("Serviço", esc(i.servico))}
    ${linha("Honorário combinado", i.combinado && brl(i.combinado))}${linha("Recompensa", i.valor && brl(i.valor))}
    ${linha("Pagar até", i.etapa === "pagar" && i.previsto && dt(i.previsto))}${linha("Forma de pagamento", esc(i.forma))}${linha("Observação", esc(i.obs))}</dl>
    <div class="rodape">
      <button type="button" class="btn perigo esq" data-act="excluir" data-id="${i.id}">Excluir</button>
      ${i.etapa !== "contato" ? `<button type="button" class="btn" data-act="desfazer" data-id="${i.id}">Voltar uma etapa</button>` : `<button type="button" class="btn" data-act="perdida" data-id="${i.id}">Não fechou</button>`}
      <button type="button" class="btn" data-act="editar" data-id="${i.id}">Editar</button>
      ${i.etapa !== "perdida" ? botaoAviso(i) : ""}${botaoProximo(i)}
    </div>`);
}

function verPessoa(p) {
  const r = resumoPessoa(p);
  janela(esc(p.nome), `<p class="sub">${plural(r.l.length, "indicação", "indicações")} · a receber ${brl(r.aReceber)} · já recebeu ${brl(r.recebido)}</p>
    <div class="campos">${campo("nome", "Nome", p.nome, "", "inteiro")}${campo("fone", "WhatsApp", p.fone, `type="tel"`)}${campo("pix", "Chave Pix", p.pix)}
    <div class="inteiro"><label><input type="checkbox" name="cliente"${p.cliente ? " checked" : ""}>É cliente da E&E</label></div></div>
    ${enviar("Salvar dados")}
    <h3 style="margin-top:18px">Histórico</h3>${r.l.map(i => `<div class="item"><div>${abrir(i)}<p>${dt(i.dIndicada)}${i.valor ? ` · ${brl(i.valor)}` : ""}</p></div><div>${tag(i)}</div></div>`).join("") || `<p class="vazio">Sem indicações.</p>`}`, f => {
    const nome = f.nome.trim();
    if (!nome) return "Informe o nome.";
    if (S.pessoas.some(x => x.id !== p.id && plano(x.nome) === plano(nome))) return "Já existe outra pessoa com esse nome.";
    Object.assign(p, { nome, fone: f.fone.trim(), pix: f.pix.trim(), cliente: f.cliente === "on" });
    fim("Dados salvos");
  });
}

/* ---------- arquivos e avisos ---------- */
function baixa(nome, conteudo, tipo) {
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([conteudo], { type: tipo }));
  a.download = nome;
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}
function planilha() {
  const celula = v => { let s = String(v ?? ""); if (/^[=+\-@\t\r]/.test(s)) s = "'" + s; return `"${s.replace(/"/g, '""')}"`; };
  const linhas = [["Indicado", "Quem indicou", "Pix", "Serviço", "Situação", "Indicado em", "Fechou em", "Honorário recebido em", "Valor", "Recompensa paga em", "Forma", "Observação"],
    ...filtradas().map(i => [i.nome, pessoa(i.pessoa).nome, pessoa(i.pessoa).pix, i.servico, ETAPAS[i.etapa], dt(i.dIndicada), dt(i.dFechou), dt(i.dRecebido), campoValor(i.valor), dt(i.dPago), i.forma, i.obs])];
  baixa(`indicacoes-${hoje()}.csv`, "﻿" + linhas.map(l => l.map(celula).join(";")).join("\r\n"), "text/csv;charset=utf-8");
}
let relogio;
const avisoFlutuante = $("#toast"); // referência fixa: a janela troca o próprio conteúdo
function toast(t) {
  const e = avisoFlutuante;
  (modal.open ? modal : document.body).append(e);
  e.textContent = t;
  e.classList.add("on");
  clearTimeout(relogio);
  relogio = setTimeout(() => e.classList.remove("on"), 2600);
}
function copia(texto, aviso) {
  (navigator.clipboard ? navigator.clipboard.writeText(texto) : Promise.reject()).then(() => toast(aviso)).catch(() => prompt("Copie o texto:", texto));
}

/* ---------- eventos ---------- */
const ACOES = {
  nova: () => formIndicacao(),
  ver: id => verIndicacao(indicacao(id)),
  editar: id => formIndicacao(indicacao(id)),
  pessoa: id => verPessoa(pessoa(id)),
  avancar: id => formAvancar(indicacao(id)),
  desfazer: id => { const i = indicacao(id); desfaz(i); salva(); desenha(); verIndicacao(i); },
  perdida: id => { const i = indicacao(id); if (!confirm(`Marcar ${i.nome} como "não fechou"?`)) return; Object.assign(i, { etapa: "perdida", dPerdida: hoje() }); fim("Indicação arquivada"); },
  excluir: id => { if (!confirm("Excluir esta indicação? Não dá para desfazer.")) return; S.ind = S.ind.filter(i => i.id !== id); fim("Indicação excluída"); },
  copiar: id => copia(mensagem(indicacao(id)), "Mensagem copiada"),
  pix: id => copia(pessoa(id).pix, "Chave Pix copiada"),
  fechar: () => modal.close(),
  etapa: (_, el) => { F.etapa = el.dataset.v; desenha(); },
  limpar: () => { Object.assign(F, { busca: "", etapa: "", servico: "", mes: "" }); desenha(); },
  csv: planilha,
  backup: () => baixa(`copia-indique-ganhe-${hoje()}.json`, JSON.stringify(S, null, 1), "application/json"),
  exemplo: () => { if (S.ind.length || S.pessoas.length) return; S = exemplo(); salva(); desenha(); },
  "sair-exemplo": () => { if (!confirm("Apagar os dados de exemplo e o que foi registrado junto com eles?")) return; S = vazio(); salva(); desenha(); },
  apagar: () => { if (!confirm("Apagar todos os dados deste navegador? Baixe uma cópia antes.")) return; S = vazio(); salva(); desenha(); toast("Dados apagados"); },
};
document.addEventListener("click", e => {
  const el = e.target.closest("[data-act]");
  if (el && Object.hasOwn(ACOES, el.dataset.act)) ACOES[el.dataset.act](Number(el.dataset.id), el);
});
/* Filtros redesenham só o resultado, para a busca não perder o foco. */
document.addEventListener("input", e => {
  const k = e.target.dataset.f;
  if (!k) return;
  F[k] = e.target.value;
  $("#resultado").innerHTML = telaAtual() === "pessoas" ? resultadoPessoas() : resultadoIndicacoes();
});
document.addEventListener("change", e => {
  if (e.target.id === "restaurar" && e.target.files[0]) {
    e.target.files[0].text().then(t => {
      const novo = normaliza(JSON.parse(t));
      if (!confirm(`Substituir os dados atuais pela cópia com ${plural(novo.ind.length, "indicação", "indicações")}?`)) return;
      S = novo; salva(); desenha(); toast("Cópia restaurada");
    }).catch(() => toast("Esse arquivo não é uma cópia válida"));
  }
});
window.addEventListener("hashchange", () => { modal.close(); desenha(); window.scrollTo(0, 0); });
window.addEventListener("storage", e => { if (e.key === KEY) { S = carrega(); desenha(); } });
desenha();
