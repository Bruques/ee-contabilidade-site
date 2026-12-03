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

  /* ---------- rolagem suave ---------- */
  let lenis = null;
  if (!reduced && window.Lenis) {
    lenis = new window.Lenis({ lerp: 0.1 });
    const raf = (time) => { lenis.raf(time); requestAnimationFrame(raf); };
    requestAnimationFrame(raf);
  }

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
        panel.style.removeProperty("--shade");
        panel.firstElementChild.style.transform = "";
      }
    });
    footer.classList.toggle("reveal", on && footer.offsetHeight < vh);
  };

  /* ---------- quadro a quadro ---------- */
  const navLinks = [...document.querySelectorAll(".main-nav a[href^='#']")];
  const parallax = [...document.querySelectorAll("[data-parallax]")];
  let lastY = window.scrollY;
  let queued = false;

  const update = () => {
    queued = false;
    const vh = window.innerHeight;
    const y = window.scrollY;

    // cabeçalho some ao descer e volta ao subir
    header.classList.toggle("solid", y > Math.min(vh, panels[0].offsetHeight) * 0.6);
    const menuOpen = document.querySelector(".main-nav.open");
    if (y < vh * 0.5 || y < lastY - 4 || menuOpen) header.classList.remove("away");
    else if (y > lastY + 4) header.classList.add("away");
    lastY = y;

    if (curtainOn()) {
      panels.forEach((panel, i) => {
        const next = panels[i + 1];
        if (!next) return;
        // aberturas mais baixas que a tela começam sem sombra
        const p = clamp(1 - next.getBoundingClientRect().top / Math.min(vh, panel.offsetHeight));
        panel.style.setProperty("--shade", (p * 0.55).toFixed(3));
        // a seção coberta sobe a cerca de 7,5% da velocidade da rolagem
        panel.firstElementChild.style.transform = p > 0 ? `translate3d(0, ${(-p * vh * 0.075).toFixed(1)}px, 0)` : "";
      });
    }

    if (motion) {
      parallax.forEach((img) => {
        const box = img.parentElement.getBoundingClientRect();
        if (box.bottom < 0 || box.top > vh) return;
        const p = (box.top + box.height / 2 - vh / 2) / (vh + box.height);
        img.style.transform = `translate3d(0, ${(p * box.height * -0.07).toFixed(1)}px, 0)`;
      });
    }

    let current = panels[0];
    panels.forEach((panel) => { if (panel.getBoundingClientRect().top < vh * 0.45) current = panel; });
    const id = { equipe: "sobre", "livro-caixa": "servicos" }[current.id] || current.id;
    navLinks.forEach((link) => link.classList.toggle("ativo", link.hash === `#${id}`));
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
    if (lenis) lenis.scrollTo(y, { immediate: instant, duration: 1.4, force: true });
    else window.scrollTo({ top: y, behavior: instant || reduced ? "auto" : "smooth" });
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
    let elapsed = 0;
    let stopped = reduced;
    let paused = false;

    const show = (i) => {
      index = (i + chips.length) % chips.length;
      elapsed = 0;
      chips.forEach((chip, n) => chip.setAttribute("aria-pressed", String(n === index)));
      slides.forEach((el) => el.classList.toggle("on", Number(el.dataset.slide) === index));
      counter.textContent = String(index + 1).padStart(2, "0");
      thumb.style.transform = `translateX(${index * 100}%)`;
      const chip = chips[index];
      const strip = chip.parentElement;
      if (strip.scrollWidth > strip.clientWidth) strip.scrollTo({ left: chip.offsetLeft - 20, behavior: reduced ? "auto" : "smooth" });
    };
    // Depois que a pessoa escolhe, a troca automática para.
    const choose = (i) => { stopped = true; hero.style.setProperty("--progress", 1); show(i); };

    chips.forEach((chip, i) => chip.addEventListener("click", () => choose(i)));
    hero.querySelectorAll("[data-step]").forEach((b) => b.addEventListener("click", () => choose(index + Number(b.dataset.step))));
    hero.addEventListener("pointerover", (e) => { paused = Boolean(e.target.closest("a, button, .slide-text")); });
    hero.addEventListener("pointerleave", () => { paused = false; });

    if (!reduced) {
      let before = performance.now();
      const tick = (now) => {
        const delta = Math.min(100, now - before);
        before = now;
        if (!stopped && !paused && window.scrollY < window.innerHeight * 0.5 && !hero.contains(document.activeElement)) {
          elapsed += delta;
          hero.style.setProperty("--progress", clamp(elapsed / DURATION).toFixed(3));
          if (elapsed >= DURATION) show(index + 1);
        }
        requestAnimationFrame(tick);
      };
      requestAnimationFrame(tick);
    }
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
