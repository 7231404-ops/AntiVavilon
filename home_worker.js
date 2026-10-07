export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    const merchantWallet = env.MERCHANT_TRON_WALLET || "TT7xc1UKAKViPbVhCmQLHBcLfAhr3N6THD";

    async function sendTelegram(text) {
      const token = env.TELEGRAM_BOT_TOKEN;
      const chatId = env.TELEGRAM_CHAT_ID;
      if (!token || !chatId) return;
      try {
        await fetch(`https://api.telegram.org/bot${token}/sendMessage`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ chat_id: chatId, text, parse_mode: "HTML" })
        });
      } catch (e) {
        console.error("Telegram send error:", e);
      }
    }

    if (url.pathname === "/api/admin/add-product" && request.method === "POST") {
      const secret = request.headers.get("X-Admin-Key");
      if (secret !== "A18_NODE_SECURE_777") return Response.json({ error: "Forbidden" }, { status: 403 });
      const body = await request.json();
      await env.DB.prepare(
        "INSERT OR REPLACE INTO products (id, title, description, price_trx, price_usdt, is_active, payload_secret) VALUES (?, ?, ?, ?, ?, ?, ?)"
      ).bind(body.id, body.title, body.description, body.price_trx, body.price_usdt, 1, body.payload_secret).run();
      return Response.json({ success: true, added: body.id });
    }
    // 1. Каталог товаров
    if (url.pathname === "/api/products") {
      const { results } = await env.DB.prepare(
        "SELECT id, title, description, price_trx, price_usdt FROM products WHERE is_active = 1"
      ).all();
      return Response.json(results);
    }

    // 2. Создание заказа
    if (url.pathname === "/api/order/create" && request.method === "POST") {
      const { productId, currency } = await request.json();
      const product = await env.DB.prepare("SELECT * FROM products WHERE id = ?").bind(productId).first();
      if (!product) return Response.json({ error: "Product not found" }, { status: 404 });

      const orderId = "ORD-" + crypto.randomUUID().slice(0, 8).toUpperCase();
      const uniqueCents = Math.floor(Math.random() * 90 + 10) / 100;
      const basePrice = currency === "USDT" ? product.price_usdt : product.price_trx;
      const amount = Math.round((basePrice + uniqueCents) * 100) / 100;

      await env.DB.prepare(
        "INSERT INTO orders (order_id, product_id, amount, currency, recipient_address, status) VALUES (?, ?, ?, ?, ?, 'pending')"
      ).bind(orderId, productId, amount, currency, merchantWallet).run();

      ctx.waitUntil(sendTelegram(
        `🛒 <b>Новый заказ</b>\nID: <code>${orderId}</code>\nТовар: ${product.title}\nСумма: <b>${amount} ${currency}</b>\nАдрес: <code>${merchantWallet}</code>`
      ));

      return Response.json({ orderId, amount, currency, address: merchantWallet });
    }

    // 3. Проверка транзакции в TRON
    if (url.pathname === "/api/order/check" && request.method === "POST") {
      const { orderId } = await request.json();
      const order = await env.DB.prepare(
        "SELECT o.*, p.payload_secret, p.title FROM orders o JOIN products p ON o.product_id = p.id WHERE o.order_id = ?"
      ).bind(orderId).first();

      if (!order) return Response.json({ error: "Order not found" }, { status: 404 });

      if (order.status === "paid") {
        return Response.json({ status: "paid", payload: order.payload_secret });
      }

      try {
        let matchTxId = null;

        if (order.currency === "TRX") {
          const res = await fetch(`https://api.trongrid.io/v1/accounts/${order.recipient_address}/transactions?only_confirmed=true&limit=15`);
          const data = await res.json();
          if (data.data) {
            const match = data.data.find(tx => {
              const contract = tx.raw_data?.contract?.[0]?.parameter?.value;
              if (!contract) return false;
              const amountInTrx = (contract.amount || 0) / 1_000_000;
              return Math.abs(amountInTrx - order.amount) < 0.005;
            });
            if (match) matchTxId = match.txID;
          }
        } else if (order.currency === "USDT") {
          const usdtContract = "TR7NHqjeKQxGTCi8q8ZY4pL8otSzgjLj6t";
          const res = await fetch(`https://api.trongrid.io/v1/accounts/${order.recipient_address}/transactions/trc20?only_confirmed=true&limit=15&contract_address=${usdtContract}`);
          const data = await res.json();
          if (data.data) {
            const match = data.data.find(tx => {
              const val = parseFloat(tx.value) / 1_000_000;
              return Math.abs(val - order.amount) < 0.005 && tx.to === order.recipient_address;
            });
            if (match) matchTxId = match.transaction_id || match.txID;
          }
        }

        if (matchTxId) {
          const alreadyUsed = await env.DB.prepare(
            "SELECT order_id FROM orders WHERE tx_hash = ? AND order_id != ?"
          ).bind(matchTxId, orderId).first();

          if (!alreadyUsed) {
            await env.DB.prepare(
              "UPDATE orders SET status = 'paid', paid_at = datetime('now'), tx_hash = ? WHERE order_id = ?"
            ).bind(matchTxId, orderId).run();

            ctx.waitUntil(sendTelegram(
              `✅ <b>Оплата подтверждена</b>\nЗаказ: <code>${orderId}</code>\nТовар: ${order.title}\nСумма: <b>${order.amount} ${order.currency}</b>\nTX: <a href="https://tronscan.org/#/transaction/${matchTxId}">${matchTxId.slice(0, 10)}...</a>`
            ));

            return Response.json({ status: "paid", payload: order.payload_secret });
          }
        }
      } catch (err) {
        console.error("Payment check error:", err);
      }

      return Response.json({ status: "pending" });
    }

    // 4. HTML интерфейс
    const html = `<!DOCTYPE html>
<html lang="ru">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>AntiVavilon Digital Node</title>
  <style>
    :root { --bg: #070a13; --card: #0f172a; --accent: #10b981; --accent-usdt: #06b6d4; --text: #f8fafc; --muted: #94a3b8; --border: #1e293b; }
    * { box-sizing: border-box; }
    body { background: var(--bg); color: var(--text); font-family: monospace; margin: 0; padding: 20px 15px; display: flex; flex-direction: column; align-items: center; min-height: 100vh; }
    .container { max-width: 720px; width: 100%; }
    h1 { color: var(--accent); text-align: center; margin: 10px 0 5px 0; font-size: 1.4rem; letter-spacing: 1px; }
    p.sub { text-align: center; color: var(--muted); margin-bottom: 25px; font-size: 0.85rem; }
    .grid { display: flex; flex-direction: column; gap: 16px; }
    .card { background: var(--card); border: 1px solid var(--border); padding: 20px; border-radius: 12px; }
    .card h3 { margin: 0 0 8px 0; font-size: 1.15rem; color: #fff; }
    .card p { font-size: 0.88rem; color: var(--muted); margin: 0 0 16px 0; line-height: 1.4; }
    .card-footer { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 12px; border-top: 1px solid var(--border); padding-top: 15px; }
    .price { font-size: 1rem; color: #38bdf8; font-weight: bold; }
    .btn-group { display: flex; gap: 8px; }
    button { border: none; padding: 10px 16px; font-family: monospace; font-weight: bold; font-size: 0.85rem; cursor: pointer; border-radius: 6px; }
    .btn-trx { background: var(--accent); color: #000; }
    .btn-usdt { background: var(--accent-usdt); color: #000; }
    #modal { display: none; position: fixed; inset: 0; background: rgba(0,0,0,0.88); align-items: center; justify-content: center; padding: 15px; z-index: 100; }
    .modal-content { background: var(--card); border: 1px solid var(--accent); padding: 22px; max-width: 420px; width: 100%; border-radius: 12px; text-align: center; }
    .qr-box { background: #fff; padding: 12px; border-radius: 8px; display: inline-block; margin: 12px 0; }
    #modal-qr-container svg { display: block; width: 180px; height: 180px; }
    .wallet-box { background: #000; border: 1px dashed var(--muted); padding: 10px; word-break: break-all; margin: 10px 0; font-size: 0.78rem; color: var(--accent); }
    .copy-btn { background: #1e293b; color: #fff; padding: 6px 12px; font-size: 0.75rem; margin-bottom: 8px; }
    .memo-info { font-size: 0.75rem; color: #38bdf8; margin-bottom: 12px; }
    .spinner { display: inline-block; width: 14px; height: 14px; border: 2px solid var(--muted); border-top-color: var(--accent); border-radius: 50%; animation: spin 1s linear infinite; vertical-align: middle; }
    @keyframes spin { to { transform: rotate(360deg); } }
  </style>
  <script src="https://cdn.jsdelivr.net/npm/qrcode-generator@1.4.4/qrcode.min.js"></script>
</head>
<body>
  <div class="container">
    <h1>[ ANTIVAVILON DIGITAL NODE ]</h1>
    <p class="sub">Автономная витрина модулей. Прямой расчёт TRX / USDT.</p>
    <div id="catalog" class="grid">Загрузка каталога...</div>
  </div>

  <div id="modal">
    <div class="modal-content">
      <h3 style="color:var(--accent);margin:0 0 6px 0;">Оплата <span id="modal-order-id"></span></h3>
      <p style="font-size:0.82rem;color:var(--muted);margin:0;">Отправьте точную сумму:</p>
      <div style="font-size:1.4rem;font-weight:bold;color:#fff;margin:8px 0;" id="modal-amount"></div>
      <p style="font-size:0.75rem;color:#f59e0b;margin:0 0 8px 0;">⚠️ Сумма уникальна для вашего заказа — отправьте до сотых долей</p>
      
      <div class="qr-box">
        <div id="modal-qr-container"></div>
      </div>

      <div class="wallet-box" id="modal-wallet"></div>
      <button class="copy-btn" onclick="copyWallet(this)">📋 Скопировать адрес</button>
      <div class="memo-info" id="modal-memo"></div>
      
      <div id="modal-status" style="font-size:0.85rem;color:var(--muted);margin-top:5px;">
        <span class="spinner"></span> Ожидание блока в сети TRON...
      </div>
      <br>
      <button onclick="closeModal()" style="background:#334155;color:#fff;width:100%;">Закрыть</button>
    </div>
  </div>

  <script>
    async function loadCatalog() {
      try {
        const res = await fetch('/api/products');
        const products = await res.json();
        document.getElementById('catalog').innerHTML = products.map(p => `
          <div class="card">
            <h3>${p.title}</h3>
            <p>${p.description}</p>
            <div class="card-footer">
              <div class="price">${p.price_trx} TRX / ${p.price_usdt} USDT</div>
              <div class="btn-group">
                <button class="btn-trx" onclick="buy('${p.id}', 'TRX')">Купить TRX</button>
                <button class="btn-usdt" onclick="buy('${p.id}', 'USDT')">Купить USDT</button>
              </div>
            </div>
          </div>
        `).join('');
      } catch (e) {
        document.getElementById('catalog').innerHTML = '<p style="color:#ef4444;text-align:center;">Ошибка загрузки каталога</p>';
      }
    }

    let pollInterval = null;

    async function buy(productId, currency) {
      document.getElementById('modal-status').innerHTML = '<span class="spinner"></span> Создание заказа...';
      document.getElementById('modal').style.display = 'flex';

      const res = await fetch('/api/order/create', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ productId, currency })
      });
      const data = await res.json();

      document.getElementById('modal-order-id').innerText = data.orderId;
      document.getElementById('modal-amount').innerText = data.amount + ' ' + data.currency;
      document.getElementById('modal-wallet').innerText = data.address;
      document.getElementById('modal-memo').innerText = 'Memo (опционально): ' + data.orderId;

      const qr = qrcode(0, 'M');
      qr.addData(data.address);
      qr.make();
      document.getElementById('modal-qr-container').innerHTML = qr.createSvgTag({ scalable: true, margin: 0 });

      document.getElementById('modal-status').innerHTML = '<span class="spinner"></span> Ожидание блока в сети TRON...';

      pollInterval = setInterval(async () => {
        const checkRes = await fetch('/api/order/check', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ orderId: data.orderId })
        });
        const checkData = await checkRes.json();
        if (checkData.status === 'paid') {
          clearInterval(pollInterval);
          document.getElementById('modal-status').innerHTML = 
            '<div style="color:var(--accent);font-weight:bold;margin-bottom:8px;">ОПЛАТА ПОДТВЕРЖДЕНА!</div>' +
            '<div style="font-size:0.8rem;color:var(--muted);">Ваш ключ доступа:</div>' +
            '<div style="background:#000;border:1px solid var(--accent);padding:8px;margin-top:5px;color:#fff;font-size:0.9rem;word-break:break-all;">' + checkData.payload + '</div>';
        }
      }, 4000);
    }

    function copyWallet(btn) {
      const addr = document.getElementById('modal-wallet').innerText;
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(addr);
      } else {
        const ta = document.createElement('textarea');
        ta.value = addr;
        document.body.appendChild(ta);
        ta.select();
        document.execCommand('copy');
        document.body.removeChild(ta);
      }
      btn.innerText = '✅ Скопировано!';
      setTimeout(() => btn.innerText = '📋 Скопировать адрес', 2000);
    }

    function closeModal() {
      if (pollInterval) clearInterval(pollInterval);
      document.getElementById('modal').style.display = 'none';
    }

    loadCatalog();
  </script>
</body>
</html>`;

    return new Response(html, { headers: { "Content-Type": "text/html; charset=utf-8" } });
  }
};
