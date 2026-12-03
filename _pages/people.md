---
layout: default
title: People
permalink: /people/
description: A searchable directory of cryptography researchers of India — faculty, permanent researchers and industry researchers, in India and abroad.
---
{%- assign sorted_people = site.data.names-people | sort: "name" -%}
{%- assign total = sorted_people | size -%}

<header class="page-head">
  <div class="container">
    <p class="eyebrow">Directory</p>
    <h1>People</h1>
    <p class="lede">Faculty, permanent researchers and industry researchers working in cryptography — in India and across the world.</p>

    <div class="eligibility" role="note" aria-label="Who this page is for">
      <div>
        <p><strong>This page is for faculty, permanent research staff and industry researchers.</strong></p>
        <p>PhD student, pre-doc or postdoc? You belong on <a href="{{ '/emerging-researchers/' | relative_url }}">Emerging Researchers</a> instead. Not sure? The <a href="{{ '/contribute/' | relative_url }}">contribution guide</a> will route you.</p>
      </div>
      <div class="btn-row">
        <a href="{{ '/contribute/' | relative_url }}" class="btn btn-primary btn-sm">{% include icons.html name="plus" %} Add Yourself</a>
        <a href="{{ '/labs/' | relative_url }}" class="btn btn-sm">Browse by Lab</a>
      </div>
    </div>
  </div>
</header>

<section class="page-content-section">
  <div class="container">

    <form class="filters js-only" id="people-filters" role="search" aria-label="Filter researchers" onsubmit="return false">
      <div class="filters-row">
        <div class="seg" role="group" aria-label="Sector" data-filter-group="sector">
          <button type="button" data-value="" aria-pressed="true">All</button>
          <button type="button" data-value="ACADEMIA" aria-pressed="false">Academia</button>
          <button type="button" data-value="INDUSTRY" aria-pressed="false">Industry</button>
        </div>
        <div class="seg" role="group" aria-label="Location" data-filter-group="loc">
          <button type="button" data-value="" aria-pressed="true">Anywhere</button>
          <button type="button" data-value="WORKING_IN_INDIA" aria-pressed="false">In India</button>
          <button type="button" data-value="WORKING_ABROAD" aria-pressed="false">Abroad</button>
        </div>
        <label class="visually-hidden" for="filter-topic">Research topic</label>
        <select class="select" id="filter-topic" name="topic" data-filter-select="topic">
          <option value="">All topics</option>
          {%- for topic in site.data.topics %}
          <option value="{{ topic.code }}">{{ topic.label }}</option>
          {%- endfor %}
        </select>
        <label class="visually-hidden" for="filter-q">Search by name, institution, lab or research area</label>
        <input type="search" class="input search-input" id="filter-q" name="q" data-filter-search placeholder="Name, institution, lab, area…" autocomplete="off" spellcheck="false">
      </div>
      <div class="filters-status">
        <span><span class="count" id="people-count" aria-live="polite">{{ total }} of {{ total }}</span> researchers</span>
        <button type="button" class="linkish" data-filter-reset hidden>Clear Filters</button>
      </div>
    </form>

    <ul class="dir-list" id="people-list" data-filter-list data-total="{{ total }}">
      {%- for person in sorted_people %}
        {%- assign slug = person.name | slugify %}
        {%- assign sector = "" -%}{%- assign loc = "" -%}
        {%- if person.tags contains "ACADEMIA" %}{% assign sector = "ACADEMIA" %}{% elsif person.tags contains "INDUSTRY" %}{% assign sector = "INDUSTRY" %}{% endif -%}
        {%- if person.tags contains "WORKING_IN_INDIA" %}{% assign loc = "WORKING_IN_INDIA" %}{% elsif person.tags contains "WORKING_ABROAD" %}{% assign loc = "WORKING_ABROAD" %}{% endif %}
      <li class="person-row" id="{{ slug }}"
          data-sector="{{ sector }}" data-loc="{{ loc }}" data-topic="{{ person.topics | join: ' ' }}"
          data-search="{{ person.name | append: ' ' | append: person.designation | append: ' ' | append: person.affiliation | append: ' ' | append: person.research | append: ' ' | append: person.lab | downcase | escape }}">
        {% include avatar.html person=person %}
        <div>
          <a class="person-row-name" href="{{ '/people/' | append: slug | append: '/' | relative_url }}">{{ person.name | escape }}</a>
          <span class="person-row-role">{{ person.designation | escape }}</span>
          <span class="person-row-inst">{{ person.affiliation | escape }}</span>
        </div>
        {% include person-badges.html person=person %}
        {%- if person.topics %}
        <div class="person-row-topics" aria-label="Topics">
          {%- for code in person.topics %}<span class="tag tag-sm" title="{{ site.data.topics | where: 'code', code | map: 'label' | first }}">{{ code }}</span>{% endfor %}
        </div>
        {%- endif %}
      </li>
      {%- endfor %}
    </ul>
    <p class="empty-results" id="people-empty" hidden>No researchers match these filters. <button type="button" class="linkish" data-filter-reset>Clear filters</button></p>

    <p class="muted" style="margin-top:2rem;font-size:0.9375rem">
      Spotted an error on a profile? Use “Suggest an edit” on that person's page. Missing a colleague? Use the
      <a href="{{ '/contribute/' | relative_url }}">contribution guide</a>, open a
      <a href="https://github.com/cryptography-research-india/cryptography-research-india.github.io/pulls" target="_blank" rel="noopener">pull request</a>, or email
      <a href="mailto:{{ site.author.email }}">{{ site.author.email }}</a>.
    </p>
  </div>
</section>
