# frozen_string_literal: true

# Turns the simple inline LaTeX that appears in ePrint titles
# (e.g. "$\mathcal{iO}$ from LWE", "$\mathcal{O}(n)$ random bits") into plain
# readable text, without shipping a math renderer. Unknown commands are left
# with their backslash removed rather than guessed at.
module Jekyll
  module TexPlain
    SYMBOLS = {
      "cdot" => "·", "times" => "×", "leq" => "≤", "le" => "≤", "geq" => "≥", "ge" => "≥",
      "neq" => "≠", "approx" => "≈", "ell" => "ℓ", "lambda" => "λ", "epsilon" => "ε",
      "varepsilon" => "ε", "delta" => "δ", "alpha" => "α", "beta" => "β", "gamma" => "γ",
      "mu" => "μ", "pi" => "π", "sigma" => "σ", "tau" => "τ", "omega" => "ω", "Omega" => "Ω",
      "infty" => "∞", "rightarrow" => "→", "to" => "→", "log" => "log", "poly" => "poly",
      "ldots" => "…", "dots" => "…", "sqrt" => "√",
    }.freeze

    def self.plain(input)
      s = input.to_s
      return s unless s.include?("$") || s.include?("\\")

      s = s.gsub(/\\(?:mathcal|mathsf|mathbf|mathrm|mathit|mathbb|text|textsf|textbf|textit|texttt|operatorname)\s*\{([^{}]*)\}/, '\1')
      s = s.gsub(/\\([A-Za-z]+)/) { SYMBOLS.fetch(Regexp.last_match(1), Regexp.last_match(1)) }
      s = s.gsub(/[_^]\{([^{}]*)\}/, '\1').gsub(/[{}]/, "")
      s.delete("$").gsub(/\s+/, " ").strip
    end

    def tex_plain(input)
      TexPlain.plain(input)
    end

    # Same, but keeps paragraph breaks (for abstracts).
    def tex_plain_keep_breaks(input)
      input.to_s.split(/\n{2,}/).map { |para| TexPlain.plain(para) }.join("\n\n")
    end
  end
end

Liquid::Template.register_filter(Jekyll::TexPlain)
