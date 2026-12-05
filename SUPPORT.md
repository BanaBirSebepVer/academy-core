# Support & Troubleshooting

Need help using **Academy** or **academy-theme**? Check the quick fixes below first.

---

## 1. Documentation Links

- [README.md](README.md) — Overview and quick setup
- [TUTORIAL.md](TUTORIAL.md) — Step-by-step guide for academicians
- [ARCHITECTURE.md](ARCHITECTURE.md) — How the theme and starter repo fit together
- [CONTRIBUTING.md](CONTRIBUTING.md) — How to submit fixes and improvements
- [SECURITY.md](SECURITY.md) — How to report security issues privately

---

## 2. Common Problems & Fixes

### GitHub Pages fails with `The academy-theme theme could not be found`
- Make sure `.nojekyll` exists at the root of your site repository.
- In GitHub **Settings → Pages → Build and deployment → Source**, choose **GitHub Actions** (or **Deploy from a branch → `gh-pages`**).

### Bundler complains about `x86_64-linux` vs `x86_64-darwin` in `Gemfile.lock`
- Do not commit a macOS-only `Gemfile.lock` to your repository, or run:
  ```bash
  bundle lock --add-platform x86_64-linux
  ```

### Local permission error when running `bundle install`
Install gems locally inside the project folder:
```bash
bundle config set --local path 'vendor/bundle'
bundle install
```

### UTF-8 character errors on build
Set your terminal encoding to UTF-8:
```bash
export LANG=en_US.UTF-8
export LC_ALL=en_US.UTF-8
bundle exec jekyll build
```

### Port 4000 is already in use
Run the local server on another port:
```bash
./serve.sh --port 4001
```

### ORCID publications are not syncing
1. Check that your ORCID ID is set in `_data/person.yml` under `socials.orcid`.
2. Make sure your works on [ORCID.org](https://orcid.org) are set to **Everyone** (public visibility).
3. Test locally with:
   ```bash
   bundle exec academy-sync --dry-run
   ```

### Front-matter or course errors
Validate all Markdown files locally:
```bash
bundle exec academy-verify --skip-network
```

---

## 3. Asking Questions & Reporting Bugs

- **Questions & ideas:** Open a topic in [GitHub Discussions](https://github.com/BanaBirSebepVer/academy-core/discussions).
- **Bug reports:** Check [existing issues](https://github.com/BanaBirSebepVer/academy-core/issues) first. If it is new, open an issue with:
  1. Your Ruby and Jekyll versions (`ruby -v`, `bundle exec jekyll -v`).
  2. The full error output (`bundle exec jekyll build --trace`).
  3. Steps to reproduce the problem.
