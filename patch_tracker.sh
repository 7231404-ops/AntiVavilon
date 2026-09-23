#!/data/data/com.termux/files/usr/bin/bash
TARGET="$HOME/AntiVavilon/public/landing.html"
BACKUP="$HOME/AntiVavilon/public/landing.html.bak"

# 1. Резервная копия
cp "$TARGET" "$BACKUP"
echo "[+] Резервная копия сохранена: $BACKUP"

# 2. Формирование обновленной разметки с трекером
cat << 'HTML' > "$TARGET"
<!doctype html>
<html lang="ru">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Radio Tubeteika - A18 [432Hz]</title>
  <style>
    body { font-family: monospace; background: #0d1117; color: #c9d1d9; padding: 20px; line-height: 1.6; }
    h1 { color: #58a6ff; font-size: 1.3rem; }
    a { color: #58a6ff; text-decoration: none; }
    a:hover { text-decoration: underline; }
    audio { width: 100%; max-width: 420px; margin: 15px 0; outline: none; }
    .badge { display: inline-block; background: #238636; color: #fff; padding: 2px 8px; border-radius: 4px; font-size: 0.8rem; }
    .meta { font-size: 0.85rem; color: #8b949e; }
  </style>
</head>
<body>

<h1>🎧 Radio Tubeteika 432Hz — TCH-20 Kostanay</h1>
<p><span class="badge">GOLD v5.6 LINKED</span> 66 треков | 24/7 Резонанс</p>

<audio id="streamPlayer" controls autoplay src="https://3cbae4b910c252.lhr.life/stream"></audio>

<p>
  <a href="https://3cbae4b910c252.lhr.life/api/status" class="track-link" data-goal="click_status">status</a> | 
  <a href="https://3cbae4b910c252.lhr.life" class="track-link" data-goal="click_player">player</a>
</p>

<p class="meta">API: <code>https://3cbae4b910c252.lhr.life/v1/chat/completions</code> — модель <b>qwen3-32b-a18</b></p>

<script>
(function() {
  const ENDPOINT = '/api/telemetry';
  function logEvent(action, meta = {}) {
    const payload = {
      event: action,
      meta: meta,
      ts: new Date().toISOString(),
      url: window.location.href,
      ref: document.referrer || 'direct'
    };
    try {
      if (navigator.sendBeacon) {
        navigator.sendBeacon(ENDPOINT, JSON.stringify(payload));
      } else {
        fetch(ENDPOINT, { method: 'POST', body: JSON.stringify(payload), keepalive: true });
      }
    } catch (e) {}
    console.log('[A18 MESH TRACK]', action, meta);
  }

  // 1. Фиксация входа на узел
  logEvent('node_view', { screen: 'landing_tubeteika_432hz' });

  // 2. Трекинг плеера
  const player = document.getElementById('streamPlayer');
  if (player) {
    player.addEventListener('play', () => logEvent('stream_play'));
    player.addEventListener('pause', () => logEvent('stream_pause', { time: Math.round(player.currentTime) }));
    player.addEventListener('error', (e) => logEvent('stream_error', { error: 'playback_failed' }));
  }

  // 3. Трекинг целевых кликов
  document.querySelectorAll('.track-link').forEach(link => {
    link.addEventListener('click', function() {
      logEvent(this.dataset.goal || 'link_click', { href: this.getAttribute('href') });
    });
  });
})();
</script>
</body>
</html>
HTML

echo "[OK] Обновление landing.html завершено. Трекер интегрирован."
