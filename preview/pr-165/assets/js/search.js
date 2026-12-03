/* Client-side site search over /search.json (built with the site). */
(function () {
  'use strict';
  var input = document.getElementById('site-search');
  var out = document.getElementById('search-results');
  var status = document.getElementById('search-status');
  if (!input || !out) return;
  var index = null, timer;
  var src = (document.querySelector('form[role="search"]').getAttribute('action') || '/search/').replace(/search\/$/, 'search.json');

  function esc(s) { return String(s || '').replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function mark(text, words) {
    var html = esc(text);
    words.forEach(function (w) {
      if (w.length < 2) return;
      var re = new RegExp('(' + w.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + ')', 'ig');
      html = html.replace(re, '<mark>$1</mark>');
    });
    return html;
  }
  function score(item, words) {
    var t = item.t.toLowerCase(), s = 0;
    for (var i = 0; i < words.length; i++) {
      var w = words[i];
      if (item.x.indexOf(w) === -1 && t.indexOf(w) === -1) return 0;
      s += t.indexOf(w) === 0 ? 6 : (t.indexOf(w) > -1 ? 3 : 1);
    }
    return s;
  }
  function run() {
    var q = input.value.trim().toLowerCase();
    var p = new URLSearchParams(location.search);
    q ? p.set('q', input.value.trim()) : p.delete('q');
    history.replaceState(null, '', location.pathname + (p.toString() ? '?' + p : ''));
    if (!q) { out.innerHTML = ''; status.textContent = 'Type to search people, emerging researchers, labs, papers, posts, positions and collaborations.'; return; }
    if (!index) { status.textContent = 'Loading…'; return; }
    var words = q.split(/\s+/).filter(Boolean);
    var hits = index.map(function (it) { return { it: it, s: score(it, words) }; })
      .filter(function (h) { return h.s > 0; })
      .sort(function (a, b) { return b.s - a.s; }).slice(0, 40);
    out.innerHTML = hits.map(function (h) {
      return '<li><span class="search-kind">' + esc(h.it.k) + '</span><a href="' + esc(h.it.u) + '">' + mark(h.it.t, words) + '</a><span class="search-snippet">' + mark(h.it.s, words) + '</span></li>';
    }).join('');
    status.textContent = hits.length ? hits.length + (hits.length === 1 ? ' result' : ' results') + ' for “' + input.value.trim() + '”' : 'No results for “' + input.value.trim() + '”.';
  }
  fetch(src).then(function (r) { return r.json(); }).then(function (d) {
    index = d.map(function (it) { it.x = (it.x || '') + ' ' + String(it.t).toLowerCase(); return it; });
    run();
  }).catch(function () { status.textContent = 'Search index failed to load. Try refreshing the page.'; });
  input.value = new URLSearchParams(location.search).get('q') || '';
  // Focus the field on desktop only (avoids popping the keyboard on phones).
  if (window.matchMedia && matchMedia('(pointer: fine)').matches) input.focus();
  input.addEventListener('input', function () { clearTimeout(timer); timer = setTimeout(run, 120); });
})();
