# frozen_string_literal: true

module AcademyTheme
  CORE_GITHUB_REPO = "BanaBirSebepVer/academy-core"
  CLIENT_GITHUB_REPO = "BanaBirSebepVer/Academy"
  FALLBACK_GEM_VERSION = "0.2.0"

  class << self
    # Resolves gem/engine version from the `academy-core` git checkout or GitHub repo tags.
    # Note: Avoid requiring non-builtin gems (such as `json`) when `fetch_remote: false`
    # because `academy-theme.gemspec` loads this file before `Bundler.setup` runs.
    def github_version_info(fetch_remote: false)
      @github_version_info_cache ||= {}
      cache_key = fetch_remote ? :remote : :local
      return @github_version_info_cache[cache_key] if @github_version_info_cache.key?(cache_key)

      theme_dir = File.expand_path("../..", __dir__)
      tag = nil
      commit = nil
      build_date = nil

      # 1. Inspect local or Bundler git checkout of academy-core if `.git` is present
      if File.exist?(File.join(theme_dir, ".git"))
        tag = run_git_cmd(theme_dir, "describe", "--tags", "--abbrev=0")
        if tag.nil?
          sorted_tags = run_git_cmd(theme_dir, "tag", "--sort=-v:refname")
          tag = sorted_tags.lines.first.to_s.strip if sorted_tags && !sorted_tags.empty?
        end
        commit = run_git_cmd(theme_dir, "rev-parse", "--short", "HEAD")
        build_date = run_git_cmd(theme_dir, "log", "-1", "--format=%ci")
      end

      # 2. Check Bundler git source revision when installed via `gem "academy-theme", git: ...`
      if commit.nil? && defined?(Gem) && Gem.loaded_specs["academy-theme"]
        src = Gem.loaded_specs["academy-theme"].source
        if src.respond_to?(:revision) && src.revision
          commit = src.revision.to_s[0, 7]
        end
      end

      # 3. Query GitHub API for `BanaBirSebepVer/academy-core` when requested (after Bundler.setup)
      if fetch_remote
        remote = fetch_github_repo_version(CORE_GITHUB_REPO)
        tag = remote[:tag] if remote[:tag] && !remote[:tag].empty?
        commit = remote[:commit] if (commit.nil? || commit.empty?) && remote[:commit]
        build_date = remote[:date] if (build_date.nil? || build_date.empty?) && remote[:date]
      end

      clean_semver = sanitize_gem_version(tag) || FALLBACK_GEM_VERSION
      display_tag = tag && !tag.empty? ? (tag.start_with?("v") ? tag : "v#{tag}") : "v#{clean_semver}"

      @github_version_info_cache[cache_key] = {
        "gem_version" => clean_semver,
        "tag"         => display_tag,
        "commit"      => commit || "main",
        "build_date"  => build_date,
        "core_repo"   => "https://github.com/#{CORE_GITHUB_REPO}",
        "client_repo" => "https://github.com/#{CLIENT_GITHUB_REPO}",
      }
    end

    private

    def run_git_cmd(dir, *args)
      IO.popen(["git", "-C", dir, *args], err: File::NULL, &:read).to_s.strip.then do |out|
        $?.success? && !out.empty? ? out : nil
      end
    rescue StandardError
      nil
    end

    def sanitize_gem_version(raw)
      return nil if raw.nil?

      cleaned = raw.to_s.strip.sub(/\Av/i, "")
      return cleaned if cleaned.match?(/\A\d+(\.\d+)+([a-zA-Z0-9.\-]+)?\z/)

      nil
    end

    def fetch_github_repo_version(repo)
      require "json"
      require "net/http"
      require "uri"

      headers = {
        "Accept"     => "application/vnd.github+json",
        "User-Agent" => "AcademyTheme-Jekyll",
      }
      token = ENV["GITHUB_TOKEN"] || ENV["GH_TOKEN"]
      headers["Authorization"] = "Bearer #{token}" if token && !token.empty?

      release = http_get_json("https://api.github.com/repos/#{repo}/releases/latest", headers)
      if release.is_a?(Hash) && release["tag_name"]
        return {
          tag:    release["tag_name"].to_s.strip,
          commit: release["target_commitish"].to_s[0, 7],
          date:   release["published_at"].to_s.strip,
        }
      end

      tags = http_get_json("https://api.github.com/repos/#{repo}/tags?per_page=1", headers)
      if tags.is_a?(Array) && tags.first.is_a?(Hash) && tags.first["name"]
        sha = tags.first.dig("commit", "sha").to_s[0, 7]
        return { tag: tags.first["name"].to_s.strip, commit: sha, date: nil }
      end

      commit_data = http_get_json("https://api.github.com/repos/#{repo}/commits/main", headers)
      if commit_data.is_a?(Hash) && commit_data["sha"]
        sha = commit_data["sha"].to_s[0, 7]
        date = commit_data.dig("commit", "committer", "date").to_s.strip
        return { tag: nil, commit: sha, date: date }
      end

      {}
    rescue StandardError
      {}
    end

    def http_get_json(url_str, headers)
      uri = URI.parse(url_str)
      http = Net::HTTP.new(uri.host, uri.port)
      http.use_ssl = (uri.scheme == "https")
      http.open_timeout = 2
      http.read_timeout = 2
      req = Net::HTTP::Get.new(uri.request_uri)
      headers.each { |k, v| req[k] = v }
      res = http.request(req)
      return nil unless res.is_a?(Net::HTTPSuccess)

      JSON.parse(res.body)
    rescue StandardError
      nil
    end
  end

  VERSION = github_version_info(fetch_remote: false)["gem_version"]
end
