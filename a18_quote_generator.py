#!/usr/bin/env python3
# A18 OS - Commercial Quote Generator

import sys
from datetime import datetime

def create_quote(volume_tons=100, fuel_type="Дизельное топливо Л-0.2-62", station="ст. Костанай (КТЖ)"):
    now = datetime.now().strftime("%Y-%m-%d")
    price_per_ton = 320000 # KZT
    total_price = volume_tons * price_per_ton
    
    quote = [
        f"💼 <b>КОММЕРЧЕСКОЕ ПРЕДЛОЖЕНИЕ A18.SYSTEMS</b>",
        f"🗓️ <i>Дата: {now} | Срок действия: 3 дня</i>\n",
        f"📦 <b>Параметры поставки:</b>",
        f"   • Номенклатура: <b>{fuel_type}</b>",
        f"   • Объём: <b>{volume_tons} тонн</b> (~{int(volume_tons * 1190)} л)",
        f"   • Базис поставки: <b>{station}</b>\n",
        f"💰 <b>Финансовый расчёт:</b>",
        f"   • Цена за тонну: <code>{price_per_ton:,.0f} KZT</code>",
        f"   • Итоговая стоимость: <b>{total_price:,.0f} KZT</b> (включая НДС)\n",
        f"✅ <i>Сформировано автоматически via A18 OS Sales Engine.</i>"
    ]
    return "\n".join(quote)

if __name__ == "__main__":
    print(create_quote())
