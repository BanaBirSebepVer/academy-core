# frozen_string_literal: true

require_relative "lib/academy_theme/version"

Gem::Specification.new do |spec|
  spec.name          = "academy-theme"
  spec.version       = AcademyTheme::VERSION
  spec.authors       = ["Can Bekcan"]
  spec.email         = ["can.bekcan@emu.edu.tr"]

  spec.summary       = "Multilingual, SEO & GEO-optimized Jekyll 4.3+ academic portfolio, CV, and syllabus theme."
  spec.description   = "A modular Jekyll 4.3+ gem-based theme for academicians and researchers featuring " \
                       "centralized multilingual profiles, interactive course syllabi, scholarly citation " \
                       "generators, ORCID publication scraping, and full Schema.org / LLM readability."
  spec.homepage      = "https://github.com/BanaBirSebepVer/academy-core"
  spec.license       = "MIT"

  spec.required_ruby_version = ">= 3.0.0"

  spec.metadata = {
    "source_code_uri"   => "https://github.com/BanaBirSebepVer/academy-core/tree/main",
    "bug_tracker_uri"   => "https://github.com/BanaBirSebepVer/academy-core/issues",
    "plugin_type"       => "theme",
  }

  theme_globs = %w[
    _config.yml
    LICENSE
    README.md
    _layouts/**/*
    _includes/**/*
    _sass/**/*
    assets/css/**/*
    assets/js/**/*
    assets/images/default-avatar.svg
    assets/images/publication-bg.webp
    assets/images/apple-touch-icon.png
    assets/images/favicon.ico
    assets/images/favicon.png
    assets/images/favicon.svg
    assets/images/favicon-16x16.png
    assets/images/favicon-32x32.png
    lib/**/*
    exe/*
    scripts/**/*.py
  ]

  spec.files = Dir.glob(theme_globs, File::FNM_DOTMATCH)
                  .select { |f| File.file?(f) }
                  .reject { |f| f.include?("__pycache__") || f.end_with?(".pyc", ".DS_Store") }
                  .uniq
                  .sort

  spec.bindir        = "exe"
  spec.executables   = %w[academy-sync academy-verify academy-bundle-js]
  spec.require_paths = ["lib"]

  spec.add_runtime_dependency "jekyll", ">= 4.3.0", "< 5.0"
  spec.add_runtime_dependency "jekyll-feed", "~> 0.15"
  spec.add_runtime_dependency "jekyll-redirect-from", "~> 0.16"
  spec.add_runtime_dependency "jekyll-seo-tag", "~> 2.8"
  spec.add_runtime_dependency "jekyll-sitemap", "~> 1.4"
  spec.add_runtime_dependency "kramdown-parser-gfm", "~> 1.1"

  spec.add_development_dependency "bundler", ">= 2.2"
  spec.add_development_dependency "webrick", "~> 1.8"
end
