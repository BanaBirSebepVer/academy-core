<?php
/**
 * Central Database & Application Configuration
 * Location: public_html/config.php
 * -------------------------------------------------------------
 * Edit the credentials below with your cPanel/DirectAdmin details.
 */

define('DB_HOST', 'localhost');
define('DB_NAME', 'canbekcan_academy');  // Your database name
define('DB_USER', 'canbekcan_academy'); // Your database user
define('DB_PASS', 'uJMrLMYxbh7kn8adAw57');    // Your database password

/**
 * Singleton PDO Database Connection Helper
 *
 * @return PDO
 */
function getDbConnection() {
    static $pdo = null;
    if ($pdo === null) {
        $dsn = "mysql:host=" . DB_HOST . ";dbname=" . DB_NAME . ";charset=utf8mb4";
        $options = [
            PDO::ATTR_ERRMODE            => PDO::ERRMODE_EXCEPTION,
            PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC,
            PDO::ATTR_EMULATE_PREPARES   => false,
        ];
        $pdo = new PDO($dsn, DB_USER, DB_PASS, $options);
    }
    return $pdo;
}
