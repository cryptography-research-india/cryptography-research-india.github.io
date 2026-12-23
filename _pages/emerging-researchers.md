---
layout: default
title: Emerging Researchers
permalink: /emerging-researchers/
description: PhD students, pre-docs and postdocs working in cryptography across India and abroad.
---
{%- assign entries = site.data.grad-postdocs | sort: "name" -%}
{%- assign total = entries | size -%}

<header class="page-head">
  <div class="container">
    <p class="eyebrow">Directory</p>
    <h1>Emerging Researchers</h1>
    <p class="lede">PhD students, pre-docs and postdocs working in cryptography — kept compact so the list stays easy to scan as it grows.</p>

    <div class="eligibility" role="note" aria-label="Who this page is for">
      <div>
        <p><strong>This page is for PhD students, pre-docs and postdocs.</strong></p>
        <p>Faculty, permanent research staff or in industry? You belong on <a href="{{ '/people/' | relative_url }}">People</a>. Already listed here? <a href="{{ '/contribute/' | relative_url }}?role=edit-emerging">Update your entry</a>, or <a href="{{ '/contribute/' | relative_url }}?role=graduated">move it to People</a> if you've moved on.</p>
      </div>
      <div class="btn-row">
        <a href="{{ '/contribute/' | relative_url }}" class="btn btn-primary btn-sm">{% include icons.html name="plus" %} Add Yourself</a>
      </div>
    </div>
  </div>
</header>

<section class="page-content-section">
  <div class="container">
    {%- if total > 0 %}
    <form class="filters js-only" id="emerging-filters" role="search" aria-label="Filter emerging researchers" onsubmit="return false">
      <div class="filters-row">
        <div class="seg" role="group" aria-label="Career stage" data-filter-group="stage">
          <button type="button" data-value="" aria-pressed="true">All</button>
          <button type="button" data-value="PhD Student" aria-pressed="false">PhD Student</button>
          <button type="button" data-value="PreDoc" aria-pressed="false">PreDoc</button>
          <button type="button" data-value="Postdoc" aria-pressed="false">Postdoc</button>
        </div>
        <label class="visually-hidden" for="emerging-q">Search by name, institution, advisor or research area</label>
        <input type="search" class="input search-input" id="emerging-q" name="q" data-filter-search placeholder="Name, institution, advisor, area…" autocomplete="off" spellcheck="false">
      </div>
      <div class="filters-status">
        <span><span class="count" id="emerging-count" aria-live="polite">{{ total }} of {{ total }}</span> emerging researchers</span>
        <button type="button" class="linkish" data-filter-reset hidden>Clear filters</button>
      </div>
    </form>

    <table class="data-table">
      <caption class="visually-hidden">Emerging researchers</caption>
      <thead>
        <tr><th scope="col">Name</th><th scope="col">Institution</th><th scope="col">Stage</th><th scope="col">Advisor</th><th scope="col">Research area</th><th scope="col"><span class="visually-hidden">Link</span></th></tr>
      </thead>
      <tbody data-filter-list data-total="{{ total }}">
        {%- for entry in entries %}
        {%- assign eslug = entry.name | slugify %}
        <tr id="{{ eslug }}" data-stage="{{ entry.position | escape }}"
            data-search="{{ entry.name | append: ' ' | append: entry.institution | append: ' ' | append: entry.advisor | append: ' ' | append: entry.research | downcase | escape }}">
          <th scope="row">{{ entry.name | escape }}</th>
          <td data-label="Institution">{{ entry.institution | escape }}</td>
          <td><span class="badge badge-role">{{ entry.position | escape }}</span></td>
          <td data-label="Advisor">{{ entry.advisor | default: "—" | escape }}</td>
          <td data-label="Research">{{ entry.research | escape }}</td>
          <td class="cell-link">
            {%- if entry.link %}<a href="{{ entry.link | escape }}" target="_blank" rel="noopener" class="icon-btn" aria-label="Website of {{ entry.name | escape }} (opens in a new tab)">{% include icons.html name="external" %}</a>{% endif -%}
          </td>
        </tr>
        {%- endfor %}
      </tbody>
    </table>
    <p class="empty-results" id="emerging-empty" hidden>No one matches these filters. <button type="button" class="linkish" data-filter-reset>Clear filters</button></p>
    {%- else %}
    <div class="empty-results">
      <h2 style="font-size:1.15rem">No entries yet</h2>
      <p>Be the first to add yourself using the button above.</p>
    </div>
    {%- endif %}

    <div class="prose" style="margin-top:3rem" id="moving-on">
      <h2>Moving On From This List</h2>
      <p>When you start a faculty, permanent research or industry role, you move from this list to <a href="{{ '/people/' | relative_url }}">People</a>. Use the <a href="{{ '/contribute/' | relative_url }}?role=graduated">“I've moved on” option in the contribution guide</a>. It opens the People form; tick “Remove my Emerging Researchers entry” there, and the submission PR adds you to People and removes this entry in one go. A CI check rejects any change that lists the same person on both pages.</p>
    </div>
  </div>
</section>
