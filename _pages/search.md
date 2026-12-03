---
layout: default
title: Search
permalink: /search/
description: Search CRIYPT's researchers, emerging researchers, labs, papers, posts, positions and collaborations.
scripts: [/assets/js/search.js]
---

<header class="page-head">
  <div class="container container-narrow" style="margin-left:auto;margin-right:auto">
    <p class="eyebrow">Search</p>
    <h1>Search CRIYPT</h1>
    <form role="search" action="{{ '/search/' | relative_url }}" method="get" onsubmit="return false" style="margin-top:1.25rem">
      <label class="visually-hidden" for="site-search">Search researchers, labs, papers and posts</label>
      <input type="search" class="input search-input" id="site-search" name="q" placeholder="Name, institution, topic, paper title, ePrint ID…" autocomplete="off" spellcheck="false" style="width:100%;font-size:1.0625rem;min-height:48px">
    </form>
  </div>
</header>

<div class="search-page">
<section class="page-content-section">
  <div class="container container-narrow" style="margin-left:auto;margin-right:auto">
    <p class="muted" id="search-status" aria-live="polite">Type to search people, emerging researchers, labs, papers, posts, positions and collaborations.</p>
    <ol class="search-results" id="search-results"></ol>
    <noscript>
      <p>Search needs JavaScript. Browse instead:
        <a href="{{ '/people/' | relative_url }}">People</a> ·
        <a href="{{ '/emerging-researchers/' | relative_url }}">Emerging Researchers</a> ·
        <a href="{{ '/labs/' | relative_url }}">Labs</a> ·
        <a href="{{ '/papers/' | relative_url }}">Papers</a> ·
        <a href="{{ '/posts/' | relative_url }}">Posts</a></p>
    </noscript>
  </div>
</section>
</div>
