# Security Policy

We take the security of **Academy** (`BanaBirSebepVer/Academy`) and **academy-core** (`BanaBirSebepVer/academy-core`) seriously.

---

## 1. Supported Versions

Security fixes are released on the `main` branch of `academy-core` for the current `0.x` / `1.x` gem line. Keep your site up to date by rebuilding or updating your bundle.

---

## 2. Reporting a Security Issue

**Please do not post security bugs in public GitHub issues or pull requests.**

Report vulnerabilities privately using one of these options:

1. **GitHub Security Advisories (Preferred):**
   - Open the [Security Advisories](https://github.com/BanaBirSebepVer/academy-core/security/advisories) page.
   - Click **"Report a vulnerability"** and submit the details privately.
2. **Email:**
   - Send details to **security@banabirsebepver.org**.

### What to Include
- A short description of the problem and its impact.
- Steps or sample input needed to reproduce it.
- Ruby, Jekyll, and browser details (if relevant).

---

## 3. What to Expect

- We aim to acknowledge reports within **48 hours**.
- We will verify the issue, prepare a fix privately, and publish an update with credit to you (unless you prefer to stay anonymous).

---

## 4. Good Practices for Site Owners

- Keep GitHub Actions workflows and gem dependencies updated.
- Never store passwords, API keys, or private tokens inside `_config.yml` or `_data/person.yml`.
- Serve your site over HTTPS.
