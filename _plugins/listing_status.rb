# frozen_string_literal: true

require "date"

# Works out, at build time, whether each collaboration request and position is
# still open. The site is rebuilt daily (deploy.yml schedule), so listings move
# to their "past"/"closed" sections on their own.
#
# Collaborations
#   expires: YYYY-MM-DD   last day shown as open (set by the submission form)
#                         default: `collaborations_default_open_days` after `date`
# Positions
#   deadline: YYYY-MM-DD  closes after this day; no deadline = rolling (open)
# Both
#   status: closed        closed early by the poster (Close My … forms)
#   closed_on / closed_reason   recorded by the closing workflow
#
# Sets on each document: `closes_on` (Date or nil), `is_closed`, `closed_early`.
module Jekyll
  class ListingStatus < Generator
    safe true
    priority :high

    def generate(site)
      today = site.time.to_date
      default_days = (site.config["collaborations_default_open_days"] || 183).to_i

      each_doc(site, "collaborations") do |doc|
        posted = to_date(doc.data["date"]) || today
        set_status(doc, to_date(doc.data["expires"]) || (posted + default_days), today)
      end

      each_doc(site, "positions") do |doc|
        set_status(doc, to_date(doc.data["deadline"]), today)
      end
    end

    private

    def each_doc(site, name, &block)
      collection = site.collections[name]
      collection&.docs&.each(&block)
    end

    def set_status(doc, closes_on, today)
      closed_early = doc.data["status"].to_s.strip.downcase == "closed"
      doc.data["closes_on"] = closes_on
      doc.data["closed_early"] = closed_early
      doc.data["is_closed"] = closed_early || (!closes_on.nil? && today > closes_on)
    end

    def to_date(value)
      case value
      when Date then value
      when Time then value.to_date
      when String then (Date.iso8601(value) rescue nil)
      end
    end
  end
end
