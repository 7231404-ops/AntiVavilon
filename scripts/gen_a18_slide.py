#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os

target_path = os.path.expanduser("~/AntiVavilon/docs/A18_Azure_Zero_Leak_v1.1.html")

content = """<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="description" content="Шлюз Citadel A18: суверенная локализация ПДн и крипто-аудит для безопасного подключения Microsoft Azure OpenAI в Республике Казахстан.">
<title>Citadel A18 // Azure OpenAI Zero Data Leakage Gateway (РК)</title>
<style>
  :root {
    --bg: #0a0d14; --card: #121824; --border: #1f293d; --accent: #00e5ff;
    --warn: #ffab00; --ok: #00e676; --text: #e0e6ed; --sub: #8b9bb4;
    --mono: "SF Mono", Monaco, Consolas, monospace;
    --sans: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
  }
  body {
    margin: 0; padding: 24px; font-family: var(--sans);
    background: var(--bg); color: var(--text);
    display: flex; flex-direction: column; align-items: center; min-height: 100vh;
    box-sizing: border-box;
  }
  .slide-container {
    width: 100%; max-width: 1100px; background: var(--card); border: 1px solid var(--border);
    border-radius: 12px; padding: 32px; box-shadow: 0 16px 40px rgba(0,0,0,0.6); box-sizing: border-box;
  }
  header {
    display: flex; justify-content: space-between; align-items: center;
    border-bottom: 1px solid var(--border); padding-bottom: 16px; margin-bottom: 24px;
  }
  .badge {
    background: rgba(0,229,255,0.1); color: var(--accent); border: 1px solid var(--accent);
    padding: 4px 10px; border-radius: 4px; font-size: 11px; font-family: var(--mono); font-weight: 700;
  }
  h1 { margin: 8px 0 0 0; font-size: 21px; color: #fff; letter-spacing: -0.3px; }
  .partner-meta { text-align: right; font-size: 12px; color: var(--sub); line-height: 1.4; }
  .partner-meta strong { color: var(--text); }
  .flow-box { margin: 20px 0; background: #070a0f; border-radius: 8px; border: 1px solid #1a2233; padding: 16px; overflow-x: auto; }
  .metrics-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; margin-top: 20px; }
  .metric-card { background: rgba(255,255,255,0.02); border: 1px solid var(--border); border-radius: 8px; padding: 16px; }
  .metric-card h3 { margin: 0 0 8px 0; font-size: 13px; color: var(--sub); text-transform: uppercase; }
  .metric-card .val { font-family: var(--mono); font-size: 16px; font-weight: 700; color: var(--ok); }
  .metric-card p { font-size: 12px; color: var(--sub); margin: 8px 0 0 0; line-height: 1.45; }
  .notes-box {
    margin-top: 20px; padding: 12px 16px; background: rgba(255,171,0,0.05);
    border-left: 3px solid var(--warn); border-radius: 0 6px 6px 0; font-size: 11px; color: #b0bec5; line-height: 1.5;
  }
  .notes-box strong { color: var(--warn); }
  .footer {
    margin-top: 20px; display: flex; justify-content: space-between; font-size: 11px;
    font-family: var(--mono); color: var(--sub); border-top: 1px solid var(--border); padding-top: 12px;
  }
  @media (max-width: 780px) {
    body { padding: 12px; } .slide-container { padding: 16px; }
    header { flex-direction: column; align-items: flex-start; gap: 12px; }
    .partner-meta { text-align: left; } h1 { font-size: 18px; }
    .metrics-grid { grid-template-columns: 1fr; }
    .footer { flex-direction: column; gap: 6px; }
  }
  @media print {
    body { background: #fff !important; color: #000 !important; }
    .slide-container { background: #fff !important; border: 1px solid #ccc !important; box-shadow: none !important; }
    h1 { color: #000 !important; } .metric-card { background: #fafafa !important; border-color: #ddd; }
    .metric-card p, .partner-meta, .footer { color: #444 !important; }
    .metric-card .val { color: #00873d !important; }
    .notes-box { background: #fff8e1 !important; color: #333 !important; border-color: #f57f17; }
  }
</style>
</head>
<body>
<div class="slide-container">
  <header>
    <div>
      <span class="badge">B2B ARCHITECTURE // PRE-SALE FACT-SHEET</span>
      <h1>Шлюз Citadel A18: Разграничение контуров для Azure OpenAI в РК</h1>
    </div>
    <div class="partner-meta">
      Технологический партнер: <strong>Promise Group</strong><br>
      Закон: <strong>Закон РК № 94-V «О персональных данных»</strong>
    </div>
  </header>

  <div class="flow-box">
    <svg viewBox="0 0 1000 250" width="100%" height="auto" style="min-width: 700px;" role="img" aria-label="Схема потоков данных Citadel A18">
      <defs>
        <marker id="arrow-c" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1 L 8 5 L 0 9 z" fill="#00e5ff"/></marker>
        <marker id="arrow-g" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1 L 8 5 L 0 9 z" fill="#00e676"/></marker>
      </defs>
      <rect x="20" y="60" width="190" height="115" rx="8" fill="#161f30" stroke="#2a3b5c" stroke-width="2"/>
      <text x="115" y="88" fill="#fff" font-size="13" font-weight="bold" text-anchor="middle">Enterprise Клиент</text>
      <text x="115" y="110" fill="#8b9bb4" font-size="11" text-anchor="middle">CRM, ERP, 1C, Документы</text>
      <rect x="35" y="125" width="160" height="36" rx="4" fill="#24171a" stroke="#ff5252"/>
      <text x="115" y="147" fill="#ff8a80" font-size="10" font-weight="bold" text-anchor="middle">⚠️ Сырые ПДн (ИИН, ФИО)</text>

      <path d="M 210 115 L 280 115" stroke="#00e5ff" stroke-width="2" marker-end="url(#arrow-c)"/>

      <rect x="280" y="25" width="410" height="190" rx="10" fill="#102436" stroke="#00e5ff" stroke-width="2"/>
      <text x="485" y="52" fill="#00e5ff" font-size="14" font-weight="bold" text-anchor="middle">ШЛЮЗ CITADEL A18 (Периметр РК)</text>
      <rect x="300" y="70" width="175" height="50" rx="4" fill="#1b3652"/>
      <text x="387" y="91" fill="#fff" font-size="10" font-weight="bold" text-anchor="middle">1. PII De-identification</text>
      <text x="387" y="107" fill="#80d8ff" font-size="9" text-anchor="middle">Вырезание ИИН/ФИО/Счетов</text>
      <rect x="495" y="70" width="175" height="50" rx="4" fill="#1b3652"/>
      <text x="582" y="91" fill="#fff" font-size="10" font-weight="bold" text-anchor="middle">2. Хэширование SHA-256</text>
      <text x="582" y="107" fill="#80d8ff" font-size="9" text-anchor="middle">Крипто-аудит Evidence</text>
      <rect x="300" y="132" width="370" height="42" rx="4" fill="#0c1d2e" stroke="#00e676"/>
      <text x="485" y="149" fill="#00e676" font-size="10" font-weight="bold" text-anchor="middle">Ключи ре-идентификации: локальный HSM/KMS</text>
      <text x="485" y="164" fill="#b9f6ca" font-size="9" text-anchor="middle">Сырые базы и маппинг не покидают РК</text>
      <text x="485" y="200" fill="#8b9bb4" font-size="10" text-anchor="middle">Дополняет Microsoft Purview & DLP на суверенном уровне</text>

      <path d="M 690 115 L 755 115" stroke="#00e676" stroke-width="2" stroke-dasharray="4" marker-end="url(#arrow-g)"/>

      <rect x="760" y="60" width="220" height="115" rx="8" fill="#162c20" stroke="#00e676" stroke-width="2"/>
      <text x="870" y="88" fill="#fff" font-size="13" font-weight="bold" text-anchor="middle">Azure OpenAI / Copilot</text>
      <text x="870" y="108" fill="#8b9bb4" font-size="10" text-anchor="middle">Внешний облачный регион</text>
      <rect x="775" y="122" width="190" height="40" rx="4" fill="#0d1f15"/>
      <text x="870" y="138" fill="#00e676" font-size="10" font-weight="bold" text-anchor="middle">Обезличенный инференс</text>
      <text x="870" y="152" fill="#b9f6ca" font-size="9" text-anchor="middle">Zero Data Retention (ZDR)</text>
    </svg>
  </div>

  <div class="metrics-grid">
    <div class="metric-card">
      <h3>Регуляторная чистота (РК)</h3>
      <div class="val">100% сырых ПДн в РК</div>
      <p>Трансгранично передается только очищенный контекст задачи. ПДн граждан и аудит-след хранятся строго в периметре РК (ст. 12 ЗРК № 94-V).</p>
    </div>
    <div class="metric-card">
      <h3>Пресейл-цикл</h3>
      <div class="val">Снятие вето ИБ</div>
      <p>Устраняет критический блокер службы безопасности Enterprise-клиентов на этапе Readiness Assessment за счет изолированного контура маппинга.</p>
    </div>
    <div class="metric-card">
      <h3>Партнерская синергия</h3>
      <div class="val">Ready-to-Deploy</div>
      <p>Встраивается в портфель Promise Group как преднастроенный модуль подготовки данных перед продажей лицензий Microsoft Copilot и Azure.</p>
    </div>
  </div>
  <div class="notes-box">
    <strong>Примечание для CISO:</strong> Шлюз Citadel A18 производит обратимую токенизацию по локальным криптоключам (ГОСТ/AES-256). Внешний инференс подключается с Zero Data Retention (ZDR) без сохранения промптов вендором.
  </div>
  <div class="footer">
    <div>Архитектура: С. П. Давыдов // Citadel A18 (ТЧ-20 Костанай)</div>
    <div>Evidence Matrix verified: formula 0+0=1 | Target: Enterprise RK</div>
  </div>
</div>
</body>
</html>
"""

with open(target_path, "w", encoding="utf-8") as f:
    f.write(content)
print(f"[OK] Сгенерирован файл: {target_path} ({len(content)} bytes)")
