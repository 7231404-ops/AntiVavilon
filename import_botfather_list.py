import secrets
from db import get_db, init_db

init_db()

# Полный список из вашего BotFather
bot_usernames = [
    "av_node1_control_bot", "A18SalesBot", "A18_Market_Bot", "a18_sheriff_bot",
    "A18SmartLeadBot", "a18_pro_bot", "A18_SurzhikDeep_Bot", "Teremok_Digital_Bot",
    "TwoBitRadiobot", "a18_crm_bot", "a18_transcribe_bot", "zhivaya_market_new_bot",
    "a18_arbitrage_bot", "Zeno_Control_bot", "MustangA18_bot", "teremok_ops_bot",
    "pxd_tobol_bot", "A18_Boss_Bot", "MENA_LeadGen_bot", "AlMudarib_A18_bot",
    "kazneft_v2_bot", "a18_master_telebot", "Logic_01_X_bot", "TCE20_Alpha_Control_bot",
    "SmartCache_Bot", "VedaWebBot", "TCE20AlphaBot", "GH_System_v1_bot",
    "Samsaula_bot", "A18_SOS_master_bot", "Lumina_Audit_bot", "ResumeEmigrantBot",
    "NewGodCod_bot", "LuminaExit_bot", "A18_SYSTEMS_bot", "GigaExpertFeed_bot"
]

added = 0
with get_db() as conn:
    for uname in bot_usernames:
        client_label = f"TG_BOT: @{uname}"
        exists = conn.execute("SELECT 1 FROM clients WHERE client_name = ?", (client_label,)).fetchone()
        if not exists:
            api_key = f"sk-a18-{uname.lower()}-{secrets.token_hex(4)}"
            conn.execute("""
                INSERT INTO clients (token, client_name, balance_usd, rate_per_1k, is_active)
                VALUES (?, ?, 10.0, 0.0020, 1)
            """, (api_key, client_label))
            added += 1
            print(f" [✓] Зарегистрирован: @{uname:<28} -> API-Key: {api_key}")

print("="*75)
print(f"✅ Вся сеть BotFather (36 дополнительных ботов) импортирована в реестр SQLite!")
