/* Ecology Balance site behaviour. No dependencies. */
(function () {
  "use strict";
  var doc = document.documentElement;
  doc.classList.add("js");
  var ROOT = doc.getAttribute("data-root") || "/";
  var $ = function (s, c) { return (c || document).querySelector(s); };
  var $$ = function (s, c) { return Array.prototype.slice.call((c || document).querySelectorAll(s)); };
  var escHtml = function (s) { return String(s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); };

  /* header shadow + mobile menu */
  var nav = $(".nav");
  var onScroll = function () { if (nav) nav.classList.toggle("is-scrolled", window.scrollY > 8); };
  window.addEventListener("scroll", onScroll, { passive: true }); onScroll();
  var toggle = $(".menu-toggle"), menu = $("#menu");
  if (toggle && menu) {
    toggle.addEventListener("click", function () {
      var open = menu.classList.toggle("is-open");
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
      toggle.setAttribute("aria-label", open ? "Close menu" : "Open menu");
    });
    menu.addEventListener("click", function (e) { if (e.target.tagName === "A") { menu.classList.remove("is-open"); toggle.setAttribute("aria-expanded", "false"); } });
  }
  /* mark current page in menu */
  var here = location.pathname.replace(/index\.html$/, "");
  $$("#menu a").forEach(function (a) {
    var p = new URL(a.href, location.href).pathname.replace(/index\.html$/, "");
    if (p === here && p !== "/") a.setAttribute("aria-current", "page");
  });

  /* search overlay */
  var overlay = $("#search"), input = $("#search-input"), list = $("#search-results"), active = 0, lastFocus = null;
  function score(item, terms) {
    var hay = (item.t + " " + item.d + " " + item.k + " " + item.topic).toLowerCase(), s = 0;
    for (var i = 0; i < terms.length; i++) {
      if (hay.indexOf(terms[i]) === -1) return 0;
      s += item.t.toLowerCase().indexOf(terms[i]) > -1 ? 3 : 1;
    }
    return s;
  }
  function mark(text, terms) {
    var out = escHtml(text);
    terms.forEach(function (t) { if (t.length > 1) out = out.replace(new RegExp("(" + t.replace(/[.*+?^${}()|[\]\\]/g, "\\$&") + ")", "ig"), "<mark>$1</mark>"); });
    return out;
  }
  function render() {
    var idx = window.EB_INDEX || [], q = input.value.trim().toLowerCase();
    var terms = q.split(/\s+/).filter(Boolean), rows;
    if (!terms.length) rows = idx.slice(0, 6);
    else rows = idx.map(function (it) { return { it: it, s: score(it, terms) }; }).filter(function (r) { return r.s; })
      .sort(function (a, b) { return b.s - a.s; }).map(function (r) { return r.it; }).slice(0, 8);
    active = 0;
    if (!rows.length) {
      list.innerHTML = '<li class="none">No matches yet. <a href="' + ROOT + 'ask.html">Ask us about it</a> and we may write the guide.</li>';
      return;
    }
    list.innerHTML = rows.map(function (r, i) {
      return '<li role="option"><a href="' + ROOT + r.u + '"' + (i === 0 ? ' class="is-on"' : "") + '><span class="sr-topic">' + escHtml(r.topic) + "</span><strong>" + mark(r.t, terms) + "</strong><small>" + mark(r.d, terms) + "</small></a></li>";
    }).join("");
  }
  function openSearch(q) {
    if (!overlay) return;
    lastFocus = document.activeElement;
    overlay.hidden = false; document.body.style.overflow = "hidden";
    input.value = q || ""; render(); input.focus();
  }
  function closeSearch() {
    if (!overlay || overlay.hidden) return;
    overlay.hidden = true; document.body.style.overflow = "";
    if (lastFocus && lastFocus.focus) lastFocus.focus();
  }
  if (overlay) {
    input.addEventListener("input", render);
    input.addEventListener("keydown", function (e) {
      var links = $$("a", list);
      if (e.key === "ArrowDown" || e.key === "ArrowUp") {
        e.preventDefault();
        if (!links.length) return;
        links[active] && links[active].classList.remove("is-on");
        active = (active + (e.key === "ArrowDown" ? 1 : -1) + links.length) % links.length;
        links[active].classList.add("is-on"); links[active].scrollIntoView({ block: "nearest" });
      } else if (e.key === "Enter" && links[active]) { e.preventDefault(); location.href = links[active].href; }
    });
    overlay.addEventListener("click", function (e) { if (e.target === overlay) closeSearch(); });
    $$("[data-search-close]").forEach(function (b) { b.addEventListener("click", closeSearch); });
  }
  $$("[data-search-open]").forEach(function (b) { b.addEventListener("click", function () { openSearch(); }); });
  $$("[data-search-query]").forEach(function (b) { b.addEventListener("click", function () { openSearch(b.getAttribute("data-search-query")); }); });
  var heroSearch = $("[data-hero-search]");
  if (heroSearch) heroSearch.addEventListener("submit", function (e) { e.preventDefault(); openSearch($("input", heroSearch).value); });
  document.addEventListener("keydown", function (e) {
    var typing = /INPUT|TEXTAREA|SELECT/.test((e.target || {}).tagName || "");
    if ((e.key === "/" && !typing) || ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k")) { e.preventDefault(); openSearch(); }
    if (e.key === "Escape") { closeSearch(); if (menu) menu.classList.remove("is-open"); }
  });

  /* guide: reading progress + table of contents highlight */
  var bar = $(".progress span"), article = $(".prose");
  if (bar && article) {
    var tick = function () {
      var r = article.getBoundingClientRect(), total = r.height - window.innerHeight * 0.6;
      var p = Math.min(1, Math.max(0, -r.top / (total > 0 ? total : 1)));
      bar.style.transform = "scaleX(" + p + ")";
    };
    window.addEventListener("scroll", tick, { passive: true }); tick();
  }
  var tocLinks = $$(".toc a");
  if (tocLinks.length && "IntersectionObserver" in window) {
    var map = {};
    tocLinks.forEach(function (a) { map[a.getAttribute("href").slice(1)] = a; });
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) { tocLinks.forEach(function (a) { a.classList.remove("is-on"); }); var a = map[en.target.id]; if (a) a.classList.add("is-on"); }
      });
    }, { rootMargin: "-90px 0px -70% 0px" });
    $$(".prose h2[id]").forEach(function (h) { io.observe(h); });
  }
  $$("[data-copy]").forEach(function (b) {
    b.addEventListener("click", function () {
      var done = function () { b.classList.add("is-copied"); b.setAttribute("aria-label", "Link copied"); setTimeout(function () { b.classList.remove("is-copied"); b.setAttribute("aria-label", "Copy link"); }, 1800); };
      if (navigator.clipboard) navigator.clipboard.writeText(b.getAttribute("data-copy")).then(done, done); else done();
    });
  });

  /* library filter */
  var libCards = $$("#lib-cards .card"), libQ = $("#lib-q"), libEmpty = $("#lib-empty"), libTopic = "all";
  function filterLib() {
    var q = libQ ? libQ.value.trim().toLowerCase() : "", shown = 0;
    libCards.forEach(function (c) {
      var ok = (libTopic === "all" || c.getAttribute("data-topic") === libTopic) && (!q || c.getAttribute("data-search").indexOf(q) > -1);
      c.hidden = !ok; if (ok) shown++;
    });
    if (libEmpty) libEmpty.hidden = shown > 0;
  }
  if (libCards.length) {
    $$("[data-filter]").forEach(function (b) {
      b.addEventListener("click", function () {
        $$("[data-filter]").forEach(function (x) { x.classList.toggle("is-on", x === b); x.setAttribute("aria-pressed", x === b ? "true" : "false"); });
        libTopic = b.getAttribute("data-filter"); filterLib();
      });
    });
    if (libQ) libQ.addEventListener("input", filterLib);
  }

  /* forms. GHL External Tracking listens for the native submit event (capture phase)
     and creates the contact. We only handle the on-page experience here. */
  var SUB_KEY = "eb_letter_name";
  function greet(form, name) { var s = $("[data-name]", form); if (s && name) s.textContent = ", " + name; }
  function finish(form, name) {
    form.classList.remove("is-busy"); form.classList.add("is-done");
    var d = $(".done", form); if (d) { d.hidden = false; }
    greet(form, name);
  }
  $$("form[data-eb-form]").forEach(function (form) {
    var kind = form.getAttribute("data-eb-form");
    if (kind === "letter") {
      try { var saved = localStorage.getItem(SUB_KEY); if (saved !== null) { form.classList.add("is-done"); $(".done", form).hidden = false; greet(form, saved); } } catch (e) {}
    }
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      if (form.classList.contains("is-busy") || form.classList.contains("is-done")) return;
      var nameField = form.querySelector("[name=first_name]");
      var name = nameField ? nameField.value.trim().split(" ")[0].slice(0, 30) : "";
      form.classList.add("is-busy");
      setTimeout(function () {
        finish(form, name);
        if (kind === "letter") {
          try { localStorage.setItem(SUB_KEY, name); } catch (err) {}
          $$('form[data-eb-form="letter"]').forEach(function (f) { if (f !== form) finish(f, name); });
        }
      }, 700);
    });
  });
  $$("[data-counter-for]").forEach(function (c) {
    var t = document.getElementById(c.getAttribute("data-counter-for"));
    var upd = function () { c.textContent = t.value.length + " / " + t.maxLength; };
    t.addEventListener("input", upd); upd();
  });

  /* care fixer */
  var fixer = $("[data-fixer]"), fixData = $("#fixer-data");
  if (fixer && fixData) {
    var data = JSON.parse(fixData.textContent), out = $(".fixer-out", fixer), tabs = $$("[data-fix]", fixer);
    var show = function (key, push) {
      var d = data[key]; if (!d) return;
      tabs.forEach(function (t) { t.setAttribute("aria-selected", t.getAttribute("data-fix") === key ? "true" : "false"); });
      out.innerHTML = "<h2>" + escHtml(d.title) + '</h2><div class="fix-meta"><span>Time: ' + escHtml(d.time) + "</span></div>" +
        '<p class="label">You will need</p><ul class="fix-need">' + d.need.map(function (n) { return "<li>" + escHtml(n) + "</li>"; }).join("") + "</ul>" +
        '<p class="label">Steps</p><ol class="steps">' + d.steps.map(function (s) { return "<li>" + escHtml(s) + "</li>"; }).join("") + "</ol>" +
        '<p class="fix-avoid"><strong>Avoid:</strong> ' + escHtml(d.avoid) + "</p>" +
        (d.guide ? '<a class="btn" href="' + ROOT + d.guide[0] + '">' + escHtml(d.guide[1]) + "</a>" : '<a class="btn btn-line" href="' + ROOT + 'ask.html">Still stuck? Ask us</a>');
      out.style.animation = "none"; void out.offsetWidth; out.style.animation = "";
      if (push) history.replaceState(null, "", "#" + key);
    };
    tabs.forEach(function (t) {
      t.addEventListener("click", function () { show(t.getAttribute("data-fix"), true); });
      t.addEventListener("keydown", function (e) {
        var i = tabs.indexOf(t);
        if (e.key === "ArrowDown" || e.key === "ArrowRight") { e.preventDefault(); tabs[(i + 1) % tabs.length].focus(); tabs[(i + 1) % tabs.length].click(); }
        if (e.key === "ArrowUp" || e.key === "ArrowLeft") { e.preventDefault(); tabs[(i - 1 + tabs.length) % tabs.length].focus(); tabs[(i - 1 + tabs.length) % tabs.length].click(); }
      });
    });
    show(data[location.hash.slice(1)] ? location.hash.slice(1) : "smell", false);
  }

  /* before you buy check */
  var quiz = $("[data-quiz]");
  if (quiz) {
    var qs = $$(".q", quiz), res = $(".quiz-result", quiz), prog = $(".quiz-progress span", quiz), ans = {};
    var RESULTS = {
      own: ["Use what you have.", "You already own something that does this job. The greenest and cheapest option is the one in your closet. If it needs a fix, our care fixer can help.", [["tools/care-fixer.html", "Open the care fixer"]]],
      week: ["Wait seven days.", "If you are not sure you will still want it next week, put it on a list and check back. Most urges to buy fade in a few days, and sales come back around.", [["guides/", "Read a guide while you wait"]]],
      uses: ["Skip it, or borrow it.", "If it will not get at least 30 uses, it is unlikely to be worth the money or the resources. Borrow, rent or swap for one-off needs.", [["guides/", "Browse the guides"]]],
      used: ["Buy it secondhand.", "You want it, you will use it, and a used one exists. Check the fabric before you pay and you will get years out of it.", [["guides/spot-quality-fabric.html", "How to spot quality fabric"], ["https://www.ebay.com/usr/eoth_sda", "Shop our closet"]]],
      care: ["Buy it, then learn its care.", "This one passes the check. Read the care label before it goes in the wash, because most clothes are ruined by heat, not wear.", [["tools/care-fixer.html", "Care fixer"]]],
      ok: ["Buy it well, and make it last.", "It passes every question. Choose the best quality you can afford, look after it, and it will earn its place.", [["guides/", "Care and quality guides"]]]
    };
    var step = function (n) {
      qs.forEach(function (q, i) { q.classList.toggle("is-on", i === n); });
      prog.style.width = (n / qs.length * 100) + "%";
    };
    var verdict = function () {
      if (ans.own === "yes") return "own";
      if (ans.week === "no") return "week";
      if (ans.uses === "no") return "uses";
      if (ans.used === "yes") return "used";
      if (ans.care === "no") return "care";
      return "ok";
    };
    quiz.addEventListener("change", function (e) {
      var q = e.target.closest(".q"); if (!q) return;
      ans[e.target.name] = e.target.value;
      var i = qs.indexOf(q);
      var early = (e.target.name === "own" && e.target.value === "yes") || (e.target.name === "week" && e.target.value === "no") || (e.target.name === "uses" && e.target.value === "no");
      setTimeout(function () {
        if (i < qs.length - 1 && !early) { step(i + 1); $("input", qs[i + 1]).focus({ preventScroll: true }); return; }
        var r = RESULTS[verdict()];
        qs.forEach(function (x) { x.classList.remove("is-on"); });
        prog.style.width = "100%";
        res.innerHTML = '<p class="label">Our take</p><h2>' + r[0] + "</h2><p>" + r[1] + "</p>" +
          r[2].map(function (l, j) { var ext = /^https?:/.test(l[0]); return '<a class="btn' + (j ? " btn-line" : "") + '" href="' + (ext ? l[0] : ROOT + l[0]) + '"' + (ext ? ' target="_blank" rel="noopener"' : "") + ">" + l[1] + "</a>"; }).join("") +
          '<br><button type="button" class="restart">Start over</button>';
        res.hidden = false;
        $(".restart", res).addEventListener("click", function () { ans = {}; quiz.reset(); res.hidden = true; step(0); });
      }, 220);
    });
    step(0);
  }

  /* gentle reveal on scroll */
  if ("IntersectionObserver" in window) {
    var targets = $$(".topic, .card, .tool-card, .closet-in > *, .section-head");
    targets.forEach(function (t) { t.classList.add("reveal"); });
    var rio = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add("is-in"); rio.unobserve(en.target); } });
    }, { rootMargin: "0px 0px -40px 0px" });
    targets.forEach(function (t) { rio.observe(t); });
  }
})();
