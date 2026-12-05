# frozen_string_literal: true

require "digest"
require "fileutils"
require "open3"

module AcademyTheme
  # Built-in Jekyll 4.3+ WebP Image Optimizer with Graceful JPG/PNG Fallback.
  # - Automatically converts `.jpg`, `.jpeg`, and `.png` static assets into `.webp`
  #   using whichever encoder is available (`cwebp`, Python `Pillow`, or `magick`).
  # - Rewrites HTML `<img src="...">` attributes to `.webp` ONLY for images whose
  #   `.webp` conversion succeeded, adding an automatic `onerror` fallback to the
  #   original `.jpg`/`.png` file.
  # - If no WebP encoder is available on the host (or conversion of a specific file
  #   is not possible), keeps the original `.jpg`/`.png` seamlessly without error.
  module WebpPlugin
    CONVERTIBLE_EXTS = %w[.jpg .jpeg .png].freeze
    SKIP_BASENAMES   = /\A(favicon|apple-touch-icon|android-chrome|mstile)/i.freeze

    class << self
      def detect_encoder
        return @encoder if defined?(@encoder)

        @encoder =
          if command_available?("cwebp", "-version")
            :cwebp
          elsif python_pillow_webp_available?
            :pillow
          elsif command_available?("magick", "-version")
            :magick
          elsif command_available?("convert", "-version")
            :convert
          else
            nil
          end
      end

      def prepare_webp_assets!(site)
        @converted_urls = {}
        @cached_outputs = []

        webp_cfg = site.config["webp"]
        return if webp_cfg.is_a?(Hash) && webp_cfg["enabled"] == false

        encoder = detect_encoder
        unless encoder
          Jekyll.logger.info "AcademyTheme WebP:", "No WebP encoder found; serving original JPG/PNG images."
          return
        end

        quality = ((webp_cfg.is_a?(Hash) ? webp_cfg["quality"] : nil) || 82).to_i.clamp(1, 100)
        cache_dir = File.join(site.cache_dir, "academy-webp")
        FileUtils.mkdir_p(cache_dir)

        baseurl = site.config["baseurl"].to_s.sub(%r!/+\z!, "")

        site.static_files.each do |sf|
          src_path = sf.path
          next unless src_path && File.file?(src_path)

          ext = File.extname(src_path).downcase
          next unless CONVERTIBLE_EXTS.include?(ext)

          basename = File.basename(src_path, ext)
          next if basename.match?(SKIP_BASENAMES)

          rel_url = sf.url.to_s # e.g. "/assets/images/Can-Bekcan.jpg"
          next if rel_url.empty?

          webp_rel_url = rel_url.sub(/\.[^.\/]+\z/, ".webp")
          stat = File.stat(src_path)
          cache_key = Digest::SHA256.hexdigest("#{src_path}|#{stat.size}|#{stat.mtime.to_i}|#{quality}")
          cached_webp = File.join(cache_dir, "#{cache_key}.webp")

          unless File.file?(cached_webp) && File.size(cached_webp).positive?
            convert_file(src_path, cached_webp, quality, encoder)
          end

          next unless File.file?(cached_webp) && File.size(cached_webp).positive?

          dest_webp = sf.destination(site.dest).sub(/\.[^.\/]+\z/, ".webp")
          @cached_outputs << [cached_webp, dest_webp]

          # Register both unprefixed and baseurl-prefixed URL mappings
          @converted_urls[rel_url] = webp_rel_url
          if !baseurl.empty?
            @converted_urls["#{baseurl}#{rel_url}"] = "#{baseurl}#{webp_rel_url}"
          end
        end

        unless @converted_urls.empty?
          Jekyll.logger.info "AcademyTheme WebP:", "Prepared #{@converted_urls.size / (baseurl.empty? ? 1 : 2)} WebP image(s) via #{encoder}."
        end
      rescue StandardError => e
        Jekyll.logger.warn "AcademyTheme WebP:", "Fallback to JPG/PNG (#{e.message})"
      end

      def rewrite_html_images(doc_or_page)
        return if @converted_urls.nil? || @converted_urls.empty?

        output = doc_or_page.output
        return unless output.is_a?(String) && output.include?("<img")

        ext_ok = doc_or_page.respond_to?(:output_ext) ? doc_or_page.output_ext == ".html" : true
        return unless ext_ok

        doc_or_page.output = output.gsub(/<img\b[^>]*>/i) do |img_tag|
          rewrite_single_img_tag(img_tag)
        end
      end

      def write_webp_files!
        return if @cached_outputs.nil? || @cached_outputs.empty?

        @cached_outputs.each do |cached_webp, dest_webp|
          next unless File.file?(cached_webp)

          FileUtils.mkdir_p(File.dirname(dest_webp))
          FileUtils.cp(cached_webp, dest_webp)
        end
      end

      private

      def rewrite_single_img_tag(img_tag)
        match = img_tag.match(/\bsrc=(["'])([^"']+)\1/i)
        return img_tag unless match

        quote = match[1]
        raw_src = match[2]
        path_part, query_part = raw_src.split("?", 2)

        # Match either relative URL or full site URL ending in a converted asset path
        webp_src = nil
        if @converted_urls.key?(path_part)
          webp_src = @converted_urls[path_part]
        elsif path_part.start_with?("http://", "https://")
          @converted_urls.each do |orig_rel, webp_rel|
            if path_part.end_with?(orig_rel)
              webp_src = path_part[0...(path_part.length - orig_rel.length)] + webp_rel
              break
            end
          end
        end

        return img_tag unless webp_src

        final_webp = query_part ? "#{webp_src}?#{query_part}" : webp_src
        updated = img_tag.sub(/\bsrc=(["'])#{Regexp.escape(raw_src)}\1/i, "src=#{quote}#{final_webp}#{quote}")

        # Attach automatic fallback to original JPG/PNG if no onerror handler is present yet
        unless updated.match?(/\bonerror=/i)
          safe_fallback = raw_src.gsub("'", "%27")
          updated = updated.sub(/\/?\s*>\z/, " onerror=\"this.onerror=null;this.src='#{safe_fallback}';\">")
        end

        updated
      end

      def convert_file(src, dst, quality, encoder)
        tmp = "#{dst}.tmp"
        ok =
          case encoder
          when :cwebp
            system("cwebp", "-quiet", "-q", quality.to_s, src, "-o", tmp, out: File::NULL, err: File::NULL)
          when :pillow
            py = "import sys; from PIL import Image; im = Image.open(sys.argv[1]); im.save(sys.argv[2], 'WEBP', quality=int(sys.argv[3]), method=4)"
            system("python3", "-c", py, src, tmp, quality.to_s, out: File::NULL, err: File::NULL)
          when :magick
            system("magick", src, "-quality", quality.to_s, "webp:#{tmp}", out: File::NULL, err: File::NULL)
          when :convert
            system("convert", src, "-quality", quality.to_s, "webp:#{tmp}", out: File::NULL, err: File::NULL)
          else
            false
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

      def command_available?(*cmd)
        _out, status = Open3.capture2(*cmd, err: File::NULL)
        status.success?
      rescue StandardError
        false
      end

      def python_pillow_webp_available?
        out, status = Open3.capture2(
          "python3", "-c",
          "from PIL import Image, features; raise SystemExit(0 if features.check('webp') else 1)",
          err: File::NULL
        )
        _ = out
        status.success?
      rescue StandardError
        false
      end
    end
  end
end

Jekyll::Hooks.register :site, :pre_render do |site|
  AcademyTheme::WebpPlugin.prepare_webp_assets!(site)
end

Jekyll::Hooks.register :documents, :post_render do |doc|
  AcademyTheme::WebpPlugin.rewrite_html_images(doc)
end

Jekyll::Hooks.register :pages, :post_render do |page|
  AcademyTheme::WebpPlugin.rewrite_html_images(page)
end

Jekyll::Hooks.register :site, :post_write do |_site|
  AcademyTheme::WebpPlugin.write_webp_files!
end
