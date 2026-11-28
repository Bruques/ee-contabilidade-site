/* E&E Contabilidade — comportamento do site
   Preencha CONFIG quando os dados reais forem fornecidos. Nada aqui é inventado. */

const CONFIG = {
  whatsapp: "",   // TODO: número com DDI+DDD, só dígitos. Ex.: "5535999999999"
  whatsappDemo: "12025550147", // Número reservado para ficção. Usado só no atendimento guiado.
  telefone: "",   // TODO: telefone para exibição
  email: "",      // TODO: e-mail
  instagram: "",  // TODO: URL completa do Instagram
  formEndpoint: "", // TODO: endpoint de envio do formulário (ex.: Formspree/backend)
  mensagemWhatsapp: "Olá! Vim pelo site da E&E Contabilidade e gostaria de falar com uma especialista.",
};

document.documentElement.classList.remove("no-js");

// Os canais aparecem quando seus dados reais estão configurados.
const makeWhatsAppURL = (number, text) => `https://wa.me/${number}?text=${encodeURIComponent(text)}`;
const whatsappURL = CONFIG.whatsapp
  ? makeWhatsAppURL(CONFIG.whatsapp, CONFIG.mensagemWhatsapp)
  : "";
const linksContato = {
  whatsapp: whatsappURL,
  telefone: CONFIG.telefone && `tel:${CONFIG.telefone.replace(/[^+\d]/g, "")}`,
  email: CONFIG.email && `mailto:${CONFIG.email}`,
  instagram: CONFIG.instagram,
};
if (whatsappURL) {
  document.querySelectorAll("[data-wa]").forEach((link) => {
    link.href = whatsappURL;
    link.target = "_blank";
    link.rel = "noopener";
    link.hidden = false;
  });
}
document.querySelectorAll("[data-contact]:not([data-wa])").forEach((link) => {
  const url = linksContato[link.dataset.contact];
  if (!url) return;
  link.href = url;
  link.hidden = false;
});

// Menu mobile
const toggle = document.querySelector(".nav-toggle");
const nav = document.querySelector(".main-nav");
if (toggle && nav) {
  const setOpen = (open) => {
    nav.classList.toggle("open", open);
    toggle.setAttribute("aria-expanded", String(open));
    toggle.setAttribute("aria-label", open ? "Fechar menu" : "Abrir menu");
  };
  toggle.addEventListener("click", () => setOpen(!nav.classList.contains("open")));
  nav.addEventListener("click", (event) => {
    if (event.target.closest("a")) setOpen(false);
  });
  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && nav.classList.contains("open")) {
      setOpen(false);
      toggle.focus();
    }
  });
  document.addEventListener("click", (event) => {
    if (!nav.contains(event.target) && !toggle.contains(event.target)) setOpen(false);
  });
  window.matchMedia("(max-width: 1120px)").addEventListener("change", () => setOpen(false));
}

// Link ativo conforme a seção visível (só na home)
const secoes = [...document.querySelectorAll("main section[id]")];
const links = [...document.querySelectorAll(".main-nav a[href*='#']")];
if (secoes.length && "IntersectionObserver" in window) {
  const io = new IntersectionObserver((entries) => {
    entries.forEach((e) => {
      if (!e.isIntersecting) return;
      links.forEach((l) => l.classList.toggle("ativo", l.hash === (e.target.id === "assessoria" ? "#servicos" : `#${e.target.id}`)));
    });
  }, { rootMargin: "-40% 0px -55% 0px" });
  secoes.forEach((s) => io.observe(s));
}

// Apenas os elementos escolhidos se movem, uma vez, ao entrar na tela.
const scrollReveals = document.querySelectorAll("[data-scroll-reveal]");
const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
if (scrollReveals.length && "IntersectionObserver" in window && !reducedMotion.matches) {
  const observer = new IntersectionObserver((entries) => {
    entries.forEach(({ isIntersecting, target }) => {
      if (!isIntersecting) return;
      if (!reducedMotion.matches) target.classList.add("scroll-revealed");
      observer.unobserve(target);
    });
  }, { rootMargin: "0px 0px -9% 0px" });
  scrollReveals.forEach((element) => observer.observe(element));
}

// As fotos continuam acessíveis diretamente se o diálogo não estiver disponível.
const gallery = document.querySelector(".galeria");
const photoDialog = document.querySelector(".photo-dialog");
if (gallery && photoDialog?.showModal) {
  const photo = photoDialog.querySelector("img");
  const caption = photoDialog.querySelector("figcaption");
  gallery.addEventListener("click", (event) => {
    const link = event.target.closest("a");
    if (!link || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    caption.textContent = link.querySelector("img").alt;
    photo.src = link.href;
    photoDialog.showModal();
  });
}

// O atendimento prepara um rascunho no navegador. O envio fica a cargo do visitante.
const contactGuide = document.getElementById("atendimento");
if (contactGuide) {
  const topics = [...contactGuide.querySelectorAll("[name=topico]")];
  const result = document.getElementById("atendimento-resultado");
  const tip = document.getElementById("atendimento-dica");
  const city = document.getElementById("atendimento-municipio");
  const message = document.getElementById("atendimento-mensagem");
  const whatsapp = document.getElementById("atendimento-whatsapp");
  const note = document.getElementById("atendimento-nota");
  const destination = CONFIG.whatsapp || CONFIG.whatsappDemo;

  const updateMessage = () => {
    const selected = topics.find((topic) => topic.checked);
    if (!selected) return;
    const municipality = city.value.trim().replace(/\s+/g, " ");
    const location = municipality ? `Minha propriedade fica em ${municipality}. ` : "";
    message.value = `Olá, equipe da E&E! Preciso de ${selected.dataset.message}. ${location}Podem me orientar sobre os próximos passos?`;
    whatsapp.href = makeWhatsAppURL(destination, message.value);
  };

  const showTopic = () => {
    const selected = topics.find((topic) => topic.checked);
    if (!selected) return;
    result.hidden = false;
    tip.textContent = selected.dataset.tip;
    updateMessage();
  };

  contactGuide.addEventListener("change", (event) => {
    if (event.target.name === "topico") showTopic();
  });
  city.addEventListener("input", updateMessage);
  note.textContent = CONFIG.whatsapp
    ? "O texto abre pronto para você confirmar o envio no WhatsApp."
    : "Modo demonstração. O número é fictício e a E&E não recebe mensagens por ele.";
  const initialTopic = new URLSearchParams(window.location.search).get("assunto");
  const preselected = topics.find((topic) => topic.value === initialTopic);
  if (preselected) preselected.checked = true;
  contactGuide.hidden = false;
  showTopic();
}

// Formulário
const form = document.getElementById("form-contato");
if (form && CONFIG.formEndpoint) {
  document.getElementById("atendimento-email").hidden = false;
  form.hidden = false;
  const status = form.querySelector(".form-status");
  const mostrar = (msg, ok) => {
    status.textContent = msg;
    status.classList.toggle("ok", ok);
  };
  form.addEventListener("submit", async (ev) => {
    ev.preventDefault();
    if (!form.reportValidity()) return;
    try {
      const res = await fetch(CONFIG.formEndpoint, { method: "POST", body: new FormData(form), headers: { Accept: "application/json" } });
      if (!res.ok) throw new Error(res.status);
      form.reset();
      mostrar("Mensagem enviada! Retornaremos em breve.", true);
    } catch {
      mostrar("Não foi possível enviar agora. Tente novamente.", false);
    }
  });
}
