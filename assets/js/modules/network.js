/**
 * Academic Network Live Directory, URL Normalizer & GitHub Engine Version Checker
 * - Client Starter Repo : https://github.com/BanaBirSebepVer/Academy
 * - Core Engine Repo    : https://github.com/BanaBirSebepVer/academy-core
 */

const CACHE_KEY = 'academy_network_cache_v3';
const CACHE_TTL_MS = 5 * 60 * 1000;
const INLINE_AVATAR_SVG = "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 128 128'%3E%3Crect width='128' height='128' rx='64' fill='%23e2e8f0'/%3E%3Ccircle cx='64' cy='48' r='22' fill='%2394a3b8'/%3E%3Cpath d='M24 114c6-22 23-34 40-34s34 12 40 34' fill='%2394a3b8'/%3E%3C/svg%3E";

function cleanNetworkSiteUrl(rawUrl) {
  let url = (rawUrl || '').trim();
  if (!url || url === '#') return '#';

  url = url.replace(/^(https?):\/+([^/])/i, '$1://$2');
  if (!/^https?:\/\//i.test(url)) {
    url = 'https://' + url.replace(/^\/+/, '');
  }

  try {
    const u = new URL(url);
    const segments = u.pathname.split('/').filter(Boolean);
    while (segments.length > 0 && segments[0].toLowerCase() === u.hostname.toLowerCase()) {
      segments.shift();
    }
    const deduped = [];
    for (let i = 0; i < segments.length; i++) {
      if (deduped.length === 0 || deduped[deduped.length - 1].toLowerCase() !== segments[i].toLowerCase()) {
        deduped.push(segments[i]);
      }
    }
    return u.origin + (deduped.length ? '/' + deduped.join('/') : '');
  } catch (e) {
    return url.replace(/\/+$/, '');
  }
}

function cleanNetworkAvatarUrl(rawAvatar, cleanSiteUrl, defaultAvatar) {
  let avatar = (rawAvatar || '').trim();
  if (!avatar || avatar === '/assets/images/default-avatar.svg') {
    return defaultAvatar || INLINE_AVATAR_SVG;
  }
  if (avatar.startsWith('data:image/')) return avatar;

  avatar = avatar.replace(/^(https?):\/+([^/])/i, '$1://$2');

  if (/^https?:\/\//i.test(avatar)) {
    try {
      const u = new URL(avatar);
      const segments = u.pathname.split('/').filter(Boolean);
      while (segments.length > 0 && segments[0].toLowerCase() === u.hostname.toLowerCase()) {
        segments.shift();
      }
      const deduped = [];
      for (let i = 0; i < segments.length; i++) {
        if (
          deduped.length > 0 &&
          deduped[deduped.length - 1].toLowerCase() === segments[i].toLowerCase() &&
          segments[i].toLowerCase() !== 'images'
        ) {
          continue;
        }
        deduped.push(segments[i]);
      }
      return u.origin + '/' + deduped.join('/') + u.search;
    } catch (e) {
      return avatar;
    }
  }

  const rel = '/' + avatar.replace(/^\/+/, '').replace(/\/+/g, '/');
  if (cleanSiteUrl && cleanSiteUrl !== '#') {
    return cleanSiteUrl.replace(/\/+$/, '') + rel;
  }
  return defaultAvatar || INLINE_AVATAR_SVG;
}

