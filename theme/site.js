/* CS61C 中文精读 — 交互 */
(function () {
  "use strict";

  var ROOT = window.__ROOT__ || "";
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  /* ---------------- theme ---------------- */
  var THEME_KEY = "cs61c-theme";
  function setTheme(mode) {
    var resolved = mode === "auto"
      ? (window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light")
      : mode;
    document.documentElement.dataset.theme = resolved;
    try { localStorage.setItem(THEME_KEY, mode); } catch (e) {}
    var meta = $('meta[name="theme-color"]');
    if (!meta) {
      meta = document.createElement("meta");
      meta.name = "theme-color";
      document.head.appendChild(meta);
    }
    meta.content = resolved === "dark" ? "#0c1016" : "#f5f7f9";
  }
  var themeBtn = $("#themeBtn");
  if (themeBtn) {
    themeBtn.addEventListener("click", function () {
      var cur = document.documentElement.dataset.theme === "dark" ? "dark" : "light";
      setTheme(cur === "dark" ? "light" : "dark");
    });
  }
  window.matchMedia("(prefers-color-scheme: dark)").addEventListener("change", function () {
    var stored = null;
    try { stored = localStorage.getItem(THEME_KEY); } catch (e) {}
    if (!stored || stored === "auto") setTheme("auto");
  });

  /* ---------------- drawer ---------------- */
  var menuBtn = $("#menuBtn"), scrim = $("#scrim");
  function closeDrawer() { document.body.classList.remove("drawer-open"); }
  if (menuBtn) {
    menuBtn.addEventListener("click", function (e) {
      e.stopPropagation();
      document.body.classList.toggle("drawer-open");
    });
  }
  if (scrim) scrim.addEventListener("click", closeDrawer);
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape") closeDrawer();
  });
  var currentNav = $(".nav-link.is-current");
  if (currentNav && window.innerWidth > 860) {
    var sb = $("#sidebar");
    var top = currentNav.offsetTop - sb.clientHeight / 2;
    if (top > 0) sb.scrollTop = top;
  }

  /* ---------------- reading progress ---------------- */
  var prog = $("#readProgress");
  if (prog) {
    var onScroll = function () {
      var h = document.documentElement;
      var max = h.scrollHeight - h.clientHeight;
      var pct = max > 0 ? (h.scrollTop || document.body.scrollTop) / max : 0;
      prog.style.width = (pct * 100).toFixed(2) + "%";
    };
    document.addEventListener("scroll", onScroll, { passive: true });
    onScroll();
  }

  /* ---------------- toc scrollspy ---------------- */
  var tocLinks = $$(".toc-list a");
  if (tocLinks.length) {
    var map = {};
    tocLinks.forEach(function (a) { map[a.getAttribute("href").slice(1)] = a; });
    var active = null;
    var spy = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) {
          var link = map[en.target.id];
          if (link && link !== active) {
            if (active) active.classList.remove("is-active");
            link.classList.add("is-active");
            active = link;
          }
        }
      });
    }, { rootMargin: "-72px 0px -68% 0px", threshold: 0 });
    $$(".content h2[id], .content h3[id]").forEach(function (h) { spy.observe(h); });
  }

  /* ---------------- code copy ---------------- */
  $$(".code-copy").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var block = btn.closest(".code-block");
      var codeEl = block ? block.querySelector("pre code") : null;
      if (!codeEl) return;
      var text = codeEl.innerText.replace(/\n$/, "");
      var done = function () {
        btn.textContent = "已复制";
        btn.classList.add("is-done");
        setTimeout(function () { btn.textContent = "复制"; btn.classList.remove("is-done"); }, 1600);
      };
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(done, function () {});
      } else {
        var ta = document.createElement("textarea");
        ta.value = text;
        document.body.appendChild(ta);
        ta.select();
        try { document.execCommand("copy"); done(); } catch (e) {}
        document.body.removeChild(ta);
      }
    });
  });

  /* ---------------- tabs ---------------- */
  $$("[data-tabs]").forEach(function (tabs) {
    var btns = $$(".tab-btn", tabs);
    var panels = $$(".tab-panel", tabs);
    btns.forEach(function (btn, i) {
      btn.addEventListener("click", function () {
        btns.forEach(function (b) { b.classList.remove("active"); b.setAttribute("aria-selected", "false"); });
        panels.forEach(function (p) { p.classList.remove("active"); });
        btn.classList.add("active");
        btn.setAttribute("aria-selected", "true");
        if (panels[i]) panels[i].classList.add("active");
      });
    });
  });

  /* ---------------- focus mode ---------------- */
  var focusBtn = $("#focusBtn");
  function setFocus(on) {
    document.body.classList.toggle("focus-mode", on);
    try { localStorage.setItem("cs61c-focus", on ? "1" : "0"); } catch (e) {}
    if (focusBtn) focusBtn.setAttribute("aria-pressed", on ? "true" : "false");
  }
  if (focusBtn) {
    var saved = "0";
    try { saved = localStorage.getItem("cs61c-focus") || "0"; } catch (e) {}
    setFocus(saved === "1");
    focusBtn.addEventListener("click", function () {
      setFocus(!document.body.classList.contains("focus-mode"));
    });
    document.addEventListener("keydown", function (e) {
      var tag = (document.activeElement || {}).tagName;
      if (tag === "INPUT" || tag === "TEXTAREA") return;
      if ((e.key === "f" || e.key === "F") && !e.metaKey && !e.ctrlKey) {
        setFocus(!document.body.classList.contains("focus-mode"));
      }
    });
  }

  /* ---------------- katex ---------------- */
  function renderMath() {
    if (typeof renderMathInElement !== "function") return;
    var content = $("#content") || $(".glossary-page");
    if (!content) return;
    renderMathInElement(content, {
      delimiters: [
        { left: "$$", right: "$$", display: true },
        { left: "\\[", right: "\\]", display: true },
        { left: "\\(", right: "\\)", display: false }
      ],
      throwOnError: false,
      strict: false,
      trust: true
    });
  }
  if (document.readyState === "complete") renderMath();
  else window.addEventListener("load", renderMath);

  /* ---------------- glossary filter ---------------- */
  var gFilter = $("#gFilter");
  if (gFilter) {
    var rows = $$(".g-table tr");
    gFilter.addEventListener("input", function () {
      var q = gFilter.value.trim().toLowerCase();
      rows.forEach(function (r) {
        r.classList.toggle("is-hidden", q && r.textContent.toLowerCase().indexOf(q) === -1);
      });
      $$(".g-cat").forEach(function (cat) {
        var visible = $$(".g-table tr:not(.is-hidden)", cat).length;
        cat.style.display = visible ? "" : "none";
      });
    });
  }

  /* ---------------- search ---------------- */
  var modal = $("#searchModal");
  if (modal) {
    var input = $("#searchInput");
    var results = $("#searchResults");
    var countEl = $("#searchCount");
    var data = null;
    var loading = false;
    var items = [];
    var activeIdx = 0;

    function esc(s) {
      return s.replace(/[&<>"]/g, function (c) {
        return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c];
      });
    }
    function hl(text, q) {
      if (!q) return esc(text);
      var idx = text.toLowerCase().indexOf(q.toLowerCase());
      if (idx < 0) return esc(text);
      return esc(text.slice(0, idx)) + "<mark>" + esc(text.slice(idx, idx + q.length)) + "</mark>" + esc(text.slice(idx + q.length));
    }

    function load() {
      if (data || loading) return;
      if (window.SEARCH_DATA) { data = window.SEARCH_DATA; run(input.value); return; }
      loading = true;
      var sc = document.createElement("script");
      sc.src = ROOT + "assets/search.js";
      sc.onload = function () { loading = false; data = window.SEARCH_DATA || []; run(input.value); };
      sc.onerror = function () { loading = false; };
      document.head.appendChild(sc);
    }

    function score(item, q) {
      var s = 0;
      var t = item.t.toLowerCase();
      if (t.indexOf(q) === 0) s += 100;
      else if (t.indexOf(q) > -1) s += 60;
      if (item.c.toLowerCase().indexOf(q) > -1) s += 20;
      var heads = (item.h || []).map(function (h) { return h.t.toLowerCase(); }).join(" ");
      if (heads.indexOf(q) > -1) s += 30;
      var body = (item.x || "").toLowerCase();
      var bi = body.indexOf(q);
      if (bi > -1) s += 10;
      return s;
    }

    function run(q) {
      q = (q || "").trim();
      if (!data) { load(); return; }
      if (!q) {
        results.innerHTML = '<p class="search-hint">看点什么？可以搜「缓存」「流水线」「beq」「cache miss」…</p>';
        countEl.textContent = "";
        items = [];
        return;
      }
      var ql = q.toLowerCase();
      var hits = [];
      data.forEach(function (item) {
        var sc = score(item, ql);
        if (sc > 0) hits.push({ item: item, sc: sc });
      });
      hits.sort(function (a, b) { return b.sc - a.sc; });
      hits = hits.slice(0, 12);
      items = hits;
      activeIdx = 0;
      if (!hits.length) {
        results.innerHTML = '<p class="search-hint">没有找到「' + esc(q) + '」。试试更短的关键词。</p>';
        countEl.textContent = "0 条结果";
        return;
      }
      results.innerHTML = hits.map(function (h, i) {
        var it = h.item;
        var body = it.x || "";
        var idx = body.toLowerCase().indexOf(ql);
        var snip = idx > -1
          ? (idx > 34 ? "…" : "") + body.slice(Math.max(0, idx - 34), idx + 86) + "…"
          : body.slice(0, 100) + "…";
        return '<a class="sr-item' + (i === 0 ? " is-active" : "") + '" href="' + ROOT + it.u + '" data-i="' + i + '">' +
          '<div class="sr-top"><span class="sr-num">' + esc(it.n) + '</span>' +
          '<span class="sr-t">' + hl(it.t, q) + '</span>' +
          '<span class="sr-c">' + esc(it.c) + '</span></div>' +
          '<div class="sr-x">' + hl(snip, q) + '</div></a>';
      }).join("");
      countEl.textContent = hits.length + " 条结果";
      bindItems();
    }

    function bindItems() {
      $$(".sr-item", results).forEach(function (el) {
        el.addEventListener("mouseenter", function () {
          activeIdx = +el.dataset.i;
          paint();
        });
      });
    }

    function paint() {
      $$(".sr-item", results).forEach(function (el, i) {
        el.classList.toggle("is-active", i === activeIdx);
      });
      var cur = $$(".sr-item", results)[activeIdx];
      if (cur && cur.scrollIntoView) cur.scrollIntoView({ block: "nearest" });
    }

    function open() {
      modal.hidden = false;
      input.value = "";
      run("");
      setTimeout(function () { input.focus(); }, 20);
      load();
    }
    function close() { modal.hidden = true; }

    if (location.hash === "#search") { modal.hidden = false; setTimeout(open, 60); }
    var btn = $("#searchBtn");
    if (btn) btn.addEventListener("click", function (e) { e.preventDefault(); open(); });

    input.addEventListener("input", function () { run(input.value); });
    modal.addEventListener("click", function (e) { if (e.target === modal) close(); });
    document.addEventListener("keydown", function (e) {
      var meta = e.metaKey || e.ctrlKey;
      if (meta && e.key.toLowerCase() === "k") { e.preventDefault(); modal.hidden ? open() : close(); return; }
      if (e.key === "/" && modal.hidden) {
        var tag = (document.activeElement || {}).tagName;
        if (tag === "INPUT" || tag === "TEXTAREA") return;
        e.preventDefault(); open(); return;
      }
      if (modal.hidden) return;
      if (e.key === "Escape") { close(); return; }
      if (e.key === "ArrowDown") {
        e.preventDefault(); activeIdx = Math.min(activeIdx + 1, items.length - 1); paint();
      } else if (e.key === "ArrowUp") {
        e.preventDefault(); activeIdx = Math.max(activeIdx - 1, 0); paint();
      } else if (e.key === "Enter") {
        var cur = items[activeIdx];
        if (cur) { e.preventDefault(); window.location.href = ROOT + cur.item.u; }
      }
    });

    results.addEventListener("click", function (e) {
      var a = e.target.closest(".sr-item");
      if (a) e.preventDefault(), window.location.href = a.getAttribute("href");
    });
  }
})();
