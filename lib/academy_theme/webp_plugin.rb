# frozen_string_literal: true

require "digest"
require "fileutils"
require "open3"
require "set"

module AcademyTheme
  # Built-in Jekyll 4.3+ WebP Image Transformer.
  # - Converts non-WebP raster images (`.jpg`, `.jpeg`, `.png`, `.gif`, `.bmp`, `.tif`, `.tiff`)
  #   into `.webp` using whichever encoder is available (`cwebp`/`gif2webp`, Python `Pillow`,
  #   or ImageMagick `magick`/`convert`).
  # - Removes the original non-WebP image files from the built site (`_site/`) once converted,
  #   and rewrites all URL references (HTML `<img>`, `srcset`, OpenGraph/Twitter `<meta>`,
  #   JSON-LD, analytics payloads, CSS, XML, JSON) to `.webp`.
  # - Preserves all favicon files untouched in their original format.
  module WebpPlugin
    CONVERTIBLE_EXTS    = %w[.jpg .jpeg .png .gif .bmp .tif .tiff].freeze
    FAVICON_BASENAME_RE = /\A(favicon|apple-touch-icon|android-chrome|mstile|safari-pinned-tab)/i.freeze
    REWRITABLE_OUT_EXTS = %w[.html .htm .xml .json .css .txt].freeze

    class << self
      def detect_encoder
        return @encoder if defined?(@encoder)

        @cwebp_bin    = find_executable("cwebp", "-version")
        @gif2webp_bin = find_executable("gif2webp", "-version")
        @python_bin   = find_python_pillow_webp
        @magick_bin   = find_executable("magick", "-version")
        @convert_bin  = @magick_bin ? nil : find_executable("convert", "-version")

        @encoder =
          if @cwebp_bin
            :cwebp
          elsif @python_bin
            :pillow
          elsif @magick_bin
            :magick
          elsif @convert_bin
            :convert
          else
            nil
          end
      end

      def prepare_webp_assets!(site)
        @converted_urls       = {}
        @url_regex            = nil
        @cached_outputs       = []
        @removed_destinations = []

        webp_cfg = site.config["webp"]
        return if webp_cfg.is_a?(Hash) && webp_cfg["enabled"] == false

        encoder = detect_encoder
        unless encoder
          Jekyll.logger.info "AcademyTheme WebP:", "No WebP encoder found; keeping original images."
          return
        end

        quality = ((webp_cfg.is_a?(Hash) ? webp_cfg["quality"] : nil) || 82).to_i.clamp(1, 100)
        cache_dir = File.join(site.cache_dir, "academy-webp")
        FileUtils.mkdir_p(cache_dir)

        baseurl  = site.config["baseurl"].to_s.sub(%r!/+\z!, "")
        site_url = site.config["url"].to_s.sub(%r!/+\z!, "")

        configured_favicons = collect_configured_favicons(site, baseurl)
        existing_webp_urls  = collect_existing_webp_urls(site)
        files_to_remove     = []
        converted_count     = 0

        site.static_files.each do |sf|
          src_path = sf.path
          next unless src_path && File.file?(src_path)

          ext = File.extname(src_path).downcase
          rel_url = sf.url.to_s
          next if rel_url.empty?

          # Favicon files must never be changed or removed
          next if favicon_file?(src_path, rel_url, ext, configured_favicons)
          next unless CONVERTIBLE_EXTS.include?(ext)

          webp_rel_url = rel_url.sub(/\.[^.\/]+\z/, ".webp")
          orig_dest    = sf.destination(site.dest)
          dest_webp    = orig_dest.sub(/\.[^.\/]+\z/, ".webp")

          if existing_webp_urls.include?(webp_rel_url)
            files_to_remove << sf
            @removed_destinations << orig_dest
            register_url_mappings(rel_url, webp_rel_url, baseurl, site_url)
            converted_count += 1
            next
          end

          stat        = File.stat(src_path)
          cache_key   = Digest::SHA256.hexdigest("#{src_path}|#{stat.size}|#{stat.mtime.to_i}|#{quality}")
          cached_webp = File.join(cache_dir, "#{cache_key}.webp")

          unless File.file?(cached_webp) && File.size(cached_webp).positive?
            convert_file(src_path, cached_webp, quality, ext, encoder)
          end

          next unless File.file?(cached_webp) && File.size(cached_webp).positive?

          @cached_outputs << [cached_webp, dest_webp]
          @removed_destinations << orig_dest
          files_to_remove << sf
          register_url_mappings(rel_url, webp_rel_url, baseurl, site_url)
          converted_count += 1
        end

        unless files_to_remove.empty?
          remove_ids = files_to_remove.each_with_object(Set.new) { |f, s| s.add(f.object_id) }
          site.static_files.reject! { |f| remove_ids.include?(f.object_id) }
          site.collections.each_value do |col|
            col.files.reject! { |f| remove_ids.include?(f.object_id) } if col.respond_to?(:files) && col.files
          end
        end

        unless @converted_urls.empty?
          sorted_keys = @converted_urls.keys.sort_by { |k| -k.length }
          union_pattern = sorted_keys.map { |k| Regexp.escape(k) }.join("|")
          @url_regex = /(?<![A-Za-z0-9.\-:])(?:#{union_pattern})(?![A-Za-z0-9_.\-])/
          Jekyll.logger.info "AcademyTheme WebP:", "Converted #{converted_count} image(s) to WebP and excluded non-WebP originals."
        end
      rescue StandardError => e
        Jekyll.logger.warn "AcademyTheme WebP:", "WebP processing error (#{e.message})"
      end

      def rewrite_rendered_output(doc_or_page)
        return if @url_regex.nil? || @converted_urls.nil? || @converted_urls.empty?

        output = doc_or_page.output
        return unless output.is_a?(String) && !output.empty?

        if doc_or_page.respond_to?(:output_ext)
          out_ext = doc_or_page.output_ext.to_s.downcase
          return unless out_ext.empty? || REWRITABLE_OUT_EXTS.include?(out_ext)
        end

        doc_or_page.output = output.gsub(@url_regex) { |matched| @converted_urls[matched] || matched }
      end

      # Alias preserved for backwards compatibility
      alias rewrite_html_images rewrite_rendered_output

      def write_webp_files!
        if @removed_destinations && !@removed_destinations.empty?
          @removed_destinations.each do |orig_dest|
            FileUtils.rm_f(orig_dest) if orig_dest && File.exist?(orig_dest)
          end
        end

        return if @cached_outputs.nil? || @cached_outputs.empty?

        @cached_outputs.each do |cached_webp, dest_webp|
          next unless File.file?(cached_webp)

          FileUtils.mkdir_p(File.dirname(dest_webp))
          FileUtils.cp(cached_webp, dest_webp)
        end
      end

      private

      def favicon_file?(src_path, rel_url, ext, configured_favicons)
        return true if ext == ".ico"
        return true if configured_favicons.include?(rel_url)

        basename = File.basename(src_path, ext)
        return true if basename.match?(FAVICON_BASENAME_RE) || basename.match?(/favicon/i)
        return true if rel_url.match?(%r!(?:\A|/)favicons?/!i)

        false
      end

      def collect_configured_favicons(site, baseurl)
        favicons = Set.new
        raw_candidates = [
          site.data.is_a?(Hash) && site.data["person"].is_a?(Hash) ? site.data["person"]["favicon"] : nil,
          site.config["favicon"]
        ].compact

        raw_candidates.each do |raw|
          path = raw.to_s.strip
          next if path.empty? || path.start_with?("http://", "https://")

          path = "/#{path}" unless path.start_with?("/")
          favicons.add(path)
          if !baseurl.empty? && path.start_with?("#{baseurl}/")
            favicons.add(path.sub(/\A#{Regexp.escape(baseurl)}/, ""))
          end
        end

        favicons
      end

      def collect_existing_webp_urls(site)
        urls = Set.new
        site.static_files.each do |sf|
          next unless sf.path && File.extname(sf.path).casecmp(".webp").zero?

          url = sf.url.to_s
          urls.add(url) unless url.empty?
        end
        urls
      end

      def register_url_mappings(rel_url, webp_rel_url, baseurl, site_url)
        pairs = [[rel_url, webp_rel_url]]
        if rel_url.include?(" ")
          pairs << [rel_url.gsub(" ", "%20"), webp_rel_url.gsub(" ", "%20")]
        end

        pairs.each do |orig_rel, target_rel|
          @converted_urls[orig_rel] = target_rel

          if !baseurl.empty?
            prefixed_orig   = "#{baseurl}#{orig_rel}"
            prefixed_target = "#{baseurl}#{target_rel}"
            @converted_urls[prefixed_orig] = prefixed_target
            @converted_urls["#{site_url}#{prefixed_orig}"] = "#{site_url}#{prefixed_target}" unless site_url.empty?
          end

          unless site_url.empty?
            @converted_urls["#{site_url}#{orig_rel}"] = "#{site_url}#{target_rel}"
          end

          if orig_rel.start_with?("/assets/")
            css_rel_orig   = "../#{orig_rel.delete_prefix('/assets/')}"
            css_rel_target = "../#{target_rel.delete_prefix('/assets/')}"
            @converted_urls[css_rel_orig] = css_rel_target
          end
        end
      end

      def convert_file(src, dst, quality, ext, encoder)
        tmp = "#{dst}.tmp"
        ok =
          if ext == ".gif"
            convert_gif(src, tmp, quality)
          else
            run_encoder(encoder, src, tmp, quality) || run_fallback_encoders(encoder, src, tmp, quality)
          end

        if ok && File.file?(tmp) && File.size(tmp).positive?
          FileUtils.mv(tmp, dst)
          true
        else
          FileUtils.rm_f(tmp)
          false
        end
      rescue StandardError
        FileUtils.rm_f(tmp)
        false
      end

      def convert_gif(src, tmp, quality)
        if @gif2webp_bin
          return true if system(@gif2webp_bin, "-quiet", "-q", quality.to_s, src, "-o", tmp, out: File::NULL, err: File::NULL) &&
                         File.file?(tmp) && File.size(tmp).positive?
        end

        if @python_bin
          py = <<~PY
            import os, sys
            from PIL import Image
            src, dst, q = sys.argv[1], sys.argv[2], int(sys.argv[3])
            im = Image.open(src)
            if os.path.getsize(src) <= 1048576 and getattr(im, "is_animated", False) and getattr(im, "n_frames", 1) <= 60:
                im.save(dst, "WEBP", quality=q, method=0, save_all=True)
            else:
                im.save(dst, "WEBP", quality=q, method=4)
          PY
          return true if system(@python_bin, "-c", py, src, tmp, quality.to_s, out: File::NULL, err: File::NULL) &&
                         File.file?(tmp) && File.size(tmp).positive?
        end

        return true if @magick_bin && system(@magick_bin, src, "-quality", quality.to_s, "webp:#{tmp}", out: File::NULL, err: File::NULL)
        return true if @convert_bin && system(@convert_bin, src, "-quality", quality.to_s, "webp:#{tmp}", out: File::NULL, err: File::NULL)

        false
      end

      def run_encoder(encoder, src, tmp, quality)
        case encoder
        when :cwebp
          @cwebp_bin && system(@cwebp_bin, "-quiet", "-q", quality.to_s, src, "-o", tmp, out: File::NULL, err: File::NULL)
        when :pillow
          return false unless @python_bin

          py = "import sys; from PIL import Image; im = Image.open(sys.argv[1]); im.save(sys.argv[2], 'WEBP', quality=int(sys.argv[3]), method=4)"
          system(@python_bin, "-c", py, src, tmp, quality.to_s, out: File::NULL, err: File::NULL)
        when :magick
          @magick_bin && system(@magick_bin, src, "-quality", quality.to_s, "webp:#{tmp}", out: File::NULL, err: File::NULL)
        when :convert
          @convert_bin && system(@convert_bin, src, "-quality", quality.to_s, "webp:#{tmp}", out: File::NULL, err: File::NULL)
        else
          false
        end
      end

      def run_fallback_encoders(primary, src, tmp, quality)
        %i[pillow magick convert cwebp].each do |candidate|
          next if candidate == primary

          FileUtils.rm_f(tmp)
          return true if run_encoder(candidate, src, tmp, quality) && File.file?(tmp) && File.size(tmp).positive?
        end
        false
      end

      def search_paths
        env_dirs = ENV.fetch("PATH", "").split(File::PATH_SEPARATOR)
        (env_dirs + ["/opt/homebrew/bin", "/usr/local/bin", "/usr/bin"]).uniq
      end

      def find_executable(name, *check_args)
        search_paths.each do |dir|
          next if dir.nil? || dir.empty?

          candidate = File.join(dir, name)
          next unless File.file?(candidate) && File.executable?(candidate)

          _out, status = Open3.capture2(candidate, *check_args, err: File::NULL)
          return candidate if status.success?
        rescue StandardError
          next
        end
        nil
      end

      def find_python_pillow_webp
        check_code = "from PIL import Image, features; raise SystemExit(0 if features.check('webp') else 1)"
        search_paths.each do |dir|
          next if dir.nil? || dir.empty?

          candidate = File.join(dir, "python3")
          next unless File.file?(candidate) && File.executable?(candidate)

          _out, status = Open3.capture2(candidate, "-c", check_code, err: File::NULL)
          return candidate if status.success?
        rescue StandardError
          next
        end
        nil
      end
    end
  end
end

Jekyll::Hooks.register :site, :pre_render do |site|
  AcademyTheme::WebpPlugin.prepare_webp_assets!(site)
end

Jekyll::Hooks.register :documents, :post_render do |doc|
  AcademyTheme::WebpPlugin.rewrite_rendered_output(doc)
end

Jekyll::Hooks.register :pages, :post_render do |page|
  AcademyTheme::WebpPlugin.rewrite_rendered_output(page)
end

Jekyll::Hooks.register :site, :post_write do |_site|
  AcademyTheme::WebpPlugin.write_webp_files!
end
