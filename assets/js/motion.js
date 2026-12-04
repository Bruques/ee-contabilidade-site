/* E&E Contabilidade — movimento das páginas.
   Sem JavaScript, ou com "reduzir movimento" ligado, todo o conteúdo fica visível e parado. */
(() => {
  const root = document.documentElement;
  const header = document.querySelector(".site-header");
  const panels = [...document.querySelectorAll("main > .panel")];
  const main = document.querySelector("main");
  const footer = document.querySelector(".site-footer");
  const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const wide = window.matchMedia("(min-width: 901px)");
  const motion = !reduced && Boolean(window.gsap);
  const clamp = (v) => Math.min(1, Math.max(0, v));

  /* ---------- cortina: cada seção fica presa enquanto a próxima sobe por cima ---------- */
  const curtainOn = () => !reduced && wide.matches;

  // Posição "natural" de uma seção. offsetTop não serve para elementos sticky.
  const panelTop = (panel) => {
    let y = main.getBoundingClientRect().top + window.scrollY;
    for (const p of panels) {
      if (p === panel) break;
      y += p.offsetHeight;
    }
    return y;
  };

  const layout = () => {
    const on = curtainOn();
    root.classList.toggle("js-curtain", on);
    const vh = window.innerHeight;
    panels.forEach((panel) => {
      panel.style.top = on ? `${Math.min(0, vh - panel.offsetHeight)}px` : "";
      if (!on) {
        panel.style.opacity = "";
        panel.style.removeProperty("--shade");
        panel.firstElementChild.style.transform = "";
      }
    });
    footer.classList.toggle("reveal", on && footer.offsetHeight < vh);
    if (!on) footer.style.opacity = "";
  };

  /* ---------- quadro a quadro ---------- */
  const navLinks = [...document.querySelectorAll(".main-nav a[href^='#']")];
  const parallax = [...document.querySelectorAll("[data-parallax]")];
  let lastY = window.scrollY;
  let queued = false;

  // só escreve no DOM quando o valor muda
  const set = (style, prop, value) => { if (style.getPropertyValue(prop) !== value) style.setProperty(prop, value); };
  let onScroll = () => {};

  const update = () => {
    queued = false;
    const vh = window.innerHeight;
    const y = window.scrollY;

    // primeiro todas as leituras, depois as escritas: intercalar força o navegador a recalcular a página várias vezes
    const rects = panels.map((panel) => panel.getBoundingClientRect());
    const boxes = motion ? parallax.map((img) => img.parentElement.getBoundingClientRect()) : [];
    const menuOpen = document.querySelector(".main-nav.open");

    // cabeçalho some ao descer e volta ao subir
    header.classList.toggle("solid", y > Math.min(vh, rects[0].height) * 0.6);
    if (y < vh * 0.5 || y < lastY - 4 || menuOpen) header.classList.remove("away");
    else if (y > lastY + 4) header.classList.add("away");
    lastY = y;

    if (curtainOn()) {
      panels.forEach((panel, i) => {
        const next = rects[i + 1];
        if (!next) return;
        // aberturas mais baixas que a tela começam sem sombra
        const p = clamp(1 - next.top / Math.min(vh, rects[i].height));
        // seção totalmente coberta deixa de ser desenhada (opacity mantém o foco por teclado)
        const covered = next.top <= 0;
        set(panel.style, "opacity", covered ? "0" : "");
        if (covered) return;
        set(panel.style, "--shade", (p * 0.55).toFixed(2));
        // a seção coberta sobe a cerca de 7,5% da velocidade da rolagem
        set(panel.firstElementChild.style, "transform", p > 0 ? `translate3d(0px, ${(-p * vh * 0.075).toFixed(1)}px, 0px)` : "");
      });
      // o rodapé fica por baixo de tudo: só é desenhado quando começa a aparecer
      if (footer.classList.contains("reveal")) set(footer.style, "opacity", rects[rects.length - 1].bottom >= vh ? "0" : "");
    }

    boxes.forEach((box, i) => {
      if (box.bottom < 0 || box.top > vh) return;
      const p = (box.top + box.height / 2 - vh / 2) / (vh + box.height);
      set(parallax[i].style, "transform", `translate3d(0px, ${(p * box.height * -0.07).toFixed(1)}px, 0px)`);
    });

    let current = panels[0];
    panels.forEach((panel, i) => { if (rects[i].top < vh * 0.45) current = panel; });
    const id = { equipe: "sobre", "livro-caixa": "servicos" }[current.id] || current.id;
    navLinks.forEach((link) => link.classList.toggle("ativo", link.hash === `#${id}`));
    onScroll();
  };
  const queue = () => {
    if (queued) return;
    queued = true;
    requestAnimationFrame(update);
  };

  layout();
  window.addEventListener("scroll", queue, { passive: true });
  window.addEventListener("resize", () => { layout(); queue(); });
  if ("ResizeObserver" in window) {
    const ro = new ResizeObserver(() => { layout(); queue(); });
    panels.forEach((panel) => ro.observe(panel));
  }

  /* ---------- âncoras (o salto nativo erra o alvo com seções sticky) ---------- */
  const goTo = (target, instant) => {
    const panel = target.closest(".panel");
    if (!panel) return false;
    const inside = target === panel ? 0 : target.getBoundingClientRect().top - panel.getBoundingClientRect().top - 90;
    // não passa do ponto em que a próxima seção começaria a cobrir esta
    const y = panelTop(panel) + (curtainOn() ? Math.min(inside, Math.max(0, panel.offsetHeight - window.innerHeight)) : inside);
    window.scrollTo({ top: y, behavior: instant || reduced ? "instant" : "smooth" });
    return true;
  };

  document.addEventListener("click", (event) => {
    const link = event.target.closest("a[href^='#']");
    if (!link || link.hash.length < 2 || event.metaKey || event.ctrlKey) return;
    const target = document.getElementById(link.hash.slice(1));
    if (!target || !goTo(target, false)) return;
    event.preventDefault();
    history.pushState(null, "", link.hash);
    if (link.classList.contains("skip-link")) {
      main.setAttribute("tabindex", "-1");
      main.focus({ preventScroll: true });
    }
  });

  window.addEventListener("load", () => {
    layout();
    const target = location.hash.length > 1 && document.getElementById(location.hash.slice(1));
    if (target) goTo(target, true);
    queue();
  });

  // Com teclado, uma seção coberta não pode esconder o elemento em foco.
  document.addEventListener("focusin", (event) => {
    if (!curtainOn() || !event.target.matches(":focus-visible")) return;
    const panel = event.target.closest(".panel");
    if (!panel) return;
    const next = panels[panels.indexOf(panel) + 1];
    const box = event.target.getBoundingClientRect();
    if (next && next.getBoundingClientRect().top < box.bottom) {
      const offset = box.top - panel.firstElementChild.getBoundingClientRect().top;
      window.scrollTo(0, panelTop(panel) + Math.max(0, offset - window.innerHeight / 2));
    }
  });

  /* ---------- carrossel da abertura (só na home) ---------- */
  const carousel = (hero) => {
    const chips = [...hero.querySelectorAll(".chip")];
    const slides = [...hero.querySelectorAll(".slide-text, .slide-card")];
    const counter = hero.querySelector(".slide-current");
    const thumb = hero.querySelector(".track i");
    const DURATION = 7000;
    let index = 0;
    let stopped = reduced;
    let hovering = false;
    let progress = null;

    // A barra de progresso é uma animação do próprio navegador: não custa JavaScript a cada quadro.
    const sync = () => {
      if (!progress) return;
      const run = !stopped && !hovering && window.scrollY < window.innerHeight * 0.5 && !hero.contains(document.activeElement);
      if (run && progress.playState !== "running") progress.play();
      else if (!run && progress.playState === "running") progress.pause();
    };
    const start = () => {
      progress?.cancel();
      progress = null;
      const bar = hero.querySelector(".slide-card.on .meter i");
      if (stopped || !bar?.animate) return;
      progress = bar.animate([{ transform: "scaleX(0)" }, { transform: "scaleX(1)" }], { duration: DURATION, fill: "forwards" });
      progress.onfinish = () => show(index + 1);
      progress.pause();
      sync();
    };

    const show = (i) => {
      index = (i + chips.length) % chips.length;
      chips.forEach((chip, n) => chip.setAttribute("aria-pressed", String(n === index)));
      slides.forEach((el) => el.classList.toggle("on", Number(el.dataset.slide) === index));
      counter.textContent = String(index + 1).padStart(2, "0");
      thumb.style.transform = `translateX(${index * 100}%)`;
      const chip = chips[index];
      const strip = chip.parentElement;
      if (strip.scrollWidth > strip.clientWidth) strip.scrollTo({ left: chip.offsetLeft - 20, behavior: reduced ? "auto" : "smooth" });
      start();
    };
    // Depois que a pessoa escolhe, a troca automática para.
    const choose = (i) => { stopped = true; hero.classList.add("manual"); show(i); };

    chips.forEach((chip, i) => chip.addEventListener("click", () => choose(i)));
    hero.querySelectorAll("[data-step]").forEach((b) => b.addEventListener("click", () => choose(index + Number(b.dataset.step))));
    hero.addEventListener("pointerover", (e) => { hovering = Boolean(e.target.closest("a, button, .slide-text")); sync(); });
    hero.addEventListener("pointerleave", () => { hovering = false; sync(); });
    hero.addEventListener("focusin", sync);
    hero.addEventListener("focusout", () => setTimeout(sync));
    onScroll = sync;
    start();
  };
  const hero = document.querySelector(".hero");
  if (hero) carousel(hero);

  /* ---------- entradas ---------- */
  if (motion && "IntersectionObserver" in window) {
    const { gsap } = window;

    // abertura: título linha a linha, depois o restante em sequência
    gsap.timeline({ defaults: { ease: "power4.out" } })
      .from(".hero .line > span, .top .line > span", { yPercent: 112, duration: 1.1, stagger: 0.14 }, 0.1)
      .from(".hero [data-intro], .top [data-intro]", { autoAlpha: 0, y: 22, duration: 0.9, stagger: 0.14 }, 0.5);

    const titles = [...document.querySelectorAll(".panel .title")];
    const rises = [...document.querySelectorAll("[data-rise]")];
    titles.forEach((t) => gsap.set(t.querySelectorAll(".line > span"), { yPercent: 112 }));
    gsap.set(rises, { opacity: 0, y: 34 });

    const count = (el) => {
      const end = Number(el.dataset.count);
      const state = { v: Number(el.dataset.from || 0) };
      el.textContent = state.v;
      gsap.to(state, { v: end, duration: 1.8, ease: "power2.out", onUpdate: () => { el.textContent = Math.round(state.v); } });
    };

    const observer = new IntersectionObserver((entries) => {
      let order = 0;
      entries.forEach(({ isIntersecting, target }) => {
        if (!isIntersecting) return;
        observer.unobserve(target);
        // teto no atraso: seções cobertas pela cortina também contam como visíveis
        const delay = Math.min(order++, 5) * 0.09;
        if (target.classList.contains("title")) {
          gsap.to(target.querySelectorAll(".line > span"), { yPercent: 0, duration: 1.1, ease: "power4.out", stagger: 0.13, delay });
          return;
        }
        gsap.to(target, { opacity: 1, y: 0, duration: 0.9, ease: "power3.out", delay, clearProps: "transform,opacity" });
        target.querySelectorAll("[data-count]").forEach(count);
      });
    }, { rootMargin: "0px 0px -8% 0px" });
    [...titles, ...rises].forEach((el) => observer.observe(el));
  }

  queue();
})();
