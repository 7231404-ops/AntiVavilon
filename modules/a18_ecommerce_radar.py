import json, random

def analyze_crossborder_trade(product_name="Беспроводные TWS-наушники Pro", cost_cny=28, target_price_kzt=12500):
    # Курсы валют
    cny_kzt = 68.5
    usd_kzt = 475
    
    cost_kzt = cost_cny * cny_kzt
    
    # Расчет расходов: Логистика $1.5 + Маркетплейс 15% + Налоги 3%
    shipping_kzt = 1.5 * usd_kzt
    marketplace_fee_kzt = target_price_kzt * 0.15
    tax_kzt = target_price_kzt * 0.03
    
    total_cost_kzt = cost_kzt + shipping_kzt + marketplace_fee_kzt + tax_kzt
    net_profit_kzt = target_price_kzt - total_cost_kzt
    roi_percent = (net_profit_kzt / total_cost_kzt) * 100 if total_cost_kzt > 0 else 0
    
    report = "🛒 *A18 OS — CROSS-BORDER E-COMMERCE ARBITRAGE*\n"
    report += "───────────────────────────────────\n"
    report += f"• *Товар:* `{product_name}`\n"
    report += f"• *Закупка (1688 / Taobao):* `¥{cost_cny}` (`{cost_kzt:,.0f} ₸`)\n"
    report += f"• *Логистика & Таможня (РК):* `{shipping_kzt:,.0f} ₸`\n"
    report += f"• *Комиссия площадки & Налоги:* `{marketplace_fee_kzt + tax_kzt:,.0f} ₸`\n"
    report += f"• *Себестоимость на складе:* `{total_cost_kzt:,.0f} ₸`\n"
    report += f"• *Цена продажи (WB / Ozon / Amazon):* `{target_price_kzt:,.0f} ₸`\n"
    report += f"• *Чистая прибыль / unit:* `{net_profit_kzt:,.0f} ₸` (ROI: `{roi_percent:.1f}%`)\n"
    report += "───────────────────────────────────\n"
    report += "💡 *Статус A18:* Зеленый коридор (Проходит через ТОО с ЧЗ-маркировкой)."
    return report

if __name__ == '__main__':
    print(analyze_crossborder_trade())
