import fcntl, sys
_lf = open("/data/data/com.termux/files/home/AntiVavilon/gatekeeper.lock", "w")
try: fcntl.flock(_lf, fcntl.LOCK_EX | fcntl.LOCK_NB)
except IOError: sys.exit(0)
import os, time, sqlite3, asyncio, subprocess
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton

ADMIN_ID = 1853566764
ENV_PATH = os.path.expanduser("~/AntiVavilon/.env")
BOT_TOKEN = next((l.split("=",1)[1].strip().strip('"\'') for l in open(ENV_PATH) if l.startswith("TELEGRAM_BOT_TOKEN=")), "")
if not BOT_TOKEN: raise ValueError("Нет TELEGRAM_BOT_TOKEN в .env")

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()
conn = sqlite3.connect(os.path.expanduser("~/AntiVavilon/gatekeeper.db"))
cur = conn.cursor()
cur.execute("CREATE TABLE IF NOT EXISTS access_log (user_id INTEGER PRIMARY KEY, username TEXT, first_name TEXT, status TEXT, request_time REAL, verified_time REAL)")
cur.execute("CREATE TABLE IF NOT EXISTS subscriptions (user_id INTEGER PRIMARY KEY, username TEXT, expires_at REAL, plan TEXT)")
cur.execute("CREATE TABLE IF NOT EXISTS claimed_orders (sale_id TEXT PRIMARY KEY, user_id INTEGER, claimed_at REAL)")
conn.commit()

def main_kb(uid):
    rows = [[KeyboardButton(text="🎵 Радио 432 Гц"), KeyboardButton(text="🛒 Подписка")],
            [KeyboardButton(text="👤 Профиль"), KeyboardButton(text="ℹ️ О системе")],
            [KeyboardButton(text="📢 Пригласить"), KeyboardButton(text="⭐ Поддержка")]]
    if uid == ADMIN_ID:
        rows.insert(0, [KeyboardButton(text="🛡 Пульт A18"), KeyboardButton(text="⚡ Создать Shorts")])
    return ReplyKeyboardMarkup(keyboard=rows, resize_keyboard=True)

