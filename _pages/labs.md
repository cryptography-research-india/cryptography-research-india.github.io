---
layout: default
title: Labs
permalink: /labs/
---

<header class="page-head">
  <div class="container">
    <p class="eyebrow">Directory</p>
    <h1>Labs</h1>
    <p class="lede">Research labs and groups that listed researchers belong to, grouped straight from their own profiles.</p>
  </div>
</header>

<section class="page-content-section">
  <div class="container">

    {% assign labbed_people = site.data.names-people | where_exp: "p", "p.lab" %}
    {% assign lab_groups = labbed_people | group_by: "lab" | sort: "name" %}

    {% if lab_groups.size > 0 %}
    <div class="labs-grid">
      {% for group in lab_groups %}
        {% assign members = group.items | sort: "name" %}
        {% assign first = members.first %}
        {% assign all_topics = "" | split: "," %}
        {% for m in members %}
          {% if m.topics %}{% assign all_topics = all_topics | concat: m.topics %}{% endif %}
        {% endfor %}
        {% assign unique_topics = all_topics | uniq %}

        <article class="lab-card panel" id="lab-{{ group.name | slugify }}">
          <div>
            <h2 class="lab-card-name">{% if first.webpagelab %}<a href="{{ first.webpagelab | escape }}" target="_blank" rel="noopener" class="ext">{{ group.name | escape }}</a>{% else %}{{ group.name | escape }}{% endif %}</h2>
            <p class="lab-card-inst">{{ first.affiliation | escape }}</p>
          </div>
          {% if unique_topics.size > 0 %}
          <ul class="tag-list" aria-label="Topics">
            {% for code in unique_topics %}<li><span class="tag tag-sm">{{ code }}</span></li>{% endfor %}
          </ul>
          {% endif %}
          <ul class="lab-members" aria-label="Members">
            {% for person in members %}
            {% assign pslug = person.name | slugify %}
            <li><a href="{{ '/people/' | append: pslug | append: '/' | relative_url }}">{% include avatar.html person=person size="sm" %}<span>{{ person.name | escape }}<small>{{ person.designation | escape }}</small></span></a></li>
            {% endfor %}
          </ul>
        </article>
      {% endfor %}
    </div>
    {% else %}
    <div class="empty-results">
      <h2 style="font-size:1.15rem;margin-bottom:0.5rem;">No labs listed yet</h2>
      <p style="font-size:0.9rem;max-width:420px;margin:0 auto;">
        Labs show up here automatically once a researcher's profile names one &mdash; add or edit yours from the
        <a href="{{ '/people/' | relative_url }}">People</a> page.
      </p>
    </div>
    {% endif %}

    <div class="prose" style="margin-top:3rem;" id="how-labs-work">
      <h2>How this page works</h2>
      <p>
        This isn't a separate directory &mdash; every card here is generated directly from the Lab / Group Name
        field on individual researcher profiles. To add or change your lab, use
        <a href="{{ '/contribute/' | relative_url }}?role=lab">&ldquo;Add or update a lab&rdquo;</a> in the contribution guide
        (it opens the Edit My Profile form). It shows up here the next time the site rebuilds, grouped with anyone else
        from the same lab. Labs list People entries only; students and postdocs appear on
        <a href="{{ '/emerging-researchers/' | relative_url }}">Emerging Researchers</a>.
      </p>
    </div>

  </div>
</section>

