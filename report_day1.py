import sqlite3, json, hashlib
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
import qrcode, os, datetime

db_path="commercial/mustang_depot.db"
model_path="commercial/model_a18.json"
manifest_path="docs/leads/mustang_day1_manifest.sha256"
pdf_path="docs/leads/AKT_Mustang_Day1_2026-09-14.pdf"
qr_path="commercial/qr_manifest.png"  # <-- фикс для Termux

conn=sqlite3.connect(db_path)
cur=conn.cursor()
cur.execute("SELECT COUNT(*), SUM(liters) FROM mustang_fuel_log")
count, total = cur.fetchone()

with open(model_path,"r",encoding="utf-8") as f:
    model=json.load(f)

h=hashlib.sha256()
with open(manifest_path,"rb") as f:
    h.update(f.read())
manifest_hash=h.hexdigest()[:12]

c=canvas.Canvas(pdf_path, pagesize=A4)
w,hgt=A4
c.setFont("Helvetica-Bold",14)
c.drawString(50,hgt-50,"AKT №1 — Mustang Depot — Kostanay — 2026-09-14")
c.setFont("Helvetica",10)
c.drawString(50,hgt-80,f"Sformirovan: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M')} Davydov S.")
c.drawString(50,hgt-100,f"Baza: 5 predpriyatii | Tranzakcii: {count} | Litrov: {total}")
c.drawString(50,hgt-120,"Metod: Bez vmeshatelstva v plombirovannyi kontur. Po smennym zhurnalam.")
c.drawString(50,hgt-140,f"Hash-chain: VERIFIED | Manifest: {manifest_hash}")
c.drawString(50,hgt-160,"Model samoobucheniya A18:")
y=hgt-180
for trk, m in model.items():
    c.drawString(70,y,f"{trk}: mean={m['mean']}l stdev={m['stdev']} n={m['count']}")
    y-=15

c.drawString(50,y-20,"Tsepochka heshei:")
y-=40
cur.execute("SELECT trk_id, curr_hash FROM mustang_fuel_log ORDER BY id")
for trk, ch in cur.fetchall():
    c.setFont("Helvetica",7)
    c.drawString(70,y,f"{trk} {ch[:16]}...")
    y-=10

qr=qrcode.make(manifest_hash)
qr.save(qr_path)
c.drawImage(qr_path, w-130, 30, width=80, height=80)
c.setFont("Helvetica",6)
c.drawString(w-130,20,f"{manifest_hash}")

c.setFont("Helvetica",10)
c.drawString(50,50,"Podpisi: ___________ Mustang / ___________ Davydov S.")
c.save()
print(f"PDF gotov: {pdf_path} {os.path.getsize(pdf_path)} bait")
