# frozen_string_literal: true

require "jekyll"
require "uri"
require "yaml"
require_relative "academy_theme/version"
require_relative "academy_theme/webp_plugin"

module AcademyTheme
  THEME_ROOT     = File.expand_path("..", __dir__).freeze
  LOCALES_DIR    = File.join(__dir__, "academy_theme", "locales").freeze
  ENDPOINTS_DIR  = File.join(__dir__, "academy_theme", "endpoints").freeze
  ENDPOINT_FILES = %w[robots.txt llms.txt llms-full.txt ai.json].freeze

  class << self
    def deep_merge(base, override)
      result = stringify_hash(base)
      stringify_hash(override).each do |key, val|
        result[key] =
          if result[key].is_a?(Hash) && val.is_a?(Hash)
            deep_merge(result[key], val)
          else
            deep_dup(val)
          end
      end
      result
    end

    def load_yaml_file(path)
      return {} unless path && File.file?(path)

      loaded = if defined?(Jekyll::SafeYAML)
                 Jekyll::SafeYAML.load_file(path)
               else
                 YAML.safe_load_file(path, permitted_classes: [Date, Time])
               end
      loaded.is_a?(Hash) ? stringify_hash(loaded) : {}
    rescue StandardError => e
      Jekyll.logger.warn "AcademyTheme:", "Failed to parse YAML #{path}: #{e.message}"
      {}
    end

    # Normalizes `site.config["url"]` and `site.config["baseurl"]` so common client
    # mistakes (trailing slashes, `https:/host`, `url` already ending with `baseurl`,
    # or `baseurl` accidentally set to `/hostname`) never produce broken doubled URLs.
    def sanitize_site_urls!(site)
      raw_url = site.config["url"].to_s.strip
      raw_base = site.config["baseurl"].to_s.strip

      unless raw_url.empty?
        raw_url = raw_url.sub(%r!\A(https?):/+([^/])!i, '\1://\2').sub(%r!/+\z!, "")
      end

      unless raw_base.empty?
        raw_base = "/" + raw_base.gsub(%r!/+!, "/").sub(%r!\A/+!, "").sub(%r!/+\z!, "")
        raw_base = "" if raw_base == "/"
      end

      if !raw_url.empty? && !raw_base.empty?
        begin
          uri = URI.parse(raw_url)
          # Strip accidental baseurl="/hostname" (e.g. url="https://github.canbekcan.com", baseurl="/github.canbekcan.com")
          if uri.host && raw_base.casecmp("/#{uri.host}").zero?
            raw_base = ""
          elsif uri.path && !uri.path.empty? && uri.path.casecmp(raw_base).zero?
            # Strip duplicate baseurl suffix from `url` (e.g. url="https://user.github.io/Academy", baseurl="/Academy")
            uri.path = ""
            raw_url = uri.to_s.sub(%r!/+\z!, "")
          end
        rescue URI::InvalidURIError
          # Leave as-is if non-standard URI
        end
      end

      site.config["url"] = raw_url unless raw_url.empty?
      site.config["baseurl"] = raw_base
      site.baseurl = raw_base
    end

    def apply_theme_config!(site)
      sanitize_site_urls!(site)
      return if site.config["ignore_theme_config"] == true

      theme_cfg_path = File.join(THEME_ROOT, "_config.yml")
      return unless File.file?(theme_cfg_path)

      user_cfg_path = site.in_source_dir("_config.yml")
      same_source = File.file?(user_cfg_path) &&
                    File.realpath(user_cfg_path) == File.realpath(theme_cfg_path)
      user_raw_cfg = (!same_source && File.file?(user_cfg_path)) ? load_yaml_file(user_cfg_path) : {}
      theme_cfg = load_yaml_file(theme_cfg_path)

      unless same_source
        theme_cfg.each do |key, val|
          next if Jekyll::Configuration::DEFAULTS.key?(key)
          next if key == "theme"

          if site.config[key].nil?
            site.config[key] = deep_dup(val)
          elsif val.is_a?(Hash) && site.config[key].is_a?(Hash)
            site.config[key] = deep_merge(val, site.config[key])
          end
        end

        if theme_cfg["collections"].is_a?(Hash)
          user_cols = site.config["collections"].is_a?(Hash) ? site.config["collections"] : {}
          site.config["collections"] = deep_merge(theme_cfg["collections"], user_cols)
        end

        if theme_cfg["permalink"] && !user_raw_cfg.key?("permalink") &&
           site.config["permalink"] == Jekyll::Configuration::DEFAULTS["permalink"]
          site.config["permalink"] = theme_cfg["permalink"]
          site.permalink_style = theme_cfg["permalink"].to_sym
        end

        if theme_cfg.key?("future") && !user_raw_cfg.key?("future")
          site.config["future"] = theme_cfg["future"]
          site.future = theme_cfg["future"]
        end

        if theme_cfg["include"].is_a?(Array)
          merged_includes = (Array(site.config["include"]) | theme_cfg["include"])
          site.config["include"] = merged_includes
          site.include = merged_includes
        end

        if theme_cfg["exclude"].is_a?(Array)
          merged_excludes = (Array(site.config["exclude"]) | theme_cfg["exclude"])
          site.config["exclude"] = merged_excludes
          site.exclude = merged_excludes
        end
      end

      base_defaults = same_source ? [] : Array(theme_cfg["defaults"]).map { |d| deep_dup(d) }
      dynamic_defaults = build_dynamic_lang_defaults(
        Array(site.config["languages"]).map(&:to_s),
        (site.config["default_lang"] || "tr").to_s,
        base_defaults + Array(site.config["defaults"])
      )

      combined_defaults = []
      (base_defaults + dynamic_defaults + Array(site.config["defaults"])).each do |entry|
        combined_defaults << entry unless combined_defaults.include?(entry)
      end
      site.config["defaults"] = combined_defaults
      site.frontmatter_defaults.reset
    end

    def merge_locales!(site)
      return unless File.directory?(LOCALES_DIR)

      site.data["locales"] = {} unless site.data["locales"].is_a?(Hash)

      Dir.glob(File.join(LOCALES_DIR, "*.{yml,yaml}")).sort.each do |locale_file|
        lang = File.basename(locale_file, File.extname(locale_file))
        theme_dict = load_yaml_file(locale_file)
        user_dict = site.data["locales"][lang]

        site.data["locales"][lang] =
          if user_dict.is_a?(Hash)
            deep_merge(theme_dict, user_dict)
          else
            theme_dict
          end
      end
    end

    # Scopes lesson sub-module URLs under their parent course slug so multiple courses
    # with `week-01.md` / `description.md` never collide on the same output destination.
    def scope_lesson_submodule_permalinks!(site)
      lessons = site.collections["lessons"]
      return unless lessons

      sub_layouts = %w[lesson/description lesson/outcomes lesson/policy lesson/grading lesson/notes lesson/week]
      default_lang = (site.config["default_lang"] || "tr").to_s

      lessons.docs.each do |doc|
        layout = doc.data["layout"].to_s
        next unless sub_layouts.include?(layout)

        parts = doc.relative_path.split("/")
        next unless parts.length >= 4 # _lessons/<lang>/<course>/<module>.md

        lang = (doc.data["lang"] || parts[1]).to_s
        course_slug = parts[-2]
        mod_slug = File.basename(parts[-1], File.extname(parts[-1]))
        prefix = lang == default_lang ? "" : "/#{lang}"
        lesson_slug = lang == "tr" ? "dersler" : "lessons"
        doc.data["permalink"] = "#{prefix}/#{lesson_slug}/#{course_slug}/#{mod_slug}/"
      end
    end

    # Populates `site.data["version"]` authoritatively from the `BanaBirSebepVer/academy-core` GitHub repository.
    def ensure_version_data!(site)
      gh_info = github_version_info(fetch_remote: true)
      site.data["version"] = {
        "tag"          => gh_info["tag"],
        "commit"       => gh_info["commit"],
        "build_date"   => gh_info["build_date"] || site.time.utc.strftime("%Y-%m-%d %H:%M UTC"),
        "core_repo"    => gh_info["core_repo"],
        "client_repo"  => gh_info["client_repo"],
        "commit_count" => 0,
        "behind_count" => 0,
      }
    end

    private

    def build_dynamic_lang_defaults(languages, default_lang, existing_defaults)
      existing_paths = existing_defaults.filter_map do |d|
        d.is_a?(Hash) && d["scope"].is_a?(Hash) ? d["scope"]["path"].to_s : nil
      end

      extra = []
      languages.each do |lang|
        next if lang.empty?

        prefix = lang == default_lang ? "" : "/#{lang}"
        lesson_slug = lang == "tr" ? "dersler" : "lessons"
        post_slug   = lang == "tr" ? "yazilar" : "posts"
        pub_slug    = lang == "tr" ? "yayinlar" : "publications"
        proj_slug   = lang == "tr" ? "projeler" : "projects"

        candidates = [
          {
            "scope"  => { "path" => "_lessons/#{lang}", "type" => "lessons" },
            "values" => { "layout" => "lesson", "lang" => lang, "permalink" => "#{prefix}/#{lesson_slug}/:name/" },
          },
          {
            "scope"  => { "path" => "_posts/#{lang}", "type" => "posts" },
            "values" => { "layout" => "post/single", "lang" => lang, "permalink" => "#{prefix}/#{post_slug}/:year/:month/:day/:title/" },
          },
          {
            "scope"  => { "path" => "_publications/#{lang}", "type" => "publications" },
            "values" => { "layout" => "publication/single", "lang" => lang, "permalink" => "#{prefix}/#{pub_slug}/:name/" },
          },
          {
            "scope"  => { "path" => "_project/#{lang}", "type" => "project" },
            "values" => { "layout" => "project/single", "lang" => lang, "permalink" => "#{prefix}/#{proj_slug}/:name/" },
          },
          {
            "scope"  => { "path" => "_person/#{lang}", "type" => "person" },
            "values" => { "lang" => lang },
          },
          {
            "scope"  => { "path" => "pages/#{lang}" },
            "values" => { "layout" => "page", "lang" => lang },
          },
        ]

        candidates.each do |cand|
          extra << cand unless existing_paths.include?(cand["scope"]["path"])
        end
      end
      extra
    end

    def stringify_hash(obj)
      return {} unless obj.is_a?(Hash)

      obj.each_with_object({}) do |(k, v), memo|
        memo[k.to_s] = v.is_a?(Hash) ? stringify_hash(v) : deep_dup(v)
      end
    end

    def deep_dup(val)
      case val
      when Hash
        stringify_hash(val)
      when Array
        val.map { |item| deep_dup(item) }
      else
        val
      end
    end
  end

  class EndpointsGenerator < Jekyll::Generator
    safe true
    priority :low

    def generate(site)
      return unless File.directory?(ENDPOINTS_DIR)

      ENDPOINT_FILES.each do |filename|
        target_url = "/#{filename}"
        already_defined = site.pages.any? { |p| p.url == target_url || p.name == filename } ||
                          site.static_files.any? { |f| f.relative_path == target_url }
        next if already_defined

        template_path = File.join(ENDPOINTS_DIR, filename)
        next unless File.file?(template_path)

        raw = File.read(template_path, encoding: "utf-8")
        front_matter = { "layout" => nil, "permalink" => target_url }
        body = raw

        if raw =~ /\A---\s*\r?\n(.*?)\r?\n---\s*\r?\n/m
          parsed_fm = YAML.safe_load(Regexp.last_match(1))
          front_matter.merge!(parsed_fm) if parsed_fm.is_a?(Hash)
          body = Regexp.last_match.post_match
        end

        page = Jekyll::PageWithoutAFile.new(site, ENDPOINTS_DIR, "", filename)
        page.data.merge!(front_matter)
        page.content = body
        site.pages << page
      end
    end
  end
end

Jekyll::Hooks.register :site, :after_init do |site|
  AcademyTheme.apply_theme_config!(site)
end

Jekyll::Hooks.register :site, :post_read do |site|
  AcademyTheme.merge_locales!(site)
  AcademyTheme.ensure_version_data!(site)
  AcademyTheme.scope_lesson_submodule_permalinks!(site)
end
