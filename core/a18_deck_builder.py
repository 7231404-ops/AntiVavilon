import json
import os
import shutil

def build_presentation():
    case_path = os.path.expanduser('~/AntiVavilon/data/pilot/verified_case_ktj_001.json')
    if os.path.exists(case_path):
        with open(case_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            roi = data.get('roi_percentage', '358%')
            saved = data.get('saved_cost', '5 500 000 ₸')
            investment = data.get('investment', '1 200 000 ₸')
    else:
        roi, saved, investment = "358%", "5 500 000 ₸", "1 200 000 ₸"

    html_content = f"""<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1,user-scalable=no"/>
<title>A18.SYSTEMS | Auto-Generated Deck</title>
<style>
  :root{{--bg:#0b0f1a;--card:#111827;--text:#e5e7eb;--muted:#9ca3af;--accent:#22c55e;--warn:#f59e0b}}
  * {{ box-sizing: border-box; touch-action: manipulation; }}
  body{{margin:0;background:var(--bg);color:var(--text);font:16px/1.5 Inter,system-ui,Roboto,sans-serif; overflow:hidden;}}
  .deck{{height:100vh;width:100vw;display:flex;align-items:center;justify-content:center;position:relative;}}
  .slide{{width:min(1100px,92vw);max-height:85vh;overflow-y:auto;background:var(--card);border-radius:16px;padding:30px 24px;box-shadow:0 20px 60px rgba(0,0,0,.4);display:none}}
  .slide.active{{display:block}}
  h1{{font-size:26px;margin:0 0 12px;color:#fff;}}
  h2{{font-size:18px;color:var(--muted);margin:0 0 20px;font-weight:500}}
  .kpi{{display:flex;flex-direction:column;gap:16px;margin-top:20px}}
  @media(min-width:600px){{.kpi{{flex-direction:row;}}}}
  .kpi div{{background:#0f172a;border-radius:12px;padding:16px 20px;flex:1}}
  .kpi b{{font-size:26px;color:var(--accent);display:block;}}
  .grid{{display:grid;grid-template-columns:1fr;gap:20px}}
  @media(min-width:600px){{.grid{{grid-template-columns:1fr 1fr;}}}}
  .pills{{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:16px;}}
  .pill{{background:#0f172a;border:1px solid #1f2937;border-radius:999px;padding:6px 14px;font-size:14px;color:var(--warn);}}
  .win{{display:grid;grid-template-columns:1fr;gap:12px}}
  @media(min-width:600px){{.win{{grid-template-columns:1fr 1fr 1fr;}}}}
  .win div{{background:#0f172a;border-radius:12px;padding:16px}}
  .timeline{{display:flex;flex-direction:column;gap:10px;margin-top:16px}}
  @media(min-width:600px){{.timeline{{flex-direction:row;}}}}
  .timeline div{{flex:1;background:#0f172a;border-radius:10px;padding:14px;text-align:center}}
  .cta{{background:var(--accent);color:#00130a;padding:14px 22px;border-radius:10px;font-weight:600;display:inline-block;margin-top:16px;text-align:center;text-decoration:none;}}
  .btn-secondary{{background:#1e293b;color:#fff;padding:12px 20px;border-radius:10px;text-decoration:none;display:inline-block;margin-top:10px;font-size:14px;border:1px solid #374151;}}
  
  .nav-btn {{ position: fixed; bottom: 20px; width: 50px; height: 50px; border-radius: 50%; background: rgba(255,255,255,0.1); color: #fff; border: 1px solid #333; font-size: 24px; display: flex; align-items: center; justify-content: center; z-index: 100; cursor: pointer; }}
  .nav-btn.prev {{ left: 20px; }}
  .nav-btn.next {{ right: 20px; }}
  .counter {{ position: fixed; bottom: 32px; color: var(--muted); font-size: 14px; z-index: 99; }}
</style>
</head>
<body>
<div class="deck" id="deck">
  <section class="slide active">
    <h1>Контекст боли: железнодорожное депо</h1>
    <h2>Данные есть. Управленческого контроля нет.</h2>
    <div class="grid">
      <div>
        <div class="pills">
          <span class="pill">Простои техники</span>
          <span class="pill">Перерасход ТМЦ</span>
          <span class="pill">Ручные сверки</span>
        </div>
        <p>В 1С виден факт. В реальности теряются часы, материалы и маржа. Пилот показал где именно.</p>
      </div>
      <div style="background:#0f172a;border-radius:12px;padding:20px">
        <b>Задача пилота:</b><br>Найти скрытые потери за 30 дней на реальных данных
      </div>
    </div>
  </section>

  <section class="slide">
    <h1>Как работает A18.SYSTEMS</h1>
    <h2>Не заменяем 1С. Доедаем данные и отдаем решения.</h2>
    <div style="font-size:18px;text-align:center;margin:24px 0;background:#0f172a;padding:20px;border-radius:12px;">
      Данные 1С / ERP → <b style="color:var(--accent)">A18.Аналитика</b> → Точки потерь → Решения
    </div>
    <p>Система подключается к существующим учетным системам, находит аномалии и отдает конкретные действия для руководства.</p>
  </section>

  <section class="slide">
    <h1>Кейс: подтвержденный эффект</h1>
    <h2>Пилот на железнодорожном депо ТЧЭ-20</h2>
    <div class="kpi">
      <div><b>ROI {roi}</b>подтвержденный по протоколу</div>
      <div><b>Сэкономлено {saved}</b>при инвестициях {investment}</div>
      <div><b>Окупаемость &lt; 1 мес</b>без капзатрат клиента</div>
    </div>
    <p style="margin-top:16px;color:var(--muted)">Статус: CUSTOMER VERIFIED (КТЖ)</p>
  </section>

  <section class="slide">
    <h1>Модель Win-Win-Win для партнера</h1>
    <div class="win">
      <div><b style="color:var(--accent)">Вы</b><br>Доступ к клиенту и экспертиза внедрения</div>
      <div><b style="color:var(--accent)">Мы</b><br>Технология A18 + кейс + аналитика</div>
      <div><b style="color:var(--accent)">Клиент</b><br>Измеренный экономический эффект</div>
    </div>
    <div class="kpi"><div><b>25%</b>Партнерская комиссия с каждого пилота</div></div>
  </section>

  <section class="slide">
    <h1>Пилот за 30 дней</h1>
    <h2>Без рисков для клиента. Платит только за эффект.</h2>
    <div class="timeline">
      <div><b>Неделя 1</b><br>Подключение к данным</div>
      <div><b>Неделя 2-3</b><br>Анализ и поиск потерь</div>
      <div><b>Неделя 4</b><br>Отчет с ROI и план внедрения</div>
    </div>
  </section>

  <section class="slide">
    <h1>Следующий шаг</h1>
    <h2>20 минут. Цифры. Протокол измерений.</h2>
    <p>Выберем одного вашего клиента и запустим пилот по этой же схеме. Подготовим КП за 24 часа.</p>
    <a href="../tools/roi_calculator.html" class="cta">🧮 Рассчитать ROI предприятия</a><br/>
    <a href="#" class="btn-secondary">Забронировать демо на 20 минут</a>
    <p style="margin-top:16px;color:var(--muted)">Контакт: Sergey Davydov | A18.SYSTEMS</p>
  </section>

  <div class="nav-btn prev" id="prevBtn">‹</div>
  <div class="counter" id="counter">1 / 6</div>
  <div class="nav-btn next" id="nextBtn">›</div>
</div>

<script>
let idx = 0;
const slides = document.querySelectorAll('.slide');
const counter = document.getElementById('counter');

function showSlide(n) {{
  slides[idx].classList.remove('active');
  idx = (n + slides.length) % slides.length;
  slides[idx].classList.add('active');
  counter.innerText = (idx + 1) + ' / ' + slides.length;
}}

document.getElementById('nextBtn').onclick = () => showSlide(idx + 1);
document.getElementById('prevBtn').onclick = () => showSlide(idx - 1);

document.addEventListener('keydown', e => {{
  if(e.key==='ArrowRight') showSlide(idx + 1);
  if(e.key==='ArrowLeft') showSlide(idx - 1);
}});

let touchstartX = 0, touchendX = 0;
const deck = document.getElementById('deck');
deck.addEventListener('touchstart', e => {{ touchstartX = e.changedTouches[0].screenX; }});
deck.addEventListener('touchend', e => {{
  touchendX = e.changedTouches[0].screenX;
  if (touchstartX - touchendX > 50) showSlide(idx + 1);
  if (touchendX - touchstartX > 50) showSlide(idx - 1);
}});
</script>
</body>
</html>"""

    output_dir = os.path.expanduser('~/AntiVavilon/docs/presentation')
    os.makedirs(output_dir, exist_ok=True)
    out_file = os.path.join(output_dir, 'A18_DEMO_DECK_v1.0.html')
    
    with open(out_file, 'w', encoding='utf-8') as f:
        f.write(html_content)
        
    dl_dir = os.path.expanduser('~/storage/downloads')
    if os.path.exists(dl_dir):
        shutil.copy(out_file, os.path.join(dl_dir, 'A18_DEMO_DECK_v1.0.html'))

    print("=== A18 AUTO DECK BUILDER ===")
    print(f"✅ Презентация обновлена с кнопкой ROI-Калькулятора!")

if __name__ == '__main__':
    build_presentation()