export default function initNetwork() {
  const networkContainer = document.querySelector('.network-page');
  if (!networkContainer) return;

  const endpoint = networkContainer.getAttribute('data-endpoint') || 'https://academy.banabirsebepver.com/api/network.php';
  const defaultAvatar = networkContainer.getAttribute('data-default-avatar') || INLINE_AVATAR_SVG;
  const gridEl = document.getElementById('networkGrid');
  const loadingEl = document.getElementById('networkLoading');
  const searchInput = document.getElementById('networkSearchInput');
  const selectCountry = document.getElementById('networkFilterCountry');
  const selectInstitution = document.getElementById('networkFilterInstitution');
  const selectField = document.getElementById('networkFilterField');
  const selectKeyword = document.getElementById('networkFilterKeyword');
  const resetBtns = document.querySelectorAll('.network-reset-btn');
  const currentCountEl = document.getElementById('networkCurrentCount');
  const totalCountEl = document.getElementById('networkTotalCount');
  const noResultsEl = document.getElementById('networkNoResults');

  function getCachedMembers() {
    try {
      const raw = sessionStorage.getItem(CACHE_KEY);
      if (!raw) return null;
      const data = JSON.parse(raw);
      if (Date.now() - data.timestamp < CACHE_TTL_MS && Array.isArray(data.members)) {
        return data.members;
      }
    } catch (e) {}
    return null;
  }

  function setCachedMembers(members) {
    try {
      sessionStorage.setItem(CACHE_KEY, JSON.stringify({
        timestamp: Date.now(),
        members: members
      }));
    } catch (e) {}
  }

  function escapeHtml(str) {
    if (!str) return '';
    return String(str)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#039;');
  }

  function normalizeKeywords(kws) {
    if (!kws) return [];
    if (Array.isArray(kws)) return kws.map(k => String(k).trim()).filter(Boolean);
    if (typeof kws === 'string') {
      try {
        const parsed = JSON.parse(kws);
        if (Array.isArray(parsed)) return parsed.map(k => String(k).trim()).filter(Boolean);
      } catch (e) {}
      return kws.split(',').map(k => k.trim()).filter(Boolean);
    }
    return [];
  }

  function renderMembers(members) {
    if (loadingEl) {
      loadingEl.style.display = 'none';
    }

    if (!Array.isArray(members) || members.length === 0) {
      if (gridEl) gridEl.innerHTML = '';
      if (currentCountEl) currentCountEl.textContent = '0';
      if (totalCountEl) totalCountEl.textContent = '0';
      if (noResultsEl) noResultsEl.style.display = 'block';
      return;
    }

    let html = '';

    members.forEach(item => {
      const name = item.name || item.author || item.title || item.institution || 'Scholar';
      const inst = item.institution || '';
      const faculty = item.faculty || item.department || '';
      const fields = item.fields || '';
      const country = item.country || '';
      const url = cleanNetworkSiteUrl(item.site_url || item.url || '#');
      const avatar = cleanNetworkAvatarUrl(item.avatar, url, defaultAvatar);
      const webpAlt = /\.(jpe?g|png)(\?.*)?$/i.test(avatar) ? avatar.replace(/\.(jpe?g|png)(\?.*)?$/i, '.webp$2') : '';
      const keywords = normalizeKeywords(item.keywords);
      const keywordsJoined = keywords.join(', ');

      const searchHaystack = [
        name,
        inst,
        faculty,
        fields,
        keywordsJoined,
        country,
        url.replace(/^https?:\/\//, '')
      ].join(' ').toLowerCase();

      html += `
        <div class="col-md-4 col-sm-6 col-xs-12 network-card-col"
             data-country="${escapeHtml(country.toLowerCase())}"
             data-country-raw="${escapeHtml(country)}"
             data-institution="${escapeHtml(inst.toLowerCase())}"
             data-institution-raw="${escapeHtml(inst)}"
             data-fields="${escapeHtml(fields.toLowerCase())}"
             data-fields-raw="${escapeHtml(fields)}"
             data-keywords="${escapeHtml(keywords.join(',').toLowerCase())}"
             data-keywords-raw="${escapeHtml(keywordsJoined)}"
             data-search="${escapeHtml(searchHaystack)}">
          <a href="${escapeHtml(url)}" target="_blank" rel="noopener noreferrer" class="network-compact-card" itemscope itemtype="https://schema.org/Person">
            <div class="network-compact-avatar">
              <img src="${escapeHtml(avatar)}"
                   data-webp="${escapeHtml(webpAlt)}"
                   data-default="${escapeHtml(defaultAvatar)}"
                   onerror="if(this.dataset.webp){var w=this.dataset.webp;this.dataset.webp='';this.src=w;}else if(this.dataset.default&&this.src!==this.dataset.default){var d=this.dataset.default;this.dataset.default='';this.src=d;}else{this.onerror=null;this.src='${INLINE_AVATAR_SVG}';}"
                   alt="${escapeHtml(name)}" itemprop="image">
            </div>
            <div class="network-compact-info">
              <h4 class="network-compact-name" itemprop="name">${escapeHtml(name)}</h4>
              <p class="network-compact-inst" itemprop="worksFor">${escapeHtml(inst)}</p>
            </div>
            <div class="network-hidden-seo">
              ${faculty ? `<span itemprop="department">${escapeHtml(faculty)}</span>` : ''}
              ${fields ? `<span itemprop="knowsAbout">${escapeHtml(fields)}</span>` : ''}
              ${country ? `<span itemprop="addressCountry">${escapeHtml(country)}</span>` : ''}
              ${keywordsJoined ? `<span itemprop="keywords">${escapeHtml(keywordsJoined)}</span>` : ''}
              <link itemprop="url" href="${escapeHtml(url)}">
            </div>
          </a>
        </div>
      `;
    });

    if (gridEl) {
      gridEl.innerHTML = html;
    }

    setupFiltering();
  }

  function setupFiltering() {
    const cards = Array.from(document.querySelectorAll('.network-card-col'));

    if (totalCountEl) totalCountEl.textContent = cards.length;
    if (currentCountEl) currentCountEl.textContent = cards.length;

    const countries = new Set();
    const institutions = new Set();
    const fields = new Set();
    const keywords = new Set();

    cards.forEach(card => {
      const c = card.getAttribute('data-country-raw');
      const i = card.getAttribute('data-institution-raw');
      const f = card.getAttribute('data-fields-raw');
      const k = card.getAttribute('data-keywords-raw');

      if (c && c.trim()) countries.add(c.trim());
      if (i && i.trim()) institutions.add(i.trim());
      if (f && f.trim()) fields.add(f.trim());
      if (k && k.trim()) {
        k.split(',').forEach(item => {
          const trimmed = item.trim();
          if (trimmed) keywords.add(trimmed);
        });
      }
    });

    function populateSelect(selectEl, setValues) {
      if (!selectEl) return;
      const firstOpt = selectEl.options[0];
      const defaultText = firstOpt ? firstOpt.textContent : 'All';
      selectEl.innerHTML = '';
      const def = document.createElement('option');
      def.value = 'all';
      def.textContent = defaultText;
      selectEl.appendChild(def);

      Array.from(setValues).sort((a, b) => a.localeCompare(b, undefined, { sensitivity: 'base' })).forEach(val => {
        const opt = document.createElement('option');
        opt.value = val.toLowerCase().trim();
        opt.textContent = val.trim();
        selectEl.appendChild(opt);
      });
    }

    populateSelect(selectCountry, countries);
    populateSelect(selectInstitution, institutions);
    populateSelect(selectField, fields);
    populateSelect(selectKeyword, keywords);

    function applyFilter() {
      const query = (searchInput ? searchInput.value : '').toLowerCase().trim();
      const selCountry = selectCountry ? selectCountry.value.toLowerCase().trim() : 'all';
      const selInst = selectInstitution ? selectInstitution.value.toLowerCase().trim() : 'all';
      const selField = selectField ? selectField.value.toLowerCase().trim() : 'all';
      const selKeyword = selectKeyword ? selectKeyword.value.toLowerCase().trim() : 'all';

      [selectCountry, selectInstitution, selectField, selectKeyword].forEach(sel => {
        if (sel) {
          if (sel.value !== 'all') {
            sel.classList.add('is-active');
          } else {
            sel.classList.remove('is-active');
          }
        }
      });

      let visible = 0;
      cards.forEach(card => {
        const cardCountry = (card.getAttribute('data-country') || '').trim();
        const cardInst = (card.getAttribute('data-institution') || '').trim();
        const cardField = (card.getAttribute('data-fields') || '').trim();
        const cardKeywords = (card.getAttribute('data-keywords') || '').split(',').map(x => x.trim());
        const cardSearch = (card.getAttribute('data-search') || '');

        const matchesCountry = selCountry === 'all' || cardCountry === selCountry;
        const matchesInst = selInst === 'all' || cardInst === selInst;
        const matchesField = selField === 'all' || cardField === selField;
        const matchesKeyword = selKeyword === 'all' || cardKeywords.includes(selKeyword);
        const matchesQuery = !query || cardSearch.includes(query);

        if (matchesCountry && matchesInst && matchesField && matchesKeyword && matchesQuery) {
          card.style.display = '';
          visible++;
        } else {
          card.style.display = 'none';
        }
      });

      if (currentCountEl) currentCountEl.textContent = visible;
      if (noResultsEl) noResultsEl.style.display = visible === 0 ? 'block' : 'none';
    }

    function resetAll(e) {
      if (e && e.preventDefault) e.preventDefault();
      if (searchInput) searchInput.value = '';
      if (selectCountry) selectCountry.value = 'all';
      if (selectInstitution) selectInstitution.value = 'all';
      if (selectField) selectField.value = 'all';
      if (selectKeyword) selectKeyword.value = 'all';
      applyFilter();
      if (searchInput) searchInput.focus();
    }

    if (searchInput) searchInput.addEventListener('input', applyFilter);
    if (selectCountry) selectCountry.addEventListener('change', applyFilter);
    if (selectInstitution) selectInstitution.addEventListener('change', applyFilter);
    if (selectField) selectField.addEventListener('change', applyFilter);
    if (selectKeyword) selectKeyword.addEventListener('change', applyFilter);
    resetBtns.forEach(btn => btn.addEventListener('click', resetAll));

    applyFilter();
  }

  // Dynamically resolves `academy-core` version directly from GitHub (`BanaBirSebepVer/academy-core`)
  function checkEngineVersion() {
    const card = document.getElementById('versionStatusCard');
    if (!card || card.getAttribute('data-version-checked') === 'true') return;
    card.setAttribute('data-version-checked', 'true');

    const localVer = card.getAttribute('data-local-version') || 'v0.1.1';
    const localDateStr = card.getAttribute('data-local-date') || '';
    const coreRepo = card.getAttribute('data-core-repo') || 'BanaBirSebepVer/academy-core';
    const repoUrl = card.getAttribute('data-core-repo-url') || ('https://github.com/' + coreRepo);

    const msgPillUptodate = card.getAttribute('data-msg-pill-uptodate') || 'Up to date';
    const msgPillUpdate   = card.getAttribute('data-msg-pill-update') || 'Update';
    const msgPillCritical = card.getAttribute('data-msg-pill-critical') || 'Critical';
    const msgUptodate     = card.getAttribute('data-msg-uptodate') || 'Up to date';
    const msgNewRelease   = card.getAttribute('data-msg-new-release') || 'New release: %s';
    const msgPatch        = card.getAttribute('data-msg-patch-available') || 'New build available';
    const msgCritical     = card.getAttribute('data-msg-critical') || 'Critical: %s';

    const pill = document.getElementById('versionStatusPill');
    const statusText = document.getElementById('versionStatusText');
    const badgeEl = document.getElementById('versionBadgeVal');
    const dateEl = document.getElementById('versionDateVal');

    function parseSemVer(v) {
      return (v || '').replace(/^v/i, '').split('.').map(n => parseInt(n, 10) || 0);
    }

    function compareSemVer(v1, v2) {
      const p1 = parseSemVer(v1);
      const p2 = parseSemVer(v2);
      const len = Math.max(p1.length, p2.length);
      for (let i = 0; i < len; i++) {
        const n1 = p1[i] || 0;
        const n2 = p2[i] || 0;
        if (n1 > n2) return 1;
        if (n1 < n2) return -1;
      }
      return 0;
    }

    function parseDateMs(d) {
      if (!d) return 0;
      const ms = Date.parse(d);
      if (!isNaN(ms)) return ms;
      const m = d.match(/(\d{4})-(\d{2})-(\d{2})/);
      if (m) return new Date(m[1], m[2] - 1, m[3]).getTime();
      return 0;
    }

    function setStatus(type, pillLabel, textHtml) {
      card.classList.remove('version-status-ok', 'version-status-warn', 'version-status-danger');
      card.classList.add('version-status-' + type);
      if (pill) pill.textContent = pillLabel;
      if (statusText) statusText.innerHTML = textHtml;
    }

    async function fetchGithubCoreVersion() {
      const apiBase = 'https://api.github.com/repos/' + coreRepo;
      const opts = { headers: { 'Accept': 'application/vnd.github+json' } };

      // 1. Latest GitHub Release
      try {
        const relRes = await fetch(apiBase + '/releases/latest', opts);
        if (relRes.ok) {
          const rel = await relRes.json();
          if (rel && rel.tag_name) {
            return { tag: rel.tag_name, date: rel.published_at || '' };
          }
        }
      } catch (e) {}

      // 2. Latest Git Tag + Commit Timestamp
      let latestTag = '';
      try {
        const tagRes = await fetch(apiBase + '/tags?per_page=1', opts);
        if (tagRes.ok) {
          const tags = await tagRes.json();
          if (Array.isArray(tags) && tags.length > 0 && tags[0].name) {
            latestTag = tags[0].name;
          }
        }
      } catch (e) {}

      try {
        const comRes = await fetch(apiBase + '/commits/main', opts);
        if (comRes.ok) {
          const com = await comRes.json();
          const cDate = (com && com.commit && com.commit.committer && com.commit.committer.date) || '';
          const cSha = (com && com.sha) ? com.sha.slice(0, 7) : '';
          return { tag: latestTag || cSha, date: cDate };
        }
      } catch (e) {}

      return latestTag ? { tag: latestTag, date: '' } : null;
    }

    fetchGithubCoreVersion()
      .then(upstream => {
        if (!upstream || !upstream.tag) return;

        const upstreamVer = upstream.tag;
        const upstreamDateStr = upstream.date || '';

        if (badgeEl && (!localVer || localVer === 'theme')) {
          badgeEl.textContent = upstreamVer;
        }
        if (dateEl && (!localDateStr || localDateStr === '-') && upstreamDateStr) {
          dateEl.textContent = upstreamDateStr.slice(0, 10);
        }

        const isSemverTag = /^\s*v?\d+(\.\d+)+/i.test(upstreamVer) && /^\s*v?\d+(\.\d+)+/i.test(localVer);
        const vDiff = isSemverTag ? compareSemVer(upstreamVer, localVer) : 0;
        const localDate = parseDateMs(localDateStr);
        const upstreamDate = parseDateMs(upstreamDateStr);

        if (vDiff > 0) {
          const pUp = parseSemVer(upstreamVer);
          const pLoc = parseSemVer(localVer);
          if ((pUp[0] || 0) > (pLoc[0] || 0)) {
            const text = msgCritical.replace('%s', upstreamVer);
            setStatus('danger', msgPillCritical, `<svg class="icon" aria-hidden="true"><use href="#icon-exclamation-circle"></use></svg> <a href="${repoUrl}/releases" target="_blank" rel="noopener noreferrer" style="color: inherit; text-decoration: underline;">${escapeHtml(text)}</a>`);
          } else {
            const text = msgNewRelease.replace('%s', upstreamVer);
            setStatus('warn', msgPillUpdate, `<svg class="icon" aria-hidden="true"><use href="#icon-arrow-circle-up"></use></svg> <a href="${repoUrl}/releases" target="_blank" rel="noopener noreferrer" style="color: inherit; text-decoration: underline;">${escapeHtml(text)}</a>`);
          }
        } else if (vDiff === 0 && localDate > 0 && upstreamDate > (localDate + (3600 * 1000))) {
          setStatus('warn', msgPillUpdate, `<svg class="icon" aria-hidden="true"><use href="#icon-arrow-circle-up"></use></svg> <a href="${repoUrl}" target="_blank" rel="noopener noreferrer" style="color: inherit; text-decoration: underline;">${escapeHtml(msgPatch)}</a>`);
        } else {
          if (badgeEl && isSemverTag && vDiff === 0) {
            badgeEl.textContent = upstreamVer;
          }
          setStatus('ok', msgPillUptodate, `<svg class="icon" aria-hidden="true"><use href="#icon-check-circle"></use></svg> <span>${escapeHtml(msgUptodate)}</span>`);
        }
      })
      .catch(err => {
        console.warn('[Academy Version] Could not query GitHub repo version:', err);
      });
  }

  checkEngineVersion();

  const cached = getCachedMembers();
  if (cached) {
    renderMembers(cached);
  }

  fetch(endpoint, {
    method: 'GET',
    headers: { 'Accept': 'application/json' }
  })
    .then(res => {
      if (!res.ok) throw new Error('Network API HTTP ' + res.status);
      return res.json();
    })
    .then(data => {
      const list = Array.isArray(data) ? data : (data.sites || data.members || []);
      setCachedMembers(list);
      renderMembers(list);
    })
    .catch(err => {
      console.warn('[Academy Network] Failed to load from central database API:', err);
      if (!cached) {
        if (loadingEl) loadingEl.style.display = 'none';
        if (noResultsEl) noResultsEl.style.display = 'block';
      }
    });
}

if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', initNetwork);
} else {
  initNetwork();
}

export default initNetwork;