def check_sub(uid):
    if uid == ADMIN_ID: return True, 999
    cur.execute("SELECT expires_at FROM subscriptions WHERE user_id=?", (uid,))
    r = cur.fetchone()
    return (True, max(1, int((r[0]-time.time())//86400))) if r and r[0] > time.time() else (False, 0)

@dp.message(Command("start"))
async def cmd_start(m: types.Message):
    uid = m.from_user.id
    uname = f"@{m.from_user.username}" if m.from_user.username else "без username"
    parts = (m.text or "").split(maxsplit=1)
    arg = parts[1].strip() if len(parts) > 1 else ""
    cur.execute("INSERT OR IGNORE INTO access_log (user_id, username, first_name, status, request_time) VALUES (?,?,?,?,?)",
                (uid, m.from_user.username or "", m.from_user.first_name or "", arg or "direct", time.time()))
    conn.commit()
    if uid == ADMIN_ID:
        txt = f"🛡 <b>A18 BOSS ONLINE // Костанай</b>\nЕдиный контур управления активен (0+0=1)."
        if arg:
            txt += f"\n🔎 Тест метки: <code>{arg}</code>"
    elif arg.startswith("site_calc"):
        txt = (f"🛠 <b>A18 Systems (Костанай)</b>\n"
               f"Здравствуйте, {m.from_user.first_name}! Запрос с калькулятора сайта принят.\n\n"
               f"Напишите кратко вашу задачу (например: <i>1С + Kaspi, импорт KEDEN или SLA</i>) — "
               f"инженер свяжется с вами в течение 15 минут.")
        try:
            await bot.send_message(ADMIN_ID,
                f"🔥 <b>НОВЫЙ ЛИД С КАЛЬКУЛЯТОРА САЙТА!</b>\n"
                f"👤 Имя: <a href=\"tg://user?id={uid}\">{m.from_user.first_name}</a> ({uname})\n"
                f"🆔 ID: <code>{uid}</code>\n"
                f"🏷 Метка: <code>{arg}</code>\n↩️ <code>/reply {uid} </code>", parse_mode="HTML")
        except Exception as e:
            print(f"LEAD_NOTIFY_ERR: {e}", flush=True)
    else:
        txt = f"🎙 <b>Радио-102 • 432 Гц</b>\nДобро пожаловать, {m.from_user.first_name}!"
        if arg.startswith("ref_"):
            try:
                await bot.send_message(ADMIN_ID, f"📢 Новый переход по реф-ссылке (<code>{arg}</code>): {m.from_user.first_name} ({uname}, ID <code>{uid}</code>)", parse_mode="HTML")
            except: pass
    await m.answer(txt, parse_mode="HTML", reply_markup=main_kb(uid))

@dp.message(F.text.in_(["🛡 Пульт A18", "/admin"]))
async def cmd_admin(m: types.Message):
    if m.from_user.id != ADMIN_ID: return
    cur.execute("SELECT COUNT(*) FROM subscriptions WHERE expires_at>?", (time.time(),))
    subs = cur.fetchone()[0]
    await m.answer(f"📊 <b>Статус A18:</b>\n• Активных подписок: <b>{subs}</b>\n• Сайт: a18-systems-kz.surge.sh\n• Выдать доступ: <code>/grant ID 30</code>", parse_mode="HTML")

@dp.message(Command("leads"))
async def cmd_leads(m: types.Message):
    if m.from_user.id != ADMIN_ID: return
    lp = os.path.expanduser("~/AntiVavilon/leads.db")
    if not os.path.exists(lp):
        return await m.answer("База leads.db не найдена.")
    conn = sqlite3.connect(lp)
    rows = conn.execute("SELECT id, company, telegram_nick, status FROM leads ORDER BY id DESC").fetchall()
    conn.close()
    lines = ["🏢 <b>B2B-ВОРОНКА A18 SYSTEMS:</b>\n"]
    for lid, comp, nick, st in rows:
        tag = f"@{nick}" if nick else "без ника"
        lines.append(f"• <b>#{lid} {comp}</b> — {tag} [<code>{st}</code>]")
    await m.answer("\n".join(lines), parse_mode="HTML")

@dp.message(Command("lead_status"))
async def cmd_lead_status(m: types.Message):
    if m.from_user.id != ADMIN_ID: return
    parts = m.text.split(maxsplit=2)
    if len(parts) < 3 or not parts[1].isdigit():
        return await m.answer("Формат: <code>/lead_status ID статус</code>\nПример: <code>/lead_status 3 closed_won</code>", parse_mode="HTML")
    lid, st = int(parts[1]), parts[2].strip()
    lp = os.path.expanduser("~/AntiVavilon/leads.db")
    conn = sqlite3.connect(lp)
    cur = conn.cursor()
    cur.execute("UPDATE leads SET status = ?, last_action_at = datetime('now', '+5 hours') WHERE id = ?", (st, lid))
    changed = cur.rowcount
    conn.commit()
    conn.close()
    if changed:
        await m.answer(f"✅ Лид <b>#{lid}</b> обновлён → <code>{st}</code>", parse_mode="HTML")
    else:
        await m.answer(f"❌ Лид <b>#{lid}</b> не найден.", parse_mode="HTML")

@dp.message(Command("reply"))
async def cmd_reply(m: types.Message):
    if m.from_user.id != ADMIN_ID: return
    parts = (m.text or "").split(maxsplit=2)
    if len(parts) < 3 or not parts[1].isdigit():
        return await m.answer("Формат: <code>/reply ID текст_ответа</code>", parse_mode="HTML")
    tid, msg_txt = int(parts[1]), parts[2]
    try:
        await bot.send_message(tid, f"🛠 <b>Инженер A18 Systems:</b>\n{msg_txt}", parse_mode="HTML")
        await m.answer(f"✅ Ответ доставлен клиенту ID <code>{tid}</code>", parse_mode="HTML")
    except Exception as e:
        await m.answer(f"❌ Не удалось отправить ID <code>{tid}</code>: {e}", parse_mode="HTML")

@dp.message(Command("grant"))
async def cmd_grant(m: types.Message):
    if m.from_user.id != ADMIN_ID: return
    p = m.text.split()
    if len(p) < 2 or not p[1].isdigit(): return await m.answer("Формат: <code>/grant ID [дней]</code>", parse_mode="HTML")
    tid, d = int(p[1]), int(p[2]) if len(p) > 2 and p[2].isdigit() else 30
    cur.execute("INSERT OR REPLACE INTO subscriptions VALUES (?,?,?,?)", (tid, "", time.time()+d*86400, f"{d}d"))
    conn.commit()
    await m.answer(f"✅ Доступ на {d} дн. выдан ID <code>{tid}</code>", parse_mode="HTML")
    try: await bot.send_message(tid, f"✅ Подписка Радио-102 (432 Гц) активирована на {d} дн.!")
    except: pass

@dp.message(F.text == "⚡ Создать Shorts")
async def cmd_shorts(m: types.Message):
    if m.from_user.id != ADMIN_ID: return
    await m.answer("⏳ Запускаю генерацию осциллографа 432 Гц...")
    subprocess.Popen(["bash", os.path.expanduser("~/AntiVavilon/make_osc_shorts.sh")])

@dp.message(F.text.in_(["🎵 Радио 432 Гц", "🎵 Радио", "/radio"]))
async def cmd_radio(m: types.Message):
    ok, d = check_sub(m.from_user.id)
    if not ok: return await m.answer("🔒 Доступ по подписке. Нажмите «🛒 Подписка».")
    await m.answer(f"📻 <b>Радио-102 (432 Гц) в эфире!</b>\n✅ Подписка активна: {d} дн.", parse_mode="HTML")

@dp.message(F.text.in_(["🛒 Подписка", "🛒 Магазин", "/shop"]))
async def cmd_shop(m: types.Message):
    uid = m.from_user.id
    kb = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="✅ Я оплатил", callback_data=f"paid:{uid}")]])
    await m.answer(f"💳 <b>Подписка Радио-102 (432 Гц)</b>\n• Месяц: 2 500 ₸ | Год: 20 000 ₸\nKaspi: <code>+7 778 560 41 42</code>\nКомментарий: <code>{uid}</code>", parse_mode="HTML", reply_markup=kb)

