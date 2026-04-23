// NeuralNest — small interactive layer: navbar, reveals, stats, form, to-top.

(() => {
  const $ = (s, el = document) => el.querySelector(s);
  const $$ = (s, el = document) => [...el.querySelectorAll(s)];

  /* ---------- Footer year ---------- */
  const year = $("#year");
  if (year) year.textContent = new Date().getFullYear();

  /* ---------- Navbar scrolled state ---------- */
  const navbar = $("#navbar");
  const onScroll = () => {
    if (!navbar) return;
    navbar.classList.toggle("scrolled", window.scrollY > 12);
    if (toTop) toTop.classList.toggle("visible", window.scrollY > 480);
  };
  window.addEventListener("scroll", onScroll, { passive: true });

  /* ---------- Mobile nav toggle ---------- */
  const navToggle = $("#navToggle");
  const navLinks = $("#navLinks");
  if (navToggle && navLinks) {
    const closeNav = () => {
      navLinks.classList.remove("open");
      navToggle.setAttribute("aria-expanded", "false");
    };
    navToggle.addEventListener("click", () => {
      const open = navLinks.classList.toggle("open");
      navToggle.setAttribute("aria-expanded", open ? "true" : "false");
    });
    $$("a", navLinks).forEach((a) => a.addEventListener("click", closeNav));
    window.addEventListener("resize", () => {
      if (window.innerWidth > 720) closeNav();
    });
  }

  /* ---------- Active link on scroll ---------- */
  const sections = $$("main section[id]");
  const linkMap = new Map(
    $$("#navLinks a[href^='#']").map((a) => [a.getAttribute("href").slice(1), a])
  );
  if ("IntersectionObserver" in window && sections.length) {
    const io = new IntersectionObserver(
      (entries) => {
        entries.forEach((e) => {
          if (!e.isIntersecting) return;
          linkMap.forEach((a) => a.classList.remove("active"));
          const link = linkMap.get(e.target.id);
          if (link) link.classList.add("active");
        });
      },
      { rootMargin: "-45% 0px -50% 0px", threshold: 0 }
    );
    sections.forEach((s) => io.observe(s));
  }

  /* ---------- Reveal on scroll ---------- */
  const revealEls = $$(".reveal");
  if ("IntersectionObserver" in window && revealEls.length) {
    const ro = new IntersectionObserver(
      (entries) => {
        entries.forEach((e) => {
          if (e.isIntersecting) {
            e.target.classList.add("in");
            ro.unobserve(e.target);
          }
        });
      },
      { threshold: 0.12 }
    );
    revealEls.forEach((el) => ro.observe(el));
  } else {
    revealEls.forEach((el) => el.classList.add("in"));
  }

  /* ---------- Animated stat counters ---------- */
  const stats = $$(".hero-stats strong[data-count]");
  const animate = (el) => {
    const target = parseInt(el.dataset.count, 10) || 0;
    const duration = 1400;
    const start = performance.now();
    const fmt = (n) => (n >= 1000 ? (n / 1000).toFixed(n >= 10000 ? 0 : 1) + "K+" : n + "+");
    const step = (now) => {
      const p = Math.min((now - start) / duration, 1);
      const eased = 1 - Math.pow(1 - p, 3);
      el.textContent = fmt(Math.floor(target * eased));
      if (p < 1) requestAnimationFrame(step);
      else el.textContent = fmt(target);
    };
    requestAnimationFrame(step);
  };
  if ("IntersectionObserver" in window && stats.length) {
    const so = new IntersectionObserver(
      (entries) => {
        entries.forEach((e) => {
          if (e.isIntersecting) {
            animate(e.target);
            so.unobserve(e.target);
          }
        });
      },
      { threshold: 0.5 }
    );
    stats.forEach((s) => so.observe(s));
  } else {
    stats.forEach(animate);
  }

  /* ---------- Contact form validation ---------- */
  const form = $("#contactForm");
  const status = $("#formStatus");
  const setError = (name, msg) => {
    const field = form.querySelector(`[name="${name}"]`)?.closest(".field");
    const errEl = form.querySelector(`.error[data-for="${name}"]`);
    if (field) field.classList.toggle("invalid", Boolean(msg));
    if (errEl) errEl.textContent = msg || "";
  };
  const validate = () => {
    let ok = true;
    const name = form.name.value.trim();
    const email = form.email.value.trim();
    const message = form.message.value.trim();
    if (name.length < 2) { setError("name", "Please enter your name."); ok = false; } else setError("name", "");
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) { setError("email", "Enter a valid email address."); ok = false; } else setError("email", "");
    if (message.length < 10) { setError("message", "Message should be at least 10 characters."); ok = false; } else setError("message", "");
    return ok;
  };
  if (form) {
    ["name", "email", "message"].forEach((n) => {
      form[n]?.addEventListener("input", () => setError(n, ""));
    });
    form.addEventListener("submit", (e) => {
      e.preventDefault();
      if (!validate()) {
        status.style.color = "var(--danger)";
        status.textContent = "Please fix the highlighted fields.";
        return;
      }
      status.style.color = "var(--success)";
      status.textContent = "Thanks! Your message has been sent. We'll reply shortly.";
      form.reset();
    });
  }

  /* ---------- Back to top ---------- */
  const toTop = $("#toTop");
  if (toTop) {
    toTop.addEventListener("click", () => window.scrollTo({ top: 0, behavior: "smooth" }));
  }

  onScroll();
})();
