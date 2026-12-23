/* Contribution chooser (/contribute/). Radio groups pick a route; the result
 * panel names the destination list and links to the matching issue form.
 * ?role=<id> preselects an option (used by the People / Emerging / Labs
 * "Add yourself" buttons). Without JS the page shows the plain list below. */
(function () {
  'use strict';
  var form = document.getElementById('chooser');
  if (!form) return;
  var radios = Array.prototype.slice.call(form.querySelectorAll('input[name="contribute-choice"]'));
  var emptyEl = document.getElementById('chooser-empty');
  var filled = document.getElementById('chooser-filled');
  var dest = document.getElementById('chooser-dest');
  var why = document.getElementById('chooser-why');
  var tpl = document.getElementById('chooser-template');
  var go = document.getElementById('chooser-go');
  var view = document.getElementById('chooser-view');
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;

  function show(radio, moveFocus) {
    emptyEl.hidden = true;
    filled.hidden = false;
    dest.textContent = radio.getAttribute('data-dest');
    why.textContent = radio.getAttribute('data-why');
    tpl.textContent = radio.getAttribute('data-template');
    go.href = radio.getAttribute('data-url');
    go.setAttribute('aria-label', 'Open the ' + radio.getAttribute('data-dest') + ' form on GitHub (opens in a new tab)');
    view.href = radio.getAttribute('data-dest-url');
    view.hidden = radio.value === 'error';
    if (!reduce) { filled.classList.remove('step-in'); void filled.offsetWidth; filled.classList.add('step-in'); }
    var p = new URLSearchParams(location.search);
    p.set('role', radio.value);
    history.replaceState(null, '', location.pathname + '?' + p.toString());
    if (moveFocus) {
      dest.focus({ preventScroll: true });
      if (window.innerWidth < 960) dest.scrollIntoView({ block: 'start', behavior: reduce ? 'auto' : 'smooth' });
    }
  }

  radios.forEach(function (r) {
    // Arrow keys move between radios and fire "change"; only move focus to
    // the result on an explicit choice (click / Space / Enter), so keyboard
    // users can browse the options without being yanked away.
    r.addEventListener('change', function (e) { show(r, false); });
    r.addEventListener('click', function (e) { if (e.detail > 0) show(r, true); });
    r.addEventListener('keydown', function (e) {
      if (e.key === 'Enter') { e.preventDefault(); r.checked = true; show(r, true); }
    });
  });

  var pre = new URLSearchParams(location.search).get('role');
  if (pre) {
    var match = radios.filter(function (r) { return r.value === pre; })[0];
    if (match) { match.checked = true; show(match, false); }
  }
})();