@dp.callback_query(F.data.startswith("paid:"))
async def cb_paid(cb: types.CallbackQuery):
    uid = cb.from_user.id
    await cb.message.edit_text("⏳ Уведомление отправлено администратору.")
    await bot.send_message(ADMIN_ID, f"💰 Оплата от ID <code>{uid}</code> (@{cb.from_user.username})\nАктивировать: <code>/grant {uid} 30</code>", parse_mode="HTML")

@dp.message(F.text.in_(["👤 Профиль", "/profile"]))
async def cmd_prof(m: types.Message):
    ok, d = check_sub(m.from_user.id)
    await m.answer(f"👤 ID: <code>{m.from_user.id}</code>\nПодписка: <b>{'Активна ('+str(d)+' дн.)' if ok else 'Не активна'}</b>", parse_mode="HTML")

@dp.message(F.text.in_(["ℹ️ О системе", "ℹ️ Инфо", "/info"]))
async def cmd_info(m: types.Message):
    await m.answer("ℹ️ <b>A18 Systems & Радио-102 (Костанай)</b>\nИнженерная автоматизация 1С, Kaspi, API и аудиопоток 432 Гц.\n🌐 Портал: https://a18.systems", parse_mode="HTML")

@dp.message(F.text.in_(["⭐ Поддержка", "📋 Помощь", "/help"]))
async def cmd_help(m: types.Message):
    await m.answer("🛠 <b>Служба поддержки A18 Systems</b>\nНапишите ваш вопрос или задачу прямо в этот чат — инженер ответит вам здесь.\n📞 Прямой Kaspi / WhatsApp: <code>+7 778 560 41 42</code>", parse_mode="HTML")

@dp.message(F.text.in_(["📢 Пригласить", "/invite"]))
async def cmd_inv(m: types.Message):
    me = await bot.get_me()
    await m.answer(f"📢 Ваша ссылка:\nhttps://t.me/{me.username}?start=ref_{m.from_user.id}")

@dp.chat_join_request()
async def join_req(u: types.ChatJoinRequest):
    usr, rt = u.from_user, time.time()
    if not usr.username and (not usr.last_name or len(usr.first_name) < 2):
        await u.decline(); return
    kb = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="Цитадель А18", callback_data=f"v_ok:{u.chat.id}:{rt}"), InlineKeyboardButton(text="18+", callback_data=f"v_no:{u.chat.id}:{rt}")]])
    try: await bot.send_message(usr.id, f"Приветствуем, {usr.first_name}. Подтвердите вход:", reply_markup=kb)
    except: await u.decline()

