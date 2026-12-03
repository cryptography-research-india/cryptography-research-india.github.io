---
layout: default
title: Papers
permalink: /papers/
description: Recent ePrint papers by researchers listed on CRIYPT, with abstracts, BibTeX and an in-site PDF viewer.
---
{%- assign papers = site.data.papers -%}
{%- assign total = papers | size -%}

<header class="page-head">
  <div class="container">
    <p class="eyebrow">Research</p>
    <h1>Papers</h1>
    <p class="lede">Papers on the <a href="https://eprint.iacr.org/" target="_blank" rel="noopener" class="ext">IACR ePrint Archive</a> by researchers listed on CRIYPT. Each one has its own page with the abstract, BibTeX and a PDF you can read here.</p>
  </div>
</header>

<section class="page-content-section">
  <div class="container">
    {%- if total > 0 %}
    <form class="filters js-only" role="search" aria-label="Filter papers" onsubmit="return false">
      <div class="filters-row">
        <label class="visually-hidden" for="papers-q">Search titles, authors and abstracts</label>
        <input type="search" class="input search-input" id="papers-q" name="q" data-filter-search placeholder="Title, author, ePrint ID…" autocomplete="off" spellcheck="false">
      </div>
      <div class="filters-status">
        <span><span class="count" aria-live="polite" id="papers-count">{{ total }} of {{ total }}</span> papers</span>
        <button type="button" class="linkish" data-filter-reset hidden>Clear search</button>
      </div>
    </form>
    <ol class="ledger" data-filter-list data-total="{{ total }}">
      {%- for paper in papers %}
      {%- capture names %}{% for a in paper.authors %}{{ a.name }} {% endfor %}{% endcapture %}
      <li class="ledger-row" data-search="{{ paper.id | append: ' ' | append: paper.title | append: ' ' | append: names | append: ' ' | append: paper.category | downcase | escape }}">
        <span class="ledger-id" translate="no">ePrint {{ paper.id }}</span>
        <div>
          <h2 class="ledger-title"><a href="{{ '/papers/' | append: paper.slug | append: '/' | relative_url }}">{{ paper.title | tex_plain | escape }}</a></h2>
          <p class="ledger-authors">{% include author-list.html authors=paper.authors %}</p>
        </div>
        <span class="ledger-meta">
          {%- if paper.pdf_url %}<span class="pdf-flag" title="PDF viewable on this site">PDF</span>{% endif -%}
          <time datetime="{{ paper.date }}">{{ paper.date | date: "%b %d, %Y" }}</time>
        </span>
      </li>
      {%- endfor %}
    </ol>
    <p class="empty-results" id="papers-empty" hidden>No papers match. <button type="button" class="linkish" data-filter-reset>Clear search</button></p>
    {%- else %}
    <p class="empty-results">No papers yet — the weekly ePrint sync will add them here.</p>
    {%- endif %}

    <p class="muted" style="margin-top:2rem;font-size:0.9375rem">This list is updated weekly from the ePrint feed and only grows. Authors are matched by their exact name on <a href="{{ '/people/' | relative_url }}">People</a> or <a href="{{ '/emerging-researchers/' | relative_url }}">Emerging Researchers</a>. Missing one of yours? Make sure your listed name matches the name on ePrint.</p>
  </div>
</section>
