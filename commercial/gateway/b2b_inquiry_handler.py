#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
A18 Systems — B2B Lead Qualifier & Processor
Сохраняет квалифицированные лиды в локальный контур без сторонних облаков.
"""
import csv
import os
import sys
from datetime import datetime

LEADS_FILE = os.path.expanduser("~/AntiVavilon/data/b2b_leads.csv")

def record_lead(company_type, pain_point, pilot_readiness, contact_handle):
    os.makedirs(os.path.dirname(LEADS_FILE), exist_ok=True)
    file_exists = os.path.isfile(LEADS_FILE)
    
    with open(LEADS_FILE, mode="a", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(["timestamp", "sector", "pain_point", "pilot_ready", "contact", "status"])
            
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        writer.writerow([timestamp, company_type, pain_point, pilot_readiness, contact_handle, "NEW_LEAD"])
        
    print(f"[A18-LEAD] Зафиксирован B2B-контакт: {contact_handle} ({company_type})")

if __name__ == "__main__":
    if len(sys.argv) >= 5:
        record_lead(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4])
    else:
        print("Использование: b2b_inquiry_handler.py <сектор> <проблема> <готовность_пилота> <контакт>")
