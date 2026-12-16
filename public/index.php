<?php
$host = $_SERVER['HTTP_HOST'] ?? '192.168.1.250';
$hostOnly = explode(':', $host)[0];
header('Location: http://' . $hostOnly . ':8085/', true, 302);
exit;
