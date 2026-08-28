import streamlit as st
import sqlite3
import os

st.set_page_config(page_title="A18 / AntiVavilon", page_icon="📊", layout="wide")

st.title("📊 Панель управления A18 / AntiVavilon")
st.caption("Автономный аналитический контур B2B-учета")

db_path = os.path.expanduser('~/AntiVavilon/data/mustang_depot.db')

def load_data():
    if not os.path.exists(db_path):
        return []
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT id, timestamp, amount, category, comment FROM cash_ledger ORDER BY id DESC")
    rows = cursor.fetchall()
    conn.close()
    return rows

rows = load_data()

if not rows:
    st.warning("⚠️ База данных пока пуста или файл не найден.")
else:
    total_income = sum(r[2] for r in rows if r[2] > 0)
    total_expense = sum(r[2] for r in rows if r[2] < 0)
    net_profit = sum(r[2] for r in rows)

    col1, col2, col3 = st.columns(3)
    col1.metric("🟢 Всего доходов", f"{total_income:,.2f} KZT")
    col2.metric("🔴 Всего расходов", f"{total_expense:,.2f} KZT")
    col3.metric("💎 Чистый баланс", f"{net_profit:,.2f} KZT")

    st.divider()

    st.subheader("📋 Последние проводки")
    formatted_data = [
        {"ID": r[0], "Дата": r[1], "Сумма (KZT)": r[2], "Категория": r[3], "Комментарий": r[4]}
        for r in rows
    ]
    st.dataframe(formatted_data, use_container_width=True)

# Блок консолидированного рискового анализа A18
st.divider()
st.subheader("🛡 Консолидированный риск-анализ инфраструктуры (A18 Core)")

def load_risk_data():
    if not os.path.exists(db_path):
        return []
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT sector, total_objects, total_value_kzt_m, avg_risk_pct FROM v_a18_consolidated_risk_pnl")
    data = cursor.fetchall()
    conn.close()
    return data

risk_rows = load_risk_data()
if risk_rows:
    col_a, col_b = st.columns(2)
    for r in risk_rows:
        sector, count, val, risk = r
        if "CHP" in sector:
            col_a.metric("♨️ ТЭЦ и Теплосети", f"{val:,.1f}M ₸", f"Риск: {risk:.1f}%")
        else:
            col_b.metric("✈️ Авиахабы (SLA)", f"{val:,.1f}M ₸", f"Риск превышения: {risk:.1f}%", delta_color="inverse")
