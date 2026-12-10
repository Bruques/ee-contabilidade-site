// Formulário "Indique e Ganhe": envia a indicação ao Supabase pela função enviar_indicacao().
// Só funciona com assets/js/supabase-config.js preenchido; sem isso a página mostra um aviso.
(() => {
  const form = document.getElementById("form-indicacao");
  const aviso = document.getElementById("indicacao-indisponivel");
  const cfg = window.EE_SUPABASE || {};
  if (!form || !cfg.url || !cfg.chave) return;

  aviso.hidden = true;
  form.hidden = false;

  const status = form.querySelector(".form-status");
  const botao = form.querySelector("button[type=submit]");
  const dica = document.getElementById("indicacao-dica");
  const caixas = [form.querySelector("[name=aceite_terceiro]"), form.querySelector("[name=aceite_regras]")];

  // O botão de enviar só liga quando as DUAS confirmações estão marcadas (pedido do dono do projeto).
  const atualizaBotao = () => {
    const pronto = caixas.every((c) => c.checked);
    botao.disabled = !pronto;
    if (dica) dica.hidden = pronto;
  };
  caixas.forEach((c) => c.addEventListener("change", atualizaBotao));
  atualizaBotao();
  const mostrar = (msg, ok) => {
    status.textContent = msg;
    status.classList.toggle("ok", ok);
    status.classList.toggle("erro", !ok);
  };
  const digitos = (s) => String(s || "").replace(/\D/g, "");
  // Máscara de digitação: só números, no formato (35) 99999-9999. Aceita colar com +55.
  const mascara = (v) => {
    let d = digitos(v);
    if (d.length > 11 && d.startsWith("55")) d = d.slice(2);
    d = d.slice(0, 11);
    if (d.length <= 2) return d ? `(${d}` : "";
    if (d.length <= 6) return `(${d.slice(0, 2)}) ${d.slice(2)}`;
    if (d.length <= 10) return `(${d.slice(0, 2)}) ${d.slice(2, 6)}-${d.slice(6)}`;
    return `(${d.slice(0, 2)}) ${d.slice(2, 7)}-${d.slice(7)}`;
  };
  form.querySelectorAll("input[type=tel]").forEach((el) => el.addEventListener("input", () => { el.value = mascara(el.value); }));
  const foneOk = (s) => {
    let d = digitos(s);
    if (/^55\d{10,11}$/.test(d)) d = d.slice(2);
    return /^\d{10,11}$/.test(d);
  };

  // Mensagens para os erros que a função do banco pode devolver.
  const ERROS = {
    aceite_obrigatorio: "Marque as duas confirmações para enviar.",
    telefone_invalido: "Confira os telefones: use DDD e número, só com números.",
    nome_invalido: "Confira os nomes: use pelo menos 2 letras.",
    auto_indicacao: "O telefone da pessoa indicada não pode ser o seu.",
    servico_invalido: "Escolha um serviço da lista.",
    texto_longo: "Algum campo ficou grande demais. Encurte e tente de novo.",
    muitas_solicitacoes: "Recebemos muitos envios agora. Tente novamente daqui a pouco.",
    limite_diario: "Você já fez várias indicações hoje. Tente novamente amanhã.",
  };

  form.addEventListener("submit", async (ev) => {
    ev.preventDefault();
    const d = new FormData(form);
    if (!form.reportValidity()) return;
    if (!foneOk(d.get("fone")) || !foneOk(d.get("ind_fone"))) return mostrar(ERROS.telefone_invalido, false);

    botao.disabled = true;
    mostrar("Enviando…", true);
    try {
      const res = await fetch(`${cfg.url.replace(/\/$/, "")}/rest/v1/rpc/enviar_indicacao`, {
        method: "POST",
        headers: { "Content-Type": "application/json", apikey: cfg.chave, Authorization: `Bearer ${cfg.chave}` },
        body: JSON.stringify({
          p_nome: d.get("nome"), p_fone: d.get("fone"), p_pix: d.get("pix"),
          p_ind_nome: d.get("ind_nome"), p_ind_fone: d.get("ind_fone"),
          p_servico: d.get("servico"), p_obs: d.get("obs"),
          p_aceite_regras: d.get("aceite_regras") === "on",
          p_aceite_terceiro: d.get("aceite_terceiro") === "on",
          p_versao: form.dataset.versao || "", p_site: d.get("site") || "",
        }),
      });
      if (!res.ok) {
        const corpo = await res.json().catch(() => ({}));
        throw new Error(corpo.message || String(res.status));
      }
      form.reset();
      mostrar("Indicação recebida! Obrigado. Vamos entrar em contato com a pessoa indicada.", true);
    } catch (e) {
      mostrar(ERROS[e.message] || "Não foi possível enviar agora. Tente novamente ou fale pelo WhatsApp.", false);
    } finally {
      atualizaBotao();   // depois do reset as caixas voltam a vazio, então o botão trava de novo
    }
  });
})();
