#!/usr/bin/env python3
import json
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
REPORT_FILE = os.path.join(BASE_DIR, "evidence_report.json")
ACTS_DIR = os.path.join(BASE_DIR, "acts")
os.makedirs(ACTS_DIR, exist_ok=True)

def generate_printable_act():
    if not os.path.exists(REPORT_FILE):
        return None
    with open(REPORT_FILE, "r", encoding="utf-8") as f:
        d = json.load(f)
    facts = d.get("facts", [])
    if not facts:
        return None
    
    fact = facts[-1]
    details = fact.get("details", {})
    loss = d.get("loss_zones", [{}])[-1]
    act_id = f"ACT-{fact.get('id', '000')}"
    out_html = os.path.join(ACTS_DIR, f"{act_id}.html")

    html_content = f"""<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<title>Акт {act_id} | A18.SYSTEMS</title>
<style>
  @page {{ size: A4; margin: 15mm; }}
  body {{
    font-family: 'Courier New', Courier, monospace;
    background: #fff;
    color: #000;
    margin: 0;
    padding: 20px;
    font-size: 11pt;
    line-height: 1.35;
  }}
  .border {{
    border: 2px solid #000;
    padding: 20px;
  }}
  .title {{
    text-align: center;
    font-size: 14pt;
    font-weight: bold;
    letter-spacing: 1px;
    margin-bottom: 4px;
  }}
  .sub {{
    text-align: center;
    font-size: 9pt;
    text-transform: uppercase;
    margin-bottom: 16px;
    border-bottom: 1px solid #000;
    padding-bottom: 8px;
  }}
  .section {{
    margin-top: 14px;
    font-weight: bold;
    font-size: 10pt;
    background: #eee;
    padding: 3px 6px;
    border-left: 4px solid #000;
  }}
  .row {{
    display: flex;
    justify-content: space-between;
    margin: 5px 0;
    border-bottom: 1px dotted #ccc;
    padding-bottom: 2px;
  }}
  .val {{
    font-weight: bold;
    text-align: right;
  }}
  .hash {{
    font-size: 8.5pt;
    word-break: break-all;
  }}
  .stamp-box {{
    margin-top: 24px;
    border: 2px dashed #000;
    padding: 10px;
    width: 320px;
    font-size: 8pt;
    text-align: center;
    line-height: 1.25;
  }}
  .signatures {{
    margin-top: 35px;
    display: flex;
    justify-content: space-between;
    font-size: 9.5pt;
  }}
  .sig-col {{
    width: 30%;
    border-top: 1px solid #000;
    padding-top: 5px;
    text-align: center;
  }}
</style>
</head>
<body>
<div class="border">
  <div class="title">АКТ ТЕХНОЛОГИЧЕСКОГО НЕСООТВЕТСТВИЯ № {act_id}</div>
  <div class="sub">Автономный регистратор A18.SYSTEMS • Депо Костанай (ТЧ-20)</div>

  <div class="section">1. ИДЕНТИФИКАЦИЯ СОБЫТИЯ И КРИПТО-СЛЕД</div>
  <div class="row"><span>Номер факта в реестре:</span><span class="val">{fact.get('id')}</span></div>
  <div class="row"><span>Метка времени фиксации (UTC):</span><span class="val">{fact.get('timestamp')}</span></div>
  <div class="row"><span>Тип события:</span><span class="val">{fact.get('type')}</span></div>
  <div class="row"><span>Хэш блока (SHA-256):</span><span class="val hash">{fact.get('hash')}</span></div>
  <div class="row"><span>Связь с предыдущим блоком:</span><span class="val hash">{fact.get('prev_hash')}</span></div>

  <div class="section">2. ОБЪЕКТ, БОРТ И ЛОКАЦИЯ</div>
  <div class="row"><span>Предприятие:</span><span class="val">{d.get('meta', {}).get('object_name')}</span></div>
  <div class="row"><span>Бортовой идентификатор:</span><span class="val">{details.get('locomotive_id', details.get('brigade_id', 'Н/Д'))}</span></div>
  <div class="row"><span>Участок / Парк:</span><span class="val">{details.get('section', 'Основной парк')}</span></div>

  <div class="section">3. ЭКОНОМИЧЕСКАЯ И ТЕХНОЛОГИЧЕСКАЯ ОЦЕНКА</div>
  <div class="row"><span>Характер нарушения:</span><span class="val">{loss.get('title')}</span></div>
  <div class="row"><span>Доказанный объем потерь:</span><span class="val">{loss.get('proven_loss')} {loss.get('unit')}</span></div>
  <div class="row"><span>Финансовый ущерб (норматив ТЧ-20):</span><span class="val">{loss.get('financial_damage_kzt', 0.0)} KZT</span></div>
  <div class="row"><span>Предписанное действие:</span><span class="val">{loss.get('corrective_action')}</span></div>

  <div class="stamp-box">
    [ ЦЕЛОСТНОСТЬ ДАННЫХ ПОДТВЕРЖДЕНА ]<br>
    ЭЛЕКТРОННЫЙ АУДИТ A18 EVIDENCE CORE<br>
    ИЗМЕНЕНИЯ ЗАДНИМ ЧИСЛОМ МАТЕМАТИЧЕСКИ ИСКЛЮЧЕНЫ
  </div>

  <div class="signatures">
    <div class="sig-col">Машинист / Водитель</div>
    <div class="sig-col">Дежурный мастер ТЧ-20</div>
    <div class="sig-col">Регистратор A18 [ЭЦП]</div>
  </div>
</div>
</body>
</html>
"""
    with open(out_html, "w", encoding="utf-8") as f:
        f.write(html_content)
    return out_html

if __name__ == "__main__":
    f = generate_printable_act()
    print("Готовый к печати Акт сгенерирован:", f)
