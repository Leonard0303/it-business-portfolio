<?php
declare(strict_types=1);

if (PHP_SAPI === 'cli-server') {
  $path = parse_url((string)($_SERVER['REQUEST_URI'] ?? '/'), PHP_URL_PATH);
  $file = __DIR__ . DIRECTORY_SEPARATOR . ltrim((string)$path, '/');
  if ($path !== '/' && is_file($file)) {
    return false;
  }
}

session_start();

header('Access-Control-Allow-Origin: *');
header('Access-Control-Allow-Methods: GET, POST, OPTIONS');
header('Access-Control-Allow-Headers: Content-Type');

if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') {
  http_response_code(204);
  exit;
}

function send_json($data, int $status = 200): void {
  http_response_code($status);
  header('Content-Type: application/json; charset=utf-8');
  echo json_encode($data, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES);
  exit;
}

$products = [
  [
    'id' => 'p-iphone-15-pro',
    'title' => 'Apple iPhone 15 Pro 256GB',
    'category' => 'phones',
    'price' => 699000,
    'image' => 'assets/img/phones.jpg',
    'description' => 'A17 Pro, 120Hz, титановый корпус.',
  ],
  [
    'id' => 'p-samsung-s24',
    'title' => 'Samsung Galaxy S24 256GB',
    'category' => 'phones',
    'price' => 529000,
    'image' => 'assets/img/phones.jpg',
    'description' => 'AMOLED, отличная камера, быстрый чип.',
  ],
  [
    'id' => 'p-xiaomi-14',
    'title' => 'Xiaomi 14 256GB',
    'category' => 'phones',
    'price' => 399000,
    'image' => 'assets/img/phones.jpg',
    'description' => 'Яркий дисплей, высокая производительность.',
  ],
  [
    'id' => 'l-asus-tuf',
    'title' => 'ASUS TUF Gaming (i7/16GB/RTX 4060)',
    'category' => 'laptops',
    'price' => 649000,
    'image' => 'assets/img/laptop-monitor.jpg',
    'description' => 'Игровой ноутбук для работы и игр.',
  ],
  [
    'id' => 'l-lenovo-legion',
    'title' => 'Lenovo Legion (Ryzen 7/16GB/RTX 4060)',
    'category' => 'laptops',
    'price' => 699000,
    'image' => 'assets/img/laptop-monitor.jpg',
    'description' => 'Сильное охлаждение и высокая производительность.',
  ],
  [
    'id' => 'm-lg-ultragear',
    'title' => 'LG UltraGear 27\" 165Hz',
    'category' => 'monitors',
    'price' => 189000,
    'image' => 'assets/img/gaming-setup.jpg',
    'description' => 'Высокая частота обновления, быстрый отклик.',
  ],
  [
    'id' => 'm-samsung-odyssey',
    'title' => 'Samsung Odyssey 32\" 144Hz',
    'category' => 'monitors',
    'price' => 249000,
    'image' => 'assets/img/gaming-setup.jpg',
    'description' => 'Большая диагональ для игр и работы.',
  ],
  [
    'id' => 'pc-rgb-gaming',
    'title' => 'Gaming PC (Ryzen 5/16GB/RTX 4060)',
    'category' => 'pcs',
    'price' => 799000,
    'image' => 'assets/img/gaming-pc.jpg',
    'description' => 'Сборка с RGB и отличным FPS в играх.',
  ],
  [
    'id' => 'a-headphones',
    'title' => 'Наушники беспроводные (ANC)',
    'category' => 'accessories',
    'price' => 59000,
    'image' => 'assets/img/accessories.jpg',
    'description' => 'Шумоподавление и комфортная посадка.',
  ],
  [
    'id' => 'a-keyboard',
    'title' => 'Механическая клавиатура RGB',
    'category' => 'accessories',
    'price' => 45000,
    'image' => 'assets/img/accessories.jpg',
    'description' => 'Свичи, подсветка, удобство набора.',
  ],
  [
    'id' => 'c-usb-c',
    'title' => 'Набор USB-C / HDMI / адаптеры',
    'category' => 'cables',
    'price' => 19000,
    'image' => 'assets/img/cables-adapters.jpg',
    'description' => 'Кабели и переходники на каждый день.',
  ],
];

if (!isset($_SESSION['cart']) || !is_array($_SESSION['cart'])) {
  $_SESSION['cart'] = [];
}

$action = $_GET['action'] ?? $_POST['action'] ?? '';

if ($action === '' && isset($_SERVER['HTTP_ACCEPT']) && str_contains((string)$_SERVER['HTTP_ACCEPT'], 'text/html')) {
  // Если открыли index.php как страницу — отдаем index.html
  header('Content-Type: text/html; charset=utf-8');
  readfile(__DIR__ . DIRECTORY_SEPARATOR . 'index.html');
  exit;
}

if ($action === 'getProducts') {
  send_json(['ok' => true, 'products' => $products]);
}

if ($action === 'getCart') {
  send_json(['ok' => true, 'cart' => $_SESSION['cart']]);
}

$productId = (string)($_POST['productId'] ?? $_GET['productId'] ?? '');

if ($action === 'addToCart') {
  if ($productId === '') send_json(['ok' => false, 'error' => 'productId required'], 400);
  $_SESSION['cart'][$productId] = (int)($_SESSION['cart'][$productId] ?? 0) + 1;
  send_json(['ok' => true, 'cart' => $_SESSION['cart']]);
}

if ($action === 'removeFromCart') {
  if ($productId === '') send_json(['ok' => false, 'error' => 'productId required'], 400);
  unset($_SESSION['cart'][$productId]);
  send_json(['ok' => true, 'cart' => $_SESSION['cart']]);
}

if ($action === 'setQty') {
  if ($productId === '') send_json(['ok' => false, 'error' => 'productId required'], 400);
  $qty = (int)($_POST['qty'] ?? $_GET['qty'] ?? 0);
  if ($qty <= 0) {
    unset($_SESSION['cart'][$productId]);
  } else {
    $_SESSION['cart'][$productId] = $qty;
  }
  send_json(['ok' => true, 'cart' => $_SESSION['cart']]);
}

send_json(['ok' => false, 'error' => 'Unknown action'], 404);