@dp.callback_query(F.data.startswith("v_"))
async def cb_ver(cb: types.CallbackQuery):
    act, cid, rt = cb.data.split(":")
    if time.time() - float(rt) < 1.2 or act != "v_ok":
        await bot.decline_chat_join_request(int(cid), cb.from_user.id)
        return await cb.message.edit_text("Отказ.")
    await bot.approve_chat_join_request(int(cid), cb.from_user.id)
    await cb.message.edit_text("Доступ подтвержден.")


@dp.message(Command("claim"))
async def cmd_claim(m: types.Message):
    parts = m.text.split(maxsplit=1)
    if len(parts) < 2:
        return await m.answer("Укажите код заказа (sale_id) или email, указанный при оплате:\n<code>/claim ваш_email_или_ID</code>", parse_mode="HTML")
    key = parts[1].strip()
    g_db = os.path.expanduser("~/AntiVavilon/gumroad_orders.db")
    if not os.path.exists(g_db):
        return await m.answer("⚠️ База заказов пока пуста. Попробуйте через 1 минуту.")
    gconn = sqlite3.connect(g_db)
    gcur = gconn.cursor()
    gcur.execute("SELECT sale_id, product_name, buyer_email, price, currency FROM events WHERE sale_id=? OR lower(buyer_email)=lower(?) ORDER BY timestamp DESC LIMIT 1", (key, key))
    row = gcur.fetchone()
    gconn.close()
    if not row:
        return await m.answer("❌ Заказ не найден. Проверьте email или sale_id из письма Gumroad.")
    sale_id, prod_name, b_email, price, curr = row
    cur.execute("SELECT user_id FROM claimed_orders WHERE sale_id=?", (sale_id,))
    claimed = cur.fetchone()
    if claimed and claimed[0] != m.from_user.id:
        return await m.answer("⛔ Этот заказ уже активирован другим пользователем.")
    if not claimed:
        cur.execute("INSERT INTO claimed_orders (sale_id, user_id, claimed_at) VALUES (?,?,?)", (sale_id, m.from_user.id, time.time()))
        cur.execute("INSERT OR REPLACE INTO subscriptions VALUES (?,?,?,?)", (m.from_user.id, m.from_user.username or "", time.time()+365*86400, f"gumroad:{prod_name}"))
        conn.commit()
    print(f"GATEKEEPER_OK: sale_id={sale_id} uid={m.from_user.id} prod={prod_name}", flush=True)
    await m.answer(
        f"✅ <b>Оплата подтверждена!</b>\n"
        f"📦 Продукт: <b>{prod_name}</b>\n"
        f"🆔 Заказ: <code>{sale_id}</code>\n\n"
        f"🔗 <b>Доступ к материалам и ИИ-ассистенту:</b>\n"
        f"1. Архив A18 OS Starter Kit доступен в вашей библиотеке Gumroad: https://app.gumroad.com/library\n"
        f"2. Витрина и документация A18 Systems: https://a18.systems\n"
        f"3. Прямая линия инженера (развёртывание под ключ): +7 778 560 41 42\n\n"
        f"<i>Возврат возможен в течение 24 часов по запросу администратору.</i>",
        parse_mode="HTML"
    )


@dp.message(F.text & ~F.text.startswith("/"))
async def catch_lead_msg(m: types.Message):
    if m.from_user.id == ADMIN_ID: return
    uname = f"@{m.from_user.username}" if m.from_user.username else "без username"
    await bot.send_message(ADMIN_ID,
        f"💬 <b>СООБЩЕНИЕ ОТ КЛИЕНТА:</b>\n"
        f"👤 <a href=\"tg://user?id={m.from_user.id}\">{m.from_user.first_name}</a> ({uname}, ID <code>{m.from_user.id}</code>)\n"
        f"📝 <i>{m.text}</i>\n↩️ <code>/reply {m.from_user.id} </code>", parse_mode="HTML")
    await m.answer("✅ <b>Сообщение передано инженеру A18 Systems.</b>\nМы ответим вам в ближайшее время. Срочная связь: <code>+7 778 560 41 42</code>", parse_mode="HTML")

async def main():

    await bot.delete_webhook(drop_pending_updates=True)
    print("[*] Единый контроллер A18 Boss Bot запущен...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
