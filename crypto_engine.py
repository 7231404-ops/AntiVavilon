import httpx
import asyncio

async def fetch_crypto_metrics():
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            # 1. Индекс страха и жадности
            fg_resp = await client.get("https://api.alternative.me/fng/")
            fg_data = fg_resp.json()
            fg_value = fg_data['data'][0]['value']
            fg_class = fg_data['data'][0]['value_classification']

            # 2. Глобальные метрики капитализации и доминации BTC
            global_resp = await client.get("https://api.coingecko.com/api/v3/global")
            global_data = global_resp.json().get('data', {})
            btc_d = round(global_data.get('market_cap_percentage', {}).get('btc', 0), 2)
            eth_d = round(global_data.get('market_cap_percentage', {}).get('eth', 0), 2)
            total_mcap = round(global_data.get('total_market_cap', {}).get('usd', 0) / 1e12, 3)

            # 3. DeFi TVL через DeFiLlama
            tvl_resp = await client.get("https://api.llama.fi/v2/chains")
            tvl_data = tvl_resp.json()
            top_chains = sorted(tvl_data, key=lambda x: x.get('tvl', 0), reverse=True)[:3]
            chains_info = " | ".join([f"{c['name']}: ${round(c['tvl']/1e9, 2)}B" for c in top_chains])

        report = (
            "🌐 <b>МАКРОАНАЛИТИКА И ОНЧЕЙН-СИГНАЛЫ (A18)</b>\n"
            "━━━━━━━━━━━━━━━━━━━━━━\n"
            f"📊 <b>Sentiment:</b> {fg_value}/100 ({fg_class})\n"
            f"💰 <b>Total Market Cap:</b> ${total_mcap}T\n"
            f"👑 <b>Доминация BTC:</b> {btc_d}% | <b>ETH:</b> {eth_d}%\n"
            "━━━━━━━━━━━━━━━━━━━━━━\n"
            f"🏦 <b>Топ DeFi TVL:</b>\n{chains_info}\n"
            "━━━━━━━━━━━━━━━━━━━━━━\n"
            "⚖️ <b>Статус риска:</b> " + ("ВХОД В АЛЬТЫ ОПАСЕН (BTC доминирует)" if btc_d > 55 else "НЕЙТРАЛЬНЫЙ БАЛАНС")
        )
        return report
    except Exception as e:
        return f"⚠️ Ошибка сбора крипто-метрик: {e}"

if __name__ == "__main__":
    print(asyncio.run(fetch_crypto_metrics()))
