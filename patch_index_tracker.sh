#!/data/data/com.termux/files/usr/bin/bash
TARGET="$HOME/AntiVavilon/public/index.html"
BACKUP="$HOME/AntiVavilon/public/index.html.bak"

cp "$TARGET" "$BACKUP"
echo "[+] Резервная копия сохранена: $BACKUP"

# Встраиваем трекер перед закрывающим тегом </body>
python3 -c '
with open("'$TARGET'", "r", encoding="utf-8") as f:
    content = f.read()

tracker = """
<script>
(function() {
  const ENDPOINT = "/api/telemetry";
  function sendLog(action, data = {}) {
    const payload = JSON.stringify({
      event: action,
      meta: data,
      ts: new Date().toISOString(),
      url: window.location.href,
      ref: document.referrer || "direct"
    });
    if (navigator.sendBeacon) {
      navigator.sendBeacon(ENDPOINT, payload);
    } else {
      fetch(ENDPOINT, { method: "POST", body: payload, keepalive: true }).catch(()=>{});
    }
  }

  // 1. Просмотр главной страницы
  sendLog("node_view", { screen: "index_main_hub" });

  // 2. Трекинг копирования/кликов по коду curl
  document.querySelectorAll("pre, code").forEach(el => {
    el.addEventListener("copy", () => sendLog("api_code_copied", { snippet: el.innerText.slice(0, 50) }));
    el.addEventListener("click", () => sendLog("api_code_clicked", { snippet: el.innerText.slice(0, 50) }));
  });
})();
</script>
"""

if "node_view" not in content:
    content = content.replace("</body>", tracker + "\n</body>")
    with open("'$TARGET'", "w", encoding="utf-8") as f:
        f.write(content)
    print("[OK] Трекер успешно интегрирован в index.html")
else:
    print("[SKIP] Трекер уже присутствует в index.html")
'
