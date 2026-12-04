/* In-site PDF viewer for /papers/<id>/ pages.
 *
 * Nothing heavy loads until the reader asks for it: PDF.js (pinned, with SRI)
 * and the PDF itself are fetched only when "View PDF here" is pressed, or when
 * the page is opened with #pdf. Pages render lazily as they scroll into view.
 * If PDF.js can't load, it falls back to the browser's native <object> viewer
 * with a plain link. */
(function () {
  'use strict';

  var btn = document.getElementById('pdf-open');
  var viewer = document.getElementById('pdf-viewer');
  var pagesEl = document.getElementById('pdf-pages');
  var statusEl = document.getElementById('pdf-status');
  if (!btn || !viewer || !pagesEl) return;

  var PDFJS = 'https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.min.js';
  var PDFJS_SRI = 'sha384-/1qUCSGwTur9vjf/z9lmu/eCUYbpOTgSjmpbMQZ1/CtX2v/WcAIKqRv+U1DUCG6e';
  var WORKER = 'https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.worker.min.js';

  var src = btn.getAttribute('data-pdf-src');
  var label = btn.querySelector('[data-pdf-open-label]');
  var loaded = false;
  var doc = null;
  var scale = 1;
  var observer = null;

  function setStatus(text) { if (statusEl) statusEl.textContent = text; }

  function loadScript(url, integrity) {
    return new Promise(function (resolve, reject) {
      if (window.pdfjsLib) return resolve();
      var s = document.createElement('script');
      s.src = url;
      if (integrity) { s.integrity = integrity; s.crossOrigin = 'anonymous'; }
      s.onload = resolve;
      s.onerror = reject;
      document.head.appendChild(s);
    });
  }

  function fallback() {
    pagesEl.innerHTML = '';
    var obj = document.createElement('object');
    obj.data = src;
    obj.type = 'application/pdf';
    obj.style.width = '100%';
    obj.style.height = '100%';
    obj.setAttribute('aria-label', 'PDF document');
    var a = document.createElement('a');
    a.href = src; a.target = '_blank'; a.rel = 'noopener';
    a.textContent = 'Your browser can’t show the PDF inline — open it in a new tab.';
    obj.appendChild(a);
    pagesEl.appendChild(obj);
    setStatus('Showing the browser’s PDF viewer');
  }

  function renderPage(slot) {
    if (slot.getAttribute('data-rendered') === String(scale)) return;
    var n = Number(slot.getAttribute('data-page'));
    doc.getPage(n).then(function (page) {
      var width = slot.clientWidth || 800;
      var base = page.getViewport({ scale: 1 });
      var ratio = window.devicePixelRatio || 1;
      var vp = page.getViewport({ scale: (width / base.width) * ratio });
      var canvas = slot.querySelector('canvas') || document.createElement('canvas');
      canvas.width = vp.width;
      canvas.height = vp.height;
      canvas.setAttribute('aria-hidden', 'true');
      if (!canvas.parentNode) slot.appendChild(canvas);
      slot.style.aspectRatio = base.width + ' / ' + base.height;
      slot.setAttribute('data-rendered', String(scale));
      return page.render({ canvasContext: canvas.getContext('2d'), viewport: vp }).promise;
    }).catch(function () { /* one failed page shouldn't kill the rest */ });
  }

  function layout() {
    pagesEl.querySelectorAll('.viewer-page').forEach(function (slot) {
      slot.style.maxWidth = Math.round(900 * scale) + 'px';
      slot.removeAttribute('data-rendered');
      if (slot.getAttribute('data-visible') === '1') renderPage(slot);
    });
  }

  function build() {
    pagesEl.innerHTML = '';
    observer = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        e.target.setAttribute('data-visible', e.isIntersecting ? '1' : '0');
        if (e.isIntersecting) renderPage(e.target);
      });
    }, { root: pagesEl, rootMargin: '600px 0px' });

    for (var i = 1; i <= doc.numPages; i++) {
      var slot = document.createElement('div');
      slot.className = 'viewer-page';
      slot.setAttribute('data-page', i);
      slot.setAttribute('role', 'img');
      slot.setAttribute('aria-label', 'Page ' + i + ' of ' + doc.numPages);
      pagesEl.appendChild(slot);
      observer.observe(slot);
    }
    setStatus(doc.numPages + (doc.numPages === 1 ? ' page' : ' pages'));
  }

  function load() {
    loaded = true;
    setStatus('Loading PDF…');
    loadScript(PDFJS, PDFJS_SRI).then(function () {
      window.pdfjsLib.GlobalWorkerOptions.workerSrc = WORKER;
      return window.pdfjsLib.getDocument({ url: src, withCredentials: false }).promise;
    }).then(function (d) {
      doc = d;
      build();
    }).catch(fallback);
  }

  function toggle(open) {
    var willOpen = typeof open === 'boolean' ? open : viewer.hidden;
    viewer.hidden = !willOpen;
    btn.setAttribute('aria-expanded', String(willOpen));
    if (label) label.textContent = willOpen ? 'Hide PDF' : 'View PDF Here';
    if (willOpen) {
      if (!loaded) load();
      pagesEl.focus({ preventScroll: true });
      viewer.scrollIntoView({ block: 'start', behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
    }
  }

  btn.addEventListener('click', function () { toggle(); });

  viewer.querySelectorAll('[data-pdf-zoom]').forEach(function (z) {
    z.addEventListener('click', function () {
      var dir = Number(z.getAttribute('data-pdf-zoom'));
      scale = Math.min(2, Math.max(0.5, Math.round((scale + dir * 0.25) * 100) / 100));
      setStatus((doc ? doc.numPages + ' pages · ' : '') + Math.round(scale * 100) + '%');
      if (doc) layout();
    });
  });

  if (location.hash === '#pdf') toggle(true);
})();
