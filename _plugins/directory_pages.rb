# frozen_string_literal: true

# Generates one page per researcher (/people/<slug>/) and one page per paper
# (/papers/<slug>/) straight from _data, so neither needs hand-written files.
#
# Slugs use Jekyll's own slugify (the same as the Liquid `slugify` filter), so
# /people/<slug>/ lines up with the existing /people/#<slug> anchors, photo
# file names, and the author slugs written by fetch_recent_papers.py.
#
# This is a custom plugin, which is fine here: the site is built by
# .github/workflows/deploy.yml (Actions), not GitHub Pages' safe-mode builder.
module Jekyll
  class DirectoryPagesGenerator < Generator
    safe true
    priority :normal

    def generate(site)
      people = site.data["names-people"] || []
      people.each do |person|
        next unless person.is_a?(Hash) && person["name"]

        slug = Utils.slugify(person["name"])
        page = PageWithoutAFile.new(site, site.source, "people/#{slug}", "index.html")
        page.data.merge!(
          "layout" => "person",
          "title" => person["name"],
          "person" => person,
          "slug" => slug,
          "description" => [person["designation"], person["affiliation"]].compact.join(", "),
          "image" => person["photo"]
        )
        site.pages << page
      end

      papers = site.data["papers"] || []
      papers.each do |paper|
        next unless paper.is_a?(Hash) && paper["slug"] && paper["title"]

        page = PageWithoutAFile.new(site, site.source, "papers/#{paper['slug']}", "index.html")
        page.data.merge!(
          "layout" => "paper",
          "title" => TexPlain.plain(paper["title"]),
          "paper" => paper,
          "description" => paper["abstract"].to_s[0, 300],
          "scripts" => ["/assets/js/paper-viewer.js"]
        )
        site.pages << page
      end
    end
  end
end
