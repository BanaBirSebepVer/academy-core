<?php
/**
 * Lightweight Pageview Collector, Auto-Registrar & Change Detector
 * Location: public_html/api/event.php
 * -----------------------------------------------------------------
 * 1. Collects anonymous, cookie-free pageviews from academic sites.
 * 2. Compares incoming settings against the database: if new or updated,
 *    updates the row and records the exact update timestamp (updated_at).
 * 3. Self-healing: if an existing site record has missing/empty profile info,
 *    signals the client with `needs_profile: true` so the client registers immediately.
 * 4. Contains native CORS preflight handling for all external domains.
 * 5. Runs self-cleaning once every 24 hours (no system cron required).
 */

header("Access-Control-Allow-Origin: *");
header("Access-Control-Allow-Methods: GET, POST, OPTIONS");
header("Access-Control-Allow-Headers: Content-Type, Authorization, X-Requested-With");

if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') {
    http_response_code(200);
    exit;
}

require_once __DIR__ . '/../config.php';

$raw = file_get_contents('php://input');
$input = json_decode($raw, true);

$hostname = strtolower(trim($input['hostname'] ?? $_GET['h'] ?? ''));
$siteUrl  = trim($input['site_url'] ?? "https://{$hostname}");
$path     = trim($input['path'] ?? $_GET['p'] ?? '/');
$title    = trim($input['title'] ?? '');
$referrer = trim($input['referrer'] ?? '');
$now      = date('Y-m-d H:i:s');

if (empty($hostname) || in_array($hostname, ['localhost', '127.0.0.1'])) {
    http_response_code(200);
    echo json_encode(["status" => "ignored"]);
    exit;
}

