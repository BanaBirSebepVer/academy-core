<?php
/**
 * Public Academic Directory & Network API
 * Location: public_html/api/network.php
 * -------------------------------------------------------------
 * Powers `network.md` on all adopter websites.
 * Returns verified academic sites with author profiles, institutions,
 * research fields, keywords, countries, and fully-qualified avatars.
 *
 * Performance: Includes HTTP Cache-Control (5 minutes) and native CORS.
 */

header("Access-Control-Allow-Origin: *");
header("Access-Control-Allow-Methods: GET, OPTIONS");
header("Access-Control-Allow-Headers: Content-Type, Authorization, X-Requested-With");
header("Content-Type: application/json; charset=utf-8");
header("Cache-Control: public, max-age=300"); // 5 minutes client/CDN cache

if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') {
    http_response_code(200);
    exit;
}

require_once __DIR__ . '/../config.php';

try {
    $pdo = getDbConnection();

    // Query active verified academic sites with at least an author or institution
    $stmt = $pdo->prepare("SELECT 
        id, 
        author, 
        title, 
        institution, 
        faculty, 
        department, 
        country, 
        fields, 
        keywords, 
        avatar, 
        site_url, 
        repository, 
        updated_at, 
        registered_at
        FROM academy_sites 
        WHERE is_verified = 1 
          AND (COALESCE(author, '') != '' OR COALESCE(institution, '') != '')
        ORDER BY updated_at DESC, id DESC");

    $stmt->execute();
    $rows = $stmt->fetchAll();

    $members = [];
    foreach ($rows as $row) {
        // Parse keywords: support JSON array or comma-delimited strings
        $kws = [];
        if (!empty($row['keywords'])) {
            $decoded = json_decode($row['keywords'], true);
            if (is_array($decoded)) {
                $kws = array_values(array_filter(array_map('trim', $decoded)));
            } else {
                $kws = array_values(array_filter(array_map('trim', explode(',', $row['keywords']))));
            }
        }

        $avatarUrl = trim($row['avatar'] ?? '');
        if (empty($avatarUrl)) {
            $avatarUrl = '/assets/images/default-avatar.svg';
        }

        $members[] = [
            'id'          => (int)$row['id'],
            'name'        => $row['author'] ?: ($row['title'] ?: $row['institution']),
            'author'      => $row['author'] ?: '',
            'title'       => $row['title'] ?: '',
            'institution' => $row['institution'] ?: '',
            'faculty'     => $row['faculty'] ?: ($row['department'] ?: ''),
            'department'  => $row['department'] ?: '',
            'country'     => $row['country'] ?: '',
            'fields'      => $row['fields'] ?: '',
            'keywords'    => $kws,
            'avatar'      => $avatarUrl,
            'url'         => $row['site_url'] ?: '',
            'site_url'    => $row['site_url'] ?: '',
            'repository'  => $row['repository'] ?: '',
            'updated_at'  => $row['updated_at'] ?: $row['registered_at'],
        ];
    }

    echo json_encode($members, JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_UNICODE);
} catch (Exception $e) {
    http_response_code(500);
    echo json_encode(["status" => "error", "message" => "Database query error"]);
}
