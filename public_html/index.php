<?php
/**
 * Public Analytics & Academic Directory Dashboard
 * Location: public_html/index.php
 * -------------------------------------------------------------
 * 100% public, cookie-free, open-source dashboard.
 * Embeddable inside stats.md via iframe or viewable standalone.
 */

require_once __DIR__ . '/config.php';

$totalViews = 0;
$views30d = 0;
$totalSites = 0;
$totalCountries = 0;
$sites = [];
$recentViews = [];

try {
    $pdo = getDbConnection();

    // Summary statistics
    $totalViews = (int)$pdo->query("SELECT COUNT(*) FROM academy_pageviews")->fetchColumn();
    $views30d   = (int)$pdo->query("SELECT COUNT(*) FROM academy_pageviews WHERE viewed_at >= NOW() - INTERVAL 30 DAY")->fetchColumn();
    $totalSites = (int)$pdo->query("SELECT COUNT(*) FROM academy_sites WHERE is_verified = 1")->fetchColumn();
    $totalCountries = (int)$pdo->query("SELECT COUNT(DISTINCT country) FROM academy_sites WHERE is_verified = 1 AND country IS NOT NULL AND country != ''")->fetchColumn();

    // Registered academic directory sites
    $sitesStmt = $pdo->query("SELECT id, author, title, institution, faculty, department, country, fields, avatar, site_url, registered_at, updated_at 
                              FROM academy_sites 
                              WHERE is_verified = 1 
                              ORDER BY updated_at DESC, id DESC 
                              LIMIT 50");
    $sites = $sitesStmt->fetchAll();

    // Recent anonymized pageviews
    $viewsStmt = $pdo->query("SELECT p.hostname, p.path, p.title, p.viewed_at, s.site_url 
                              FROM academy_pageviews p 
                              LEFT JOIN academy_sites s ON p.site_id = s.id 
                              ORDER BY p.id DESC 
                              LIMIT 15");
    $recentViews = $viewsStmt->fetchAll();
} catch (Exception $e) {
    // Graceful error display if DB is unreachable
    $dbError = $e->getMessage();
}
?>
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Academy Community Hub — Open Analytics & Directory</title>
  <style>
    :root {
      --primary: #2563eb;
      --primary-hover: #1d4ed8;
      --bg: #f8fafc;
      --card-bg: #ffffff;
      --border: #e2e8f0;
      --text: #0f172a;
      --text-muted: #64748b;
      --radius: 10px;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
      background: var(--bg);
      color: var(--text);
      line-height: 1.5;
      padding: 24px 16px;
    }
    .container { max-width: 1200px; margin: 0 auto; }
    header {
      background: var(--card-bg);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 24px;
      margin-bottom: 24px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 16px;
    }
    .header-title h1 { font-size: 24px; font-weight: 700; color: var(--text); }
    .header-title p { font-size: 14px; color: var(--text-muted); margin-top: 4px; }
    .header-badge {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      background: #eff6ff;
      color: var(--primary);
      padding: 6px 14px;
      border-radius: 9999px;
      font-size: 13px;
      font-weight: 600;
      border: 1px solid #bfdbfe;
    }
    .stats-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
      gap: 16px;
      margin-bottom: 28px;
    }
    .stat-card {
      background: var(--card-bg);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 20px;
      display: flex;
      flex-direction: column;
    }
    .stat-label { font-size: 13px; font-weight: 600; text-transform: uppercase; letter-spacing: 0.05em; color: var(--text-muted); }
    .stat-value { font-size: 32px; font-weight: 800; color: var(--text); margin-top: 8px; }
    .stat-sub { font-size: 12px; color: var(--text-muted); margin-top: 4px; }

    .section-card {
      background: var(--card-bg);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 24px;
      margin-bottom: 28px;
    }
    .section-title { font-size: 18px; font-weight: 700; margin-bottom: 16px; display: flex; justify-content: space-between; align-items: center; }

    .sites-grid {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
      gap: 16px;
    }
    .site-card {
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 16px;
      display: flex;
      gap: 14px;
      align-items: center;
      text-decoration: none;
      color: inherit;
      background: #fff;
      transition: all 0.15s ease;
    }
    .site-card:hover {
      border-color: var(--primary);
      box-shadow: 0 4px 12px rgba(37, 99, 235, 0.08);
      transform: translateY(-1px);
    }
    .site-avatar {
      width: 52px;
      height: 52px;
      border-radius: 50%;
      object-fit: cover;
      background: #e2e8f0;
      flex-shrink: 0;
      border: 1px solid var(--border);
    }
    .site-info { overflow: hidden; }
    .site-name { font-size: 15px; font-weight: 700; color: var(--text); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
    .site-inst { font-size: 13px; color: var(--text-muted); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
    .site-meta { font-size: 11px; color: #94a3b8; margin-top: 4px; display: flex; gap: 8px; }

    table { width: 100%; border-collapse: collapse; font-size: 13px; }
    th { text-align: left; padding: 10px 12px; color: var(--text-muted); font-size: 12px; text-transform: uppercase; border-bottom: 1px solid var(--border); }
    td { padding: 10px 12px; border-bottom: 1px solid var(--border); }
    tr:last-child td { border-bottom: none; }
    .badge { display: inline-block; padding: 3px 8px; border-radius: 4px; font-size: 11px; font-weight: 600; background: #e0e7ff; color: #3730a3; }
    footer { text-align: center; font-size: 13px; color: var(--text-muted); margin-top: 40px; padding: 16px; }
    footer a { color: var(--primary); text-decoration: none; }
    footer a:hover { text-decoration: underline; }
  </style>
</head>
<body>
  <div class="container">
    <header>
      <div class="header-title">
        <h1>Academy Community Hub</h1>
        <p>Open Analytics & Scholar Directory Platform</p>
      </div>
      <div class="header-badge">
        <span>● Live Community Directory</span>
      </div>
    </header>

    <!-- Top Key Metrics -->
    <div class="stats-grid">
      <div class="stat-card">
        <span class="stat-label">Total Pageviews</span>
        <span class="stat-value"><?= number_format($totalViews) ?></span>
        <span class="stat-sub">Across all registered sites</span>
      </div>
      <div class="stat-card">
        <span class="stat-label">30-Day Views</span>
        <span class="stat-value"><?= number_format($views30d) ?></span>
        <span class="stat-sub">Active traffic in last 30 days</span>
      </div>
      <div class="stat-card">
        <span class="stat-label">Scholars & Sites</span>
        <span class="stat-value"><?= number_format($totalSites) ?></span>
        <span class="stat-sub">Powered by Academy Engine</span>
      </div>
      <div class="stat-card">
        <span class="stat-label">Countries</span>
        <span class="stat-value"><?= number_format($totalCountries) ?></span>
        <span class="stat-sub">Global academic presence</span>
      </div>
    </div>

    <!-- Academic Network Directory Showcase -->
    <div class="section-card">
      <div class="section-title">
        <span>Active Academic Sites & Directory</span>
        <span style="font-size: 13px; font-weight: 500; color: var(--text-muted);"><?= count($sites) ?> scholars listed</span>
      </div>
      <div class="sites-grid">
        <?php if (empty($sites)): ?>
          <p style="color: var(--text-muted); padding: 20px 0;">No sites registered yet. Once an Academy site is deployed, it appears here automatically.</p>
        <?php else: ?>
          <?php foreach ($sites as $s): 
            $name = htmlspecialchars($s['author'] ?: ($s['title'] ?: 'Scholar'));
            $inst = htmlspecialchars($s['institution'] ?: $s['faculty'] ?: '');
            $country = htmlspecialchars($s['country'] ?: '');
            $avatar = htmlspecialchars($s['avatar'] ?: '/assets/images/default-avatar.svg');
            $url = htmlspecialchars($s['site_url'] ?: '#');
          ?>
            <a href="<?= $url ?>" target="_blank" rel="noopener noreferrer" class="site-card">
              <img src="<?= $avatar ?>" class="site-avatar" alt="<?= $name ?>" onerror="this.src='/assets/images/default-avatar.svg'">
              <div class="site-info">
                <div class="site-name"><?= $name ?></div>
                <div class="site-inst"><?= $inst ?></div>
                <div class="site-meta">
                  <?php if ($country): ?><span>🌍 <?= $country ?></span><?php endif; ?>
                  <?php if (!empty($s['updated_at'])): ?>
                    <span>🔄 <?= date('M j, Y', strtotime($s['updated_at'])) ?></span>
                  <?php endif; ?>
                </div>
              </div>
            </a>
          <?php endforeach; ?>
        <?php endif; ?>
      </div>
    </div>

    <!-- Recent Anonymous Activity Stream -->
    <div class="section-card">
      <div class="section-title">
        <span>Recent Anonymous Activity</span>
        <span style="font-size: 13px; font-weight: 500; color: var(--text-muted);">GDPR & Privacy Compliant</span>
      </div>
      <div style="overflow-x: auto;">
        <table>
          <thead>
            <tr>
              <th>Time</th>
              <th>Host</th>
              <th>Page / Resource</th>
              <th>Title</th>
            </tr>
          </thead>
          <tbody>
            <?php if (empty($recentViews)): ?>
              <tr><td colspan="4" style="color: var(--text-muted); text-align: center; padding: 24px;">No recent pageviews recorded.</td></tr>
            <?php else: ?>
              <?php foreach ($recentViews as $v): ?>
                <tr>
                  <td style="color: var(--text-muted); white-space: nowrap;"><?= date('H:i:s M j', strtotime($v['viewed_at'])) ?></td>
                  <td><strong><?= htmlspecialchars($v['hostname']) ?></strong></td>
                  <td><code style="background: #f1f5f9; padding: 2px 6px; border-radius: 4px;"><?= htmlspecialchars(substr($v['path'], 0, 45)) ?></code></td>
                  <td><?= htmlspecialchars(substr($v['title'] ?: '—', 0, 50)) ?></td>
                </tr>
              <?php endforeach; ?>
            <?php endif; ?>
          </tbody>
        </table>
      </div>
    </div>

    <footer>
      Powered by <a href="https://github.com/BanaBirSebepVer/Academy" target="_blank" rel="noopener noreferrer">Jekyll Academy Engine</a> &bull; Community Open Directory & Analytics
    </footer>
  </div>
</body>
</html>