try {
    $pdo = getDbConnection();

    // 1. Resolve site by site_url or hostname
    $stmt = $pdo->prepare("SELECT * FROM academy_sites WHERE site_url = ? OR hostname = ? ORDER BY id DESC LIMIT 1");
    $stmt->execute([$siteUrl, $hostname]);
    $site = $stmt->fetch();

    $profile   = $input['profile'] ?? [];
    $indexData = $input['index_data'] ?? [];
    $buildId   = trim($input['build_id'] ?? ($profile['build_id'] ?? ''));

    // Normalize incoming values
    $newAuthor      = substr(trim($profile['author'] ?? ''), 0, 255);
    $newTitle       = substr(trim($profile['title'] ?? ''), 0, 255);
    $newEmail       = substr(trim($profile['email'] ?? ''), 0, 255);
    $newInstitution = substr(trim($profile['institution'] ?? ''), 0, 255);
    $newFaculty     = substr(trim($profile['faculty'] ?? ($profile['department'] ?? '')), 0, 255);
    $newDepartment  = substr(trim($profile['department'] ?? ''), 0, 255);
    $newAvatar      = substr(trim($profile['avatar'] ?? ''), 0, 500);
    $newCountry     = substr(trim($profile['country'] ?? ''), 0, 100);
    $newFields      = substr(trim($profile['fields'] ?? ''), 0, 255);
    $newRepository  = substr(trim($profile['repository'] ?? ($profile['github_repo'] ?? '')), 0, 255);
    $newBioTr       = trim($profile['bio_tr'] ?? ($indexData['tr']['bio'] ?? ''));
    $newBioEn       = trim($profile['bio_en'] ?? ($indexData['en']['bio'] ?? ''));

    $newKeywords = '';
    if (!empty($profile['keywords'])) {
        $newKeywords = is_array($profile['keywords']) ? json_encode($profile['keywords'], JSON_UNESCAPED_UNICODE) : trim($profile['keywords']);
    }

    $newSocial = null;
    if (!empty($profile['social'])) {
        $newSocial = is_array($profile['social']) ? json_encode($profile['social'], JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES) : trim($profile['social']);
    } elseif (!empty($indexData['en']['social'])) {
        $newSocial = is_array($indexData['en']['social']) ? json_encode($indexData['en']['social'], JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES) : trim($indexData['en']['social']);
    } elseif (!empty($indexData['tr']['social'])) {
        $newSocial = is_array($indexData['tr']['social']) ? json_encode($indexData['tr']['social'], JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES) : trim($indexData['tr']['social']);
    }

    $hasProfilePayload = !empty($newAuthor) || !empty($newInstitution) || !empty($newTitle);
    $needsProfile = false;
    $siteId = null;

    if ($site) {
        $siteId = $site['id'];
        $dbHasMissingProfile = empty($site['author']) && empty($site['institution']);

        if ($hasProfilePayload) {
            // Check for changes across all tracked fields
            $hasChanges = $dbHasMissingProfile;
            $comparisons = [
                'author'       => [$site['author'] ?? '', $newAuthor],
                'title'        => [$site['title'] ?? '', $newTitle],
                'email'        => [$site['email'] ?? '', $newEmail],
                'institution'  => [$site['institution'] ?? '', $newInstitution],
                'faculty'      => [$site['faculty'] ?? '', $newFaculty],
                'department'   => [$site['department'] ?? '', $newDepartment],
                'avatar'       => [$site['avatar'] ?? '', $newAvatar],
                'country'      => [$site['country'] ?? '', $newCountry],
                'fields'       => [$site['fields'] ?? '', $newFields],
                'repository'   => [$site['repository'] ?? '', $newRepository],
                'site_url'     => [$site['site_url'] ?? '', $siteUrl],
                'bio_tr'       => [$site['bio_tr'] ?? '', $newBioTr],
                'bio_en'       => [$site['bio_en'] ?? '', $newBioEn],
                'build_id'     => [$site['build_id'] ?? '', $buildId]
            ];

            if (!$hasChanges) {
                foreach ($comparisons as $field => $pair) {
                    if (trim((string)$pair[0]) !== trim((string)$pair[1])) {
                        $hasChanges = true;
                        break;
                    }
                }
            }

            if (!$hasChanges && !empty($newKeywords) && trim((string)($site['keywords'] ?? '')) !== $newKeywords) {
                $hasChanges = true;
            }

            if (!$hasChanges && !empty($newSocial) && trim((string)($site['social_profiles'] ?? '')) !== $newSocial) {
                $hasChanges = true;
            }

            if ($hasChanges) {
                $upd = $pdo->prepare("UPDATE academy_sites SET 
                    author = :author,
                    title = :title,
                    email = :email,
                    institution = :institution,
                    faculty = :faculty,
                    department = :department,
                    avatar = :avatar,
                    country = :country,
                    fields = :fields,
                    keywords = :keywords,
                    repository = :repository,
                    site_url = :site_url,
                    bio_tr = :bio_tr,
                    bio_en = :bio_en,
                    social_profiles = :social,
                    build_id = :build_id,
                    updated_at = :updated_at,
                    last_ping_at = :last_ping
                    WHERE id = :id");

                $upd->execute([
                    ':author'      => $newAuthor ?: ($site['author'] ?? ''),
                    ':title'       => $newTitle ?: ($site['title'] ?? ''),
                    ':email'       => $newEmail ?: ($site['email'] ?? ''),
                    ':institution' => $newInstitution ?: ($site['institution'] ?? ''),
                    ':faculty'     => $newFaculty ?: ($site['faculty'] ?? ''),
                    ':department'  => $newDepartment ?: ($site['department'] ?? ''),
                    ':avatar'      => $newAvatar ?: ($site['avatar'] ?? ''),
                    ':country'     => $newCountry ?: ($site['country'] ?? ''),
                    ':fields'      => $newFields ?: ($site['fields'] ?? ''),
                    ':keywords'    => $newKeywords ?: ($site['keywords'] ?? ''),
                    ':repository'  => $newRepository ?: ($site['repository'] ?? ''),
                    ':site_url'    => $siteUrl,
                    ':bio_tr'      => $newBioTr ?: ($site['bio_tr'] ?? ''),
                    ':bio_en'      => $newBioEn ?: ($site['bio_en'] ?? ''),
                    ':social'      => $newSocial ?: ($site['social_profiles'] ?? null),
                    ':build_id'    => $buildId ?: ($site['build_id'] ?? ''),
                    ':updated_at'  => $now,
                    ':last_ping'   => $now,
                    ':id'          => $siteId
                ]);
            } else {
                $pdo->prepare("UPDATE academy_sites SET last_ping_at = ? WHERE id = ?")->execute([$now, $siteId]);
            }
        } else {
            // Ping had no profile payload: update last_ping_at
            $pdo->prepare("UPDATE academy_sites SET last_ping_at = ? WHERE id = ?")->execute([$now, $siteId]);
            // If DB record has missing data, request full profile from client!
            if ($dbHasMissingProfile) {
                $needsProfile = true;
            }
        }
    } else {
        // Initial site registration
        $ins = $pdo->prepare("INSERT INTO academy_sites 
            (hostname, site_url, author, title, email, institution, faculty, department, avatar, country, fields, keywords, repository, bio_tr, bio_en, social_profiles, build_id, registered_at, last_ping_at, updated_at, is_verified)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1)");

        $ins->execute([
            $hostname,
            $siteUrl,
            $newAuthor,
            $newTitle,
            $newEmail,
            $newInstitution,
            $newFaculty,
            $newDepartment,
            $newAvatar,
            $newCountry,
            $newFields,
            $newKeywords,
            $newRepository,
            $newBioTr,
            $newBioEn,
            $newSocial,
            $buildId,
            $now,
            $now,
            $now
        ]);
        $siteId = $pdo->lastInsertId();

        if (!$hasProfilePayload) {
            $needsProfile = true;
        }
    }

    // 2. Insert pageview record
    $insertView = $pdo->prepare("INSERT INTO academy_pageviews (site_id, hostname, path, title, referrer, viewed_at) VALUES (?, ?, ?, ?, ?, ?)");
    $insertView->execute([$siteId, $hostname, substr($path, 0, 500), substr($title, 0, 255), substr($referrer, 0, 500), $now]);

    // 3. Built-in Lazy Cleanup (Runs at most once every 24 hours)
    $lockFile = __DIR__ . '/../last_cleanup.lock';
    $lastRun = file_exists($lockFile) ? (int)@file_get_contents($lockFile) : 0;
    if ((time() - $lastRun) > 86400) {
        $pdo->exec("DELETE FROM academy_pageviews WHERE viewed_at < NOW() - INTERVAL 180 DAY");
        @file_put_contents($lockFile, time());
    }

    http_response_code(200);
    echo json_encode(["status" => "ok", "needs_profile" => $needsProfile]);
} catch (Exception $e) {
    http_response_code(200);
    echo json_encode(["status" => "ok"]);
}
