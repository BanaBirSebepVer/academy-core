<?php
/**
 * Dedicated Academic Site Registration & Settings Sync Endpoint
 * Location: public_html/api/register.php
 * -------------------------------------------------------------
 * 1. Called on first site visit and upon each site rebuild / settings update.
 * 2. Compares incoming settings against existing DB records.
 * 3. Updates the database and records `updated_at = NOW()` only if changes occur.
 * 4. Contains native CORS headers for cross-domain requests.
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

$hostname = strtolower(trim($input['hostname'] ?? ''));
$siteUrl  = trim($input['site_url'] ?? "https://{$hostname}");
$profile  = $input['profile'] ?? [];
$index    = $input['index_data'] ?? [];
$buildId  = trim($input['build_id'] ?? ($profile['build_id'] ?? ''));
$now      = date('Y-m-d H:i:s');

if (empty($hostname) || in_array($hostname, ['localhost', '127.0.0.1'])) {
    http_response_code(200);
    echo json_encode(["status" => "ignored"]);
    exit;
}

try {
    $pdo = getDbConnection();

    // Check existing site by site_url or hostname
    $stmt = $pdo->prepare("SELECT * FROM academy_sites WHERE site_url = ? OR hostname = ? ORDER BY id DESC LIMIT 1");
    $stmt->execute([$siteUrl, $hostname]);
    $site = $stmt->fetch();

    $author      = substr(trim($profile['author'] ?? ''), 0, 255);
    $title       = substr(trim($profile['title'] ?? ''), 0, 255);
    $email       = substr(trim($profile['email'] ?? ''), 0, 255);
    $institution = substr(trim($profile['institution'] ?? ''), 0, 255);
    $faculty     = substr(trim($profile['faculty'] ?? ($profile['department'] ?? '')), 0, 255);
    $department  = substr(trim($profile['department'] ?? ''), 0, 255);
    $avatar      = substr(trim($profile['avatar'] ?? ''), 0, 500);
    $country     = substr(trim($profile['country'] ?? ''), 0, 100);
    $fields      = substr(trim($profile['fields'] ?? ''), 0, 255);
    $repository  = substr(trim($profile['repository'] ?? ($profile['github_repo'] ?? '')), 0, 255);
    $bioTr       = trim($profile['bio_tr'] ?? ($index['tr']['bio'] ?? ''));
    $bioEn       = trim($profile['bio_en'] ?? ($index['en']['bio'] ?? ''));

    $keywords = '';
    if (!empty($profile['keywords'])) {
        $keywords = is_array($profile['keywords']) ? json_encode($profile['keywords'], JSON_UNESCAPED_UNICODE) : trim($profile['keywords']);
    }

    $social = null;
    if (!empty($profile['social'])) {
        $social = is_array($profile['social']) ? json_encode($profile['social'], JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES) : trim($profile['social']);
    } elseif (!empty($index['en']['social'])) {
        $social = is_array($index['en']['social']) ? json_encode($index['en']['social'], JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES) : trim($index['en']['social']);
    } elseif (!empty($index['tr']['social'])) {
        $social = is_array($index['tr']['social']) ? json_encode($index['tr']['social'], JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES) : trim($index['tr']['social']);
    }

    if ($site) {
        $siteId = $site['id'];
        $dbHasMissingProfile = empty($site['author']) && empty($site['institution']);

        // Compare all tracked fields for updates
        $hasChanges = $dbHasMissingProfile;
        $comparisons = [
            'author'       => [$site['author'] ?? '', $author],
            'title'        => [$site['title'] ?? '', $title],
            'email'        => [$site['email'] ?? '', $email],
            'institution'  => [$site['institution'] ?? '', $institution],
            'faculty'      => [$site['faculty'] ?? '', $faculty],
            'department'   => [$site['department'] ?? '', $department],
            'avatar'       => [$site['avatar'] ?? '', $avatar],
            'country'      => [$site['country'] ?? '', $country],
            'fields'       => [$site['fields'] ?? '', $fields],
            'repository'   => [$site['repository'] ?? '', $repository],
            'site_url'     => [$site['site_url'] ?? '', $siteUrl],
            'bio_tr'       => [$site['bio_tr'] ?? '', $bioTr],
            'bio_en'       => [$site['bio_en'] ?? '', $bioEn],
            'build_id'     => [$site['build_id'] ?? '', $buildId]
        ];

        if (!$hasChanges) {
            foreach ($comparisons as $key => $pair) {
                if (trim((string)$pair[0]) !== trim((string)$pair[1])) {
                    $hasChanges = true;
                    break;
                }
            }
        }

        if (!$hasChanges && !empty($keywords) && trim((string)($site['keywords'] ?? '')) !== $keywords) {
            $hasChanges = true;
        }

        if (!$hasChanges && !empty($social) && trim((string)($site['social_profiles'] ?? '')) !== $social) {
            $hasChanges = true;
        }

        if ($hasChanges) {
            // Update fields and timestamp updated_at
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
                site_url = :site_url, 
                repository = :repository, 
                bio_tr = :bio_tr, 
                bio_en = :bio_en, 
                social_profiles = :social, 
                build_id = :build_id, 
                updated_at = :updated_at, 
                last_ping_at = :last_ping 
                WHERE id = :id");

            $upd->execute([
                ':author'      => $author ?: ($site['author'] ?? ''),
                ':title'       => $title ?: ($site['title'] ?? ''),
                ':email'       => $email ?: ($site['email'] ?? ''),
                ':institution' => $institution ?: ($site['institution'] ?? ''),
                ':faculty'     => $faculty ?: ($site['faculty'] ?? ''),
                ':department'  => $department ?: ($site['department'] ?? ''),
                ':avatar'      => $avatar ?: ($site['avatar'] ?? ''),
                ':country'     => $country ?: ($site['country'] ?? ''),
                ':fields'      => $fields ?: ($site['fields'] ?? ''),
                ':keywords'    => $keywords ?: ($site['keywords'] ?? ''),
                ':site_url'    => $siteUrl,
                ':repository'  => $repository ?: ($site['repository'] ?? ''),
                ':bio_tr'      => $bioTr ?: ($site['bio_tr'] ?? ''),
                ':bio_en'      => $bioEn ?: ($site['bio_en'] ?? ''),
                ':social'      => $social ?: ($site['social_profiles'] ?? null),
                ':build_id'    => $buildId ?: ($site['build_id'] ?? ''),
                ':updated_at'  => $now,
                ':last_ping'   => $now,
                ':id'          => $siteId
            ]);
        } else {
            // No changes detected: only update last_ping_at
            $pdo->prepare("UPDATE academy_sites SET last_ping_at = ? WHERE id = ?")->execute([$now, $siteId]);
        }
    } else {
        // Initial Registration
        $ins = $pdo->prepare("INSERT INTO academy_sites 
            (hostname, site_url, author, title, email, institution, faculty, department, avatar, country, fields, keywords, repository, bio_tr, bio_en, social_profiles, build_id, registered_at, last_ping_at, updated_at, is_verified)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1)");

        $ins->execute([
            $hostname,
            $siteUrl,
            $author,
            $title,
            $email,
            $institution,
            $faculty,
            $department,
            $avatar,
            $country,
            $fields,
            $keywords,
            $repository,
            $bioTr,
            $bioEn,
            $social,
            $buildId,
            $now,
            $now,
            $now
        ]);
    }

    http_response_code(200);
    echo json_encode(["status" => "ok", "site_url" => $siteUrl]);
} catch (Exception $e) {
    http_response_code(200);
    echo json_encode(["status" => "ok"]);
}
