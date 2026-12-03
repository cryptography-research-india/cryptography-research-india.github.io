# frozen_string_literal: true

require "date"

# Works out, at build time, whether each collaboration request is still open.
#
#   expires: YYYY-MM-DD   last day the request is shown as open (set by the
#                         submission form from "How long should this stay open?")
#   status: closed        closes it early (e.g. the poster found a collaborator)
#
# Requests without `expires` stay open for `collaborations_default_open_days`
# (see _config.yml) after their `date`. The site is rebuilt daily
# (deploy.yml schedule), so requests move to "Past" on their own.
#
# Sets on each document: `closes_on` (Date) and `is_closed` (true/false).
module Jekyll
  class CollaborationStatus < Generator
    safe true
    priority :high

    def generate(site)
      collection = site.collections["collaborations"]
      return unless collection

      today = site.time.to_date
      default_days = (site.config["collaborations_default_open_days"] || 183).to_i

      collection.docs.each do |doc|
        posted = to_date(doc.data["date"]) || today
        closes_on = to_date(doc.data["expires"]) || (posted + default_days)
        closed_by_poster = doc.data["status"].to_s.strip.downcase == "closed"
        doc.data["closes_on"] = closes_on
        doc.data["is_closed"] = closed_by_poster || today > closes_on
        doc.data["closed_early"] = closed_by_poster
      end
    end

    private

    def to_date(value)
      case value
      when Date then value
      when Time then value.to_date
      when String then (Date.iso8601(value) rescue nil)
      end
    end
  end
end
