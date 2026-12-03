---
layout: default
title: Contribute
permalink: /contribute/
description: Add yourself to CRIYPT or contribute a position, lab, collaboration, post or resource. A short guide sends you to the right form.
scripts: [/assets/js/contribute.js]
---
{%- assign issue_base = "https://github.com/" | append: site.github_username | append: "/cryptography-research-india.github.io/issues/new?template=" -%}

<header class="page-head">
  <div class="container">
    <p class="eyebrow">Contribute</p>
    <h1>Add Yourself or Contribute</h1>
    <p class="lede">Answer one question and we'll send you to the right GitHub form. Each submission becomes a pull request that a maintainer reviews. You'll need a free GitHub account, or you can <a href="mailto:{{ site.author.email }}">email us</a> instead.</p>
  </div>
</header>

<section class="page-content-section">
  <div class="container">
    <form class="chooser js-only" id="chooser" aria-label="Contribution guide" onsubmit="return false">
      <div>
        <p class="chooser-step" id="step-1-label">Step 1 of 2</p>
        {%- for group in site.data.contribute.groups %}
        <fieldset>
          <legend>{{ group.legend }}</legend>
          <div class="choice-list">
            {%- for opt in group.options %}
            {%- capture url -%}{{ issue_base }}{{ opt.template }}&title={{ opt.title | url_encode }}{% for kv in opt.prefill %}&{{ kv[0] }}={{ kv[1] | url_encode }}{% endfor %}{%- endcapture %}
            <label class="choice">
              <input type="radio" name="contribute-choice" value="{{ opt.id }}"
                     data-dest="{{ opt.dest | escape }}" data-dest-url="{{ opt.dest_url | relative_url }}"
                     data-why="{{ opt.why | escape }}" data-url="{{ url | escape }}" data-template="{{ opt.template }}">
              <span class="choice-label">{{ opt.label }}</span>
              <span class="choice-hint">{{ opt.hint }}</span>
            </label>
            {%- endfor %}
          </div>
        </fieldset>
        {%- endfor %}
      </div>

      <div class="chooser-result">
        <div class="panel" id="chooser-result" aria-live="polite">
          <p class="chooser-step">Step 2 of 2</p>
          <div id="chooser-empty">
            <p class="chooser-dest" style="font-size:1.125rem">Choose an option to see where you belong.</p>
            <p class="muted">We'll tell you which list you belong on and open the right form with what we can pre-filled.</p>
          </div>
          <div id="chooser-filled" hidden>
            <p class="muted" style="margin:0">You belong on</p>
            <h2 class="chooser-dest" id="chooser-dest" tabindex="-1"></h2>
            <p id="chooser-why"></p>
            <p class="mono muted" style="font-size:0.8125rem">Form: <span id="chooser-template"></span></p>
            <div class="btn-row">
              <a class="btn btn-primary btn-arrow" id="chooser-go" href="#" target="_blank" rel="noopener">Open the Form on GitHub {% include icons.html name="arrow" %}</a>
              <a class="btn btn-sm" id="chooser-view" href="#">See That Page</a>
            </div>
            <p class="muted" style="font-size:0.875rem;margin:1rem 0 0">No GitHub account? Email <a href="mailto:{{ site.author.email }}">{{ site.author.email }}</a> with the same details.</p>
          </div>
        </div>
      </div>
    </form>

    <section aria-labelledby="all-forms" style="margin-top:3rem">
      <h2 id="all-forms">All Contribution Forms</h2>
      <p class="muted">Prefer to pick directly? Every route above, as a plain list.</p>
      <div class="fallback-list">
        {%- for group in site.data.contribute.groups %}
        <section>
          <h3>{{ group.legend }}</h3>
          <ul>
            {%- for opt in group.options %}
            {%- capture url -%}{{ issue_base }}{{ opt.template }}&title={{ opt.title | url_encode }}{% for kv in opt.prefill %}&{{ kv[0] }}={{ kv[1] | url_encode }}{% endfor %}{%- endcapture %}
            <li><strong>{{ opt.label }}</strong> → <a href="{{ url | escape }}" target="_blank" rel="noopener">{{ opt.dest }} form</a></li>
            {%- endfor %}
          </ul>
        </section>
        {%- endfor %}
      </div>
    </section>

    <section class="prose" style="margin-top:3rem" aria-labelledby="which-list">
      <h2 id="which-list">People or Emerging Researchers?</h2>
      <ul>
        <li><strong><a href="{{ '/people/' | relative_url }}">People</a></strong> lists faculty, permanent research staff and industry researchers.</li>
        <li><strong><a href="{{ '/emerging-researchers/' | relative_url }}">Emerging Researchers</a></strong> lists PhD students, pre-docs and postdocs.</li>
        <li>Each person appears on exactly one list. A CI check rejects pull requests that would list someone on both.</li>
        <li><strong>Moving on:</strong> when a student or postdoc takes a faculty, permanent or industry role, they choose “I've moved on from Emerging Researchers”. The People form has a box that removes the Emerging Researchers entry in the same pull request.</li>
      </ul>
      <h2>Other Ways to Contribute</h2>
      <p>You can also edit the data files directly and open a <a href="https://github.com/{{ site.github_username }}/cryptography-research-india.github.io/pulls" target="_blank" rel="noopener">pull request</a> (<code>_data/names-people.yml</code> for People, <code>_data/grad-postdocs.yml</code> for Emerging Researchers), or email <a href="mailto:{{ site.author.email }}">{{ site.author.email }}</a>.</p>
    </section>
  </div>
</section>
