/* CRIYPT site behaviour. Plain ES5-compatible JS, no dependencies.
 * Every feature is progressive: without JS the pages show full, unfiltered
 * content and every control has a plain-link equivalent. */
(function () {
  'use strict';

  var root = document.documentElement;
  var reduceMotion = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var $ = function (sel, ctx) { return (ctx || document).querySelector(sel); };
  var $$ = function (sel, ctx) { return Array.prototype.slice.call((ctx || document).querySelectorAll(sel)); };

  /* ---------- Live announcements for screen readers ---------- */
  var live = document.getElementById('live-region');
  function announce(msg) {
    if (!live) return;
    live.textContent = '';
    setTimeout(function () { live.textContent = msg; }, 30);
  }

  /* ============================================================
     THEME (Dark / Light / Auto), persisted in localStorage
     ============================================================ */
  var THEME_KEY = 'criypt-theme';
  var themeBtn = document.getElementById('theme-toggle-btn');
  var themeMenu = document.getElementById('theme-menu');

  function applyTheme(theme) {
    if (['dark', 'light', 'auto'].indexOf(theme) === -1) theme = 'dark';
    root.setAttribute('data-theme', theme);
    try { localStorage.setItem(THEME_KEY, theme); } catch (e) { /* private mode */ }
    $$('[data-theme-btn]').forEach(function (b) {
      b.setAttribute('aria-pressed', String(b.getAttribute('data-theme-btn') === theme));
    });
    $$('[data-theme-icon]').forEach(function (i) { i.hidden = i.getAttribute('data-theme-icon') !== theme; });
    if (themeBtn) themeBtn.setAttribute('aria-label', 'Colour theme: ' + theme);
  }
  function closeThemeMenu(returnFocus) {
    if (!themeMenu || !themeMenu.classList.contains('open')) return;
    themeMenu.classList.remove('open');
    themeBtn.setAttribute('aria-expanded', 'false');
    if (returnFocus) themeBtn.focus();
  }
  applyTheme(root.getAttribute('data-theme'));
  if (themeBtn && themeMenu) {
    themeBtn.addEventListener('click', function (e) {
      e.stopPropagation();
      var open = themeMenu.classList.toggle('open');
      themeBtn.setAttribute('aria-expanded', String(open));
      if (open) { var cur = $('[aria-pressed="true"]', themeMenu) || $('button', themeMenu); cur.focus(); }
    });
    themeMenu.addEventListener('keydown', function (e) {
      var items = $$('button', themeMenu);
      var i = items.indexOf(document.activeElement);
      if (e.key === 'ArrowDown') { e.preventDefault(); items[(i + 1) % items.length].focus(); }
      if (e.key === 'ArrowUp') { e.preventDefault(); items[(i - 1 + items.length) % items.length].focus(); }
    });
    document.addEventListener('click', function (e) { if (!themeMenu.contains(e.target)) closeThemeMenu(false); });
  }
  $$('[data-theme-btn]').forEach(function (b) {
    b.addEventListener('click', function () {
      applyTheme(b.getAttribute('data-theme-btn'));
      if (themeMenu && themeMenu.contains(b)) closeThemeMenu(true);
      announce('Theme set to ' + b.textContent.trim());
    });
  });

  /* ============================================================
     MOBILE NAV
     ============================================================ */
  var navToggle = document.getElementById('nav-toggle');
  var navLinks = document.getElementById('nav-links');
  function setNav(open, focusToggle) {
    navLinks.classList.toggle('open', open);
    navToggle.setAttribute('aria-expanded', String(open));
    navToggle.setAttribute('aria-label', open ? 'Close menu' : 'Menu');
    if (open) { var first = $('a', navLinks); if (first) first.focus(); }
    else if (focusToggle) navToggle.focus();
  }
  if (navToggle && navLinks) {
    navToggle.addEventListener('click', function (e) { e.stopPropagation(); setNav(!navLinks.classList.contains('open')); });
    document.addEventListener('click', function (e) {
      if (navLinks.classList.contains('open') && !navLinks.contains(e.target)) setNav(false);
    });
  }

  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') {
      closeThemeMenu(true);
      if (navLinks && navLinks.classList.contains('open')) setNav(false, true);
    }
    // "/" jumps to search (unless typing in a field)
    if (e.key === '/' && !e.metaKey && !e.ctrlKey && !e.altKey) {
      var t = e.target;
      if (t && (t.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName))) return;
      var onPage = $('[data-filter-search]') || $('#site-search');
      e.preventDefault();
      if (onPage) { onPage.focus(); onPage.select && onPage.select(); }
      else { var s = document.getElementById('search-trigger'); if (s) location.href = s.href; }
    }
  });

  /* ============================================================
     COPY TO CLIPBOARD (emails, BibTeX, share links)
     [data-copy]="text" | [data-copy-enc]="base64" | [data-copy-target]="id"
     | .share-btn-copy[data-share-url]
     ============================================================ */
  function copyText(text) {
    if (navigator.clipboard && window.isSecureContext) return navigator.clipboard.writeText(text);
    return new Promise(function (resolve, reject) {
      var ta = document.createElement('textarea');
      ta.value = text; ta.setAttribute('readonly', ''); ta.style.position = 'fixed'; ta.style.opacity = '0';
      document.body.appendChild(ta); ta.select();
      var ok = false; try { ok = document.execCommand('copy'); } catch (e) { ok = false; }
      document.body.removeChild(ta);
      ok ? resolve() : reject();
    });
  }
  document.addEventListener('click', function (e) {
    var btn = e.target.closest('[data-copy], [data-copy-enc], [data-copy-target], .share-btn-copy');
    if (!btn) return;
    var text = btn.getAttribute('data-copy') || btn.getAttribute('data-share-url');
    var what = 'Text';
    if (btn.hasAttribute('data-copy-enc')) {
      try { text = atob(btn.getAttribute('data-copy-enc')); what = 'Email address'; } catch (err) { text = ''; }
    } else if (btn.hasAttribute('data-copy-target')) {
      var el = document.getElementById(btn.getAttribute('data-copy-target'));
      text = el ? el.textContent : ''; what = 'BibTeX';
    } else if (btn.hasAttribute('data-share-url')) { what = 'Link'; }
    else if (text && text.indexOf('@') > 0) { what = 'Email address'; }
    if (!text) return;
    copyText(text.trim()).then(function () {
      btn.classList.add('is-copied');
      announce(what + ' copied to clipboard');
      clearTimeout(btn._copyTimer);
      btn._copyTimer = setTimeout(function () { btn.classList.remove('is-copied'); }, 1800);
    }, function () { announce('Copy failed. Select the text and copy it manually.'); });
  });

  /* ============================================================
     DIRECTORY FILTERS (People, Emerging Researchers, Papers)
     Segmented groups:  [data-filter-group=name] > button[data-value]
                        -> exact match on item's data-<name>
     Selects:           [data-filter-select=name] -> token match on data-<name>
     Search:            [data-filter-search] -> every word in data-search
     State is mirrored to the query string (?sector=&loc=&topic=&stage=&q=).
     ============================================================ */
  var list = $('[data-filter-list]');
  var form = list ? $('form.filters') : null;
  if (list && form) {
    var items = $$(':scope > *', list);
    var total = items.length;
    var groups = $$('[data-filter-group]', form);
    var selects = $$('[data-filter-select]', form);
    var search = $('[data-filter-search]', form);
    var countEl = $('.count', form);
    var empty = list.parentNode.querySelector('.empty-results[id]');
    var resets = $$('[data-filter-reset]');
    var state = {};
    var countTimer;

    function readUrl() {
      var p = new URLSearchParams(location.search);
      groups.forEach(function (g) { state[g.getAttribute('data-filter-group')] = p.get(g.getAttribute('data-filter-group')) || ''; });
      selects.forEach(function (s) { state[s.getAttribute('data-filter-select')] = p.get(s.getAttribute('data-filter-select')) || ''; });
      state.q = p.get('q') || '';
    }
    function writeUrl() {
      var p = new URLSearchParams(location.search);
      Object.keys(state).forEach(function (k) { state[k] ? p.set(k, state[k]) : p.delete(k); });
      var qs = p.toString();
      history.replaceState(null, '', location.pathname + (qs ? '?' + qs : '') + location.hash);
    }
    function syncControls() {
      groups.forEach(function (g) {
        var name = g.getAttribute('data-filter-group');
        $$('button', g).forEach(function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-value') === state[name])); });
      });
      selects.forEach(function (s) { s.value = state[s.getAttribute('data-filter-select')]; });
      if (search) search.value = state.q;
    }
    function matches(item) {
      for (var i = 0; i < groups.length; i++) {
        var name = groups[i].getAttribute('data-filter-group');
        if (state[name] && item.getAttribute('data-' + name) !== state[name]) return false;
      }
      for (var j = 0; j < selects.length; j++) {
        var sname = selects[j].getAttribute('data-filter-select');
        if (state[sname] && (' ' + (item.getAttribute('data-' + sname) || '') + ' ').indexOf(' ' + state[sname] + ' ') === -1) return false;
      }
      if (state.q) {
        var hay = item.getAttribute('data-search') || '';
        var words = state.q.toLowerCase().split(/\s+/).filter(Boolean);
        for (var k = 0; k < words.length; k++) if (hay.indexOf(words[k]) === -1) return false;
      }
      return true;
    }
    function apply(fromUser) {
      var shown = 0;
      items.forEach(function (item) {
        var ok = matches(item);
        if (ok) {
          shown++;
          if (item.hidden && fromUser && !reduceMotion) {
            item.classList.remove('is-entering'); void item.offsetWidth; item.classList.add('is-entering');
          }
        }
        item.hidden = !ok;
      });
      var active = Object.keys(state).some(function (k) { return state[k]; });
      resets.forEach(function (r) { if (r.closest('form')) r.hidden = !active; });
      if (empty) empty.hidden = shown !== 0;
      if (countEl) {
        // Debounce the live-region text so screen readers aren't flooded while typing.
        clearTimeout(countTimer);
        countTimer = setTimeout(function () { countEl.textContent = shown + ' of ' + total; }, fromUser ? 250 : 0);
      }
      if (fromUser) writeUrl();
    }

    groups.forEach(function (g) {
      g.addEventListener('click', function (e) {
        var b = e.target.closest('button[data-value]'); if (!b) return;
        state[g.getAttribute('data-filter-group')] = b.getAttribute('data-value');
        syncControls(); apply(true);
      });
    });
    selects.forEach(function (s) {
      s.addEventListener('change', function () { state[s.getAttribute('data-filter-select')] = s.value; apply(true); });
    });
    if (search) search.addEventListener('input', function () { state.q = search.value.trim(); apply(true); });
    resets.forEach(function (r) {
      r.addEventListener('click', function () {
        Object.keys(state).forEach(function (k) { state[k] = ''; });
        syncControls(); apply(true);
        (search || $('button', form)).focus();
      });
    });

    readUrl(); syncControls(); apply(false);

    /* ----- Deep links: /people/#slug, /emerging-researchers/#slug ----- */
    function highlightHash() {
      if (!location.hash) return;
      var id = decodeURIComponent(location.hash.slice(1));
      var target = document.getElementById(id);
      if (!target || target.parentNode !== list) return;
      if (target.hidden) { Object.keys(state).forEach(function (k) { state[k] = ''; }); syncControls(); apply(true); }
      $$('.is-target', list).forEach(function (el) { el.classList.remove('is-target'); });
      // Rows use content-visibility:auto; an off-screen (skipped) row can't take
      // focus, so render this one before scrolling/focusing it.
      target.style.contentVisibility = 'visible';
      void target.offsetWidth;
      target.classList.add('is-target');
      target.scrollIntoView({ block: 'center', behavior: reduceMotion ? 'auto' : 'smooth' });
      var link = $('a', target);
      (link || target).focus({ preventScroll: true });
    }
    window.addEventListener('hashchange', highlightHash);
    // On first load the browser runs its own fragment scroll after our
    // deferred script, which drops focus back to <body>; highlight after it.
    if (document.readyState === 'complete') highlightHash();
    else window.addEventListener('load', function () { setTimeout(highlightHash, 0); });
  }

  /* ============================================================
     MOTION: reveal-on-scroll and stat counters.
     Skipped entirely under prefers-reduced-motion (final values are
     already in the HTML).
     ============================================================ */
  if (!reduceMotion && 'IntersectionObserver' in window) {
    var revealEls = $$('[data-reveal]');
    var vh = window.innerHeight;
    // Content already on screen at load is shown immediately (no animation),
    // so nothing above the fold waits on JS.
    revealEls.forEach(function (el) { if (el.getBoundingClientRect().top < vh) el.classList.add('is-in'); });
    root.classList.add('motion-ready');
    var ro = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add('is-in'); ro.unobserve(en.target); } });
    }, { rootMargin: '0px 0px -10% 0px' });
    revealEls.forEach(function (el) { if (!el.classList.contains('is-in')) ro.observe(el); });

    var counters = $$('[data-count]');
    var co = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        co.unobserve(en.target);
        var el = en.target, end = parseInt(el.getAttribute('data-count'), 10), start = null, dur = 900;
        if (!(end > 0)) return;
        // Reserve the final width so the count-up never shifts layout.
        el.style.minWidth = el.offsetWidth + 'px';
        if (getComputedStyle(el).display === 'inline') el.style.display = 'inline-block';
        function step(ts) {
          if (start === null) start = ts;
          var t = Math.min(1, (ts - start) / dur);
          var eased = t === 1 ? 1 : 1 - Math.pow(2, -10 * t);
          el.textContent = String(Math.round(end * eased));
          if (t < 1) requestAnimationFrame(step); else el.textContent = String(end);
        }
        requestAnimationFrame(step);
      });
    }, { threshold: 0.4 });
    counters.forEach(function (c) { co.observe(c); });
  }

  /* ============================================================
     RESOURCES: "Show all" dialog for long categories
     ============================================================ */
  var LIMIT = 5;
  var overlay = document.getElementById('resource-modal-overlay');
  var rCards = $$('.resource-card.capped');
  if (overlay && rCards.length) {
    var mIcon = document.getElementById('resource-modal-icon');
    var mTitle = document.getElementById('resource-modal-title');
    var mDesc = document.getElementById('resource-modal-desc');
    var mList = document.getElementById('resource-modal-list');
    var mClose = document.getElementById('resource-modal-close');
    var lastFocus = null;

    function openModal(card) {
      var icon = $('.resource-card-icon', card), title = $('h3', card), desc = $('p', card), ul = $('.resource-list', card);
      mIcon.innerHTML = icon ? icon.innerHTML : '';
      mTitle.textContent = title ? title.textContent : '';
      mDesc.textContent = desc ? desc.textContent : '';
      mList.innerHTML = ul ? ul.innerHTML : '';
      lastFocus = document.activeElement;
      overlay.classList.add('open');
      overlay.removeAttribute('aria-hidden');
      mClose.focus();
    }
    function closeModal() {
      overlay.classList.remove('open');
      overlay.setAttribute('aria-hidden', 'true');
      if (lastFocus) lastFocus.focus();
    }
    overlay.setAttribute('aria-hidden', 'true');
    rCards.forEach(function (card) {
      var n = $$('.resource-list li', card).length;
      if (n <= LIMIT) return;
      var b = document.createElement('button');
      b.type = 'button';
      b.className = 'btn btn-sm resource-more';
      b.textContent = 'Show all ' + n;
      b.setAttribute('aria-haspopup', 'dialog');
      b.addEventListener('click', function () { openModal(card); });
      card.appendChild(b);
    });
    mClose.addEventListener('click', closeModal);
    overlay.addEventListener('click', function (e) { if (e.target === overlay) closeModal(); });
    overlay.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') closeModal();
      if (e.key === 'Tab') { // keep focus inside the dialog
        var f = $$('a, button', overlay), first = f[0], last = f[f.length - 1];
        if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
        else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
      }
    });
  }
})();
