/**
 * Community Open Analytics & Directory Registration Module
 * (academy.banabirsebepver.com)
 */

function computeSignature(str) {
  let hash = 0;
  for (let i = 0; i < str.length; i++) {
    hash = ((hash << 5) - hash) + str.charCodeAt(i);
    hash |= 0;
  }
  return 'build_sig_v2_' + Math.abs(hash);
}

function normalizeSiteUrlJs(rawUrl, hostHint) {
  let url = (rawUrl || '').trim();
  const host = (hostHint || window.location.hostname || '').toLowerCase();
  if (!url) return host ? ('https://' + host) : '';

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

function normalizeAvatarUrlJs(rawAvatar, cleanSiteUrl) {
  let avatar = (rawAvatar || '').trim();
  const siteUrl = normalizeSiteUrlJs(cleanSiteUrl);
  if (!avatar) return siteUrl ? (siteUrl + '/assets/images/default-avatar.svg') : '';
  if (avatar.startsWith('data:image/')) return avatar;

  avatar = avatar.replace(/^(https?):\/+([^/])/i, '$1://$2');

  if (/^https?:\/\//i.test(avatar)) {
    try {
      const u = new URL(avatar);
      // Rewrite template demo origin if running on a forked adopter domain
      const curHost = window.location.hostname.toLowerCase();
      if (u.hostname.toLowerCase().includes('banabirsebepver.github.io') && !curHost.includes('banabirsebepver')) {
        const assetIdx = u.pathname.indexOf('/assets/');
        if (assetIdx !== -1 && siteUrl) {
          return siteUrl + u.pathname.slice(assetIdx);
        }
      }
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
  if (siteUrl) {
    try {
      const su = new URL(siteUrl);
      if (su.pathname && su.pathname !== '/' && rel.startsWith(su.pathname + '/')) {
        return su.origin + rel;
      }
    } catch (e) {}
    return siteUrl.replace(/\/+$/, '') + rel;
  }
  return rel;
}

export default function initAnalytics() {
  const meta = document.querySelector('meta[name="academy-analytics"]');
  if (!meta) return;

  const hostname = window.location.hostname;
  if (
    hostname === 'localhost' ||
    hostname === '127.0.0.1' ||
    hostname.endsWith('.local') ||
    hostname === ''
  ) {
    return;
  }

  const endpoint = meta.getAttribute('data-endpoint') || 'https://academy.banabirsebepver.com';
  const trackerPath = meta.getAttribute('data-tracker') || '/api/event.php';
  const registerPath = meta.getAttribute('data-register') || '/api/register.php';
  const metaBaseurl = (meta.getAttribute('data-baseurl') || '').trim();
  const metaSiteUrl = (meta.getAttribute('data-site-url') || '').trim();
  const metaDefaultAvatar = (meta.getAttribute('data-default-avatar') || '').trim();
  const metaBuildId = (meta.getAttribute('data-build-id') || '').trim();
  const metaBuildDate = (meta.getAttribute('data-build-date') || '').trim();

  let detectedSubpath = '';
  if (metaBaseurl) {
    detectedSubpath = metaBaseurl.replace(/^\/+|\/+$/g, '');
    if (detectedSubpath.toLowerCase() === hostname.toLowerCase()) {
      detectedSubpath = '';
    }
  } else if (hostname.endsWith('.github.io')) {
    const parts = window.location.pathname.split('/').filter(Boolean);
    const reserved = ['tr', 'en', 'de', 'fr', 'es', 'yazilar', 'dersler', 'yayinlar', 'projeler', 'iletisim', 'istatistik', 'ag', 'akademik', 'lessons', 'posts', 'publications', 'projects', 'contact', 'stats', 'network', 'academic'];
    if (parts.length > 0 && !reserved.includes(parts[0].toLowerCase()) && !parts[0].includes('.')) {
      detectedSubpath = parts[0];
    }
  }

  let canonicalSiteUrl = normalizeSiteUrlJs(metaSiteUrl, hostname);
  if (!canonicalSiteUrl || !canonicalSiteUrl.toLowerCase().includes(hostname.toLowerCase())) {
    canonicalSiteUrl = normalizeSiteUrlJs(
      window.location.origin + (detectedSubpath ? '/' + detectedSubpath : ''),
      hostname
    );
  }

  const siteKey = hostname + (detectedSubpath ? '_' + detectedSubpath : '');
  const storageKey = 'academy_build_' + siteKey;

  const regScript = document.getElementById('academy-registration-data');
  const rawContent = regScript ? regScript.textContent.trim() : '';
  const currentSig = rawContent ? computeSignature(rawContent + '|' + canonicalSiteUrl) : ('fallback_' + siteKey + '_' + (metaBuildId || 'v1'));
  const isUpToDate = Boolean(localStorage.getItem(storageKey) === currentSig);

  const payload = {
    hostname: hostname,
    site_url: canonicalSiteUrl,
    path: (window.location.pathname + window.location.search).replace(/\/{2,}/g, '/'),
    referrer: document.referrer || '',
    title: document.title || '',
    timestamp: new Date().toISOString()
  };

  let profile = null;
  let indexData = null;
  let buildId = metaBuildId;
  let buildTime = metaBuildDate || '';

  if (rawContent) {
    try {
      const parsed = JSON.parse(rawContent);
      profile = parsed.profile || {};
      indexData = parsed.index_data || {};
      buildId = parsed.build_id || metaBuildId;
      buildTime = parsed.build_time || metaBuildDate;
    } catch (e) {
      console.warn('[Academy Analytics] Could not parse registration JSON', e);
    }
  }

  if (!profile || !profile.author) {
    profile = {
      author: document.querySelector('meta[name="author"]')?.getAttribute('content') || document.title,
      title: document.title,
      site_url: canonicalSiteUrl,
      avatar: normalizeAvatarUrlJs(metaDefaultAvatar || '/assets/images/default-avatar.svg', canonicalSiteUrl)
    };
  } else {
    profile.site_url = canonicalSiteUrl;
    profile.avatar = normalizeAvatarUrlJs(profile.avatar || metaDefaultAvatar || '/assets/images/default-avatar.svg', canonicalSiteUrl);
  }

  function sendFullRegistration() {
    const regUrl = endpoint + registerPath;
    const regPayload = {
      hostname: hostname,
      site_url: canonicalSiteUrl,
      build_id: buildId,
      build_time: buildTime,
      registered_at: new Date().toISOString(),
      profile: profile,
      index_data: indexData || {}
    };

    if (window.fetch) {
      fetch(regUrl, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(regPayload),
        keepalive: true
      }).then(function(res) {
        if (res.ok) {
          localStorage.setItem(storageKey, currentSig);
        }
      }).catch(function(err) {
        console.warn('[Academy Analytics] Register request failed:', err);
      });
    }
  }

  if (!isUpToDate) {
    payload.profile = profile;
    payload.index_data = indexData || {};
    payload.build_id = buildId;
    payload.build_time = buildTime;
    payload.needs_registration = true;
  }

  const trackerUrl = endpoint + trackerPath;
  if (window.fetch) {
    fetch(trackerUrl, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
      keepalive: true
    }).then(function(res) {
      if (res.ok) {
        return res.json().catch(function() { return {}; });
      }
      return {};
    }).then(function(data) {
      if (data && data.needs_profile) {
        localStorage.removeItem(storageKey);
        sendFullRegistration();
      } else if (payload.needs_registration) {
        localStorage.setItem(storageKey, currentSig);
      }
    }).catch(function(err) {
      console.warn('[Academy Analytics] Event tracking failed:', err);
    });
  } else if (navigator.sendBeacon) {
    try {
      const blob = new Blob([JSON.stringify(payload)], { type: 'application/json' });
      if (navigator.sendBeacon(trackerUrl, blob) && payload.needs_registration) {
        localStorage.setItem(storageKey, currentSig);
      }
    } catch (e) {}
  }

  if (!isUpToDate) {
    sendFullRegistration();
  }
}

if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', initAnalytics);
} else {
  initAnalytics();
}

export default initAnalytics;
