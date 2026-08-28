import os
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

pdf_path = "/data/data/com.termux/files/home/AntiVavilon/A18_COMMERCIAL_OFFER_EN.pdf"

doc = SimpleDocTemplate(pdf_path, pagesize=letter,
                        rightMargin=36, leftMargin=36, topMargin=36, bottomMargin=36)

styles = getSampleStyleSheet()

# Кастомные стили
title_style = ParagraphStyle('TitleStyle', parent=styles['Heading1'], fontName='Helvetica-Bold', fontSize=18, textColor=colors.HexColor('#0f172a'), spaceAfter=4)
subtitle_style = ParagraphStyle('SubTitleStyle', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=9, textColor=colors.HexColor('#2563eb'), spaceAfter=15)
h2_style = ParagraphStyle('H2Style', parent=styles['Heading2'], fontName='Helvetica-Bold', fontSize=12, textColor=colors.HexColor('#0f172a'), spaceBefore=10, spaceAfter=6)
body_style = ParagraphStyle('BodyStyle', parent=styles['Normal'], fontName='Helvetica', fontSize=9.5, leading=13, textColor=colors.HexColor('#334155'))
box_style = ParagraphStyle('BoxStyle', parent=styles['Normal'], fontName='Helvetica-Oblique', fontSize=9, leading=12, textColor=colors.HexColor('#1e40af'))

story = []

# Заголовок
story.append(Paragraph("A18 HUMAN RELIABILITY", title_style))
story.append(Paragraph("GLOBAL COMMERCIAL OFFER & EXECUTIVE SUMMARY • v1.0", subtitle_style))
story.append(Spacer(1, 10))

# Секция 1
story.append(Paragraph("1. CORE VALUE PROPOSITION", h2_style))
story.append(Paragraph("Up to <b>80% of transport delays and operational incidents</b> are caused by cumulative fatigue, tight rest intervals, and human error—not equipment failure.", body_style))
story.append(Spacer(1, 6))

principle_text = Paragraph("<b>The A18 Principle:</b> We do not judge individuals or make medical diagnoses. We manage and optimize <b>work conditions and shift schedules</b> where human error becomes mathematically improbable.", box_style)
t = Table([[principle_text]], colWidths=[520])
t.setStyle(TableStyle([
    ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#eff6ff')),
    ('BOX', (0,0), (-1,-1), 1, colors.HexColor('#bfdbfe')),
    ('PADDING', (0,0), (-1,-1), 8),
]))
story.append(t)
story.append(Spacer(1, 12))

# Секция 2
story.append(Paragraph("2. GLOBAL FIRST CONTACT PITCH (LINKEDIN / EMAIL)", h2_style))
pitch_text = Paragraph("<b>Subject: Eliminating Shift Fatigue Risks at [Company Name]</b><br/><br/>Hello [Name],<br/><br/>I am Sergey Davydov from <b>A18.SYSTEMS</b>.<br/>We have engineered <b>A18 Human Reliability</b>—a system designed to eliminate shift fatigue risks in logistics and transport before incidents occur.<br/><br/><b>Key Benefits:</b><br/>• <b>Automated Risk Analysis:</b> Real-time Risk_fatigue calculations.<br/>• <b>15-Second Telegram Check:</b> Frictionless daily readiness self-reports.<br/>• <b>Executive Summary:</b> Daily 1-page C-level report in Telegram.<br/><br/>We are ready to deploy a <b>30-day trial</b> on a pilot fleet within 24 hours.<br/><br/>Best regards,<br/><b>Sergey Davydov | A18.SYSTEMS</b>", body_style)

t_pitch = Table([[pitch_text]], colWidths=[520])
t_pitch.setStyle(TableStyle([
    ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#f8fafc')),
    ('BOX', (0,0), (-1,-1), 1, colors.HexColor('#cbd5e1')),
    ('PADDING', (0,0), (-1,-1), 10),
]))
story.append(t_pitch)
story.append(Spacer(1, 12))

# Секция 3
story.append(Paragraph("3. 30-DAY PILOT FRAMEWORK", h2_style))
story.append(Paragraph("<b>Stage 1 (Days 1–7):</b> Baseline Data Collection & Schedule Risk Profiling<br/><b>Stage 2 (Days 8–20):</b> Intervention & Readiness Protocol Deployment<br/><b>Stage 3 (Days 21–30):</b> Delta Risk Scorecard & ROI Assessment", body_style))

# Сборка PDF
doc.build(story)
print("✅ A18_COMMERCIAL_OFFER_EN.pdf successfully generated via ReportLab!")
