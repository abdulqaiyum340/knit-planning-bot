import os
import datetime
import pandas as pd
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

def generate_pdf_report(excel_path, output_pdf_path):
    df = pd.read_excel(excel_path, sheet_name="DPR_Master")
    
    doc = SimpleDocTemplate(
        output_pdf_path,
        pagesize=letter,
        rightMargin=30,
        leftMargin=30,
        topMargin=30,
        bottomMargin=30
    )
    
    story = []
    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontSize=18,
        textColor=colors.HexColor("#1A365D"),
        spaceAfter=6
    )
    
    sub_style = ParagraphStyle(
        'DocSub',
        parent=styles['Normal'],
        fontSize=10,
        textColor=colors.HexColor("#4A5568"),
        spaceAfter=14
    )
    
    now_str = datetime.datetime.now().strftime("%d-%b-%Y, %I:%M %p")
    story.append(Paragraph("KNIT APPARELS — EXECUTIVE PRODUCTION & RED ALERT REPORT", title_style))
    story.append(Paragraph(f"<b>Generated:</b> {now_str} | <b>Department:</b> Central Knit Planning", sub_style))
    
    # Summary calculations
    total_lines = len(df)
    total_target = df['Planned_Daily_Target'].sum()
    total_actual = df['Actual_Output'].sum()
    avg_eff = round(df['Efficiency_Pct'].mean(), 1)
    critical_count = len(df[df['Efficiency_Pct'] < 45.0])
    
    summary_data = [
        ["Total Active Lines", "Planned Target", "Actual Output", "Avg Efficiency", "Critical Lines"],
        [f"{total_lines}", f"{total_target:,} pcs", f"{total_actual:,} pcs", f"{avg_eff}%", f"{critical_count}"]
    ]
    
    summary_table = Table(summary_data, colWidths=[110, 110, 110, 110, 110])
    summary_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#2B6CB0")),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BACKGROUND', (0, 1), (-1, 1), colors.HexColor("#EDF2F7")),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E0")),
    ]))
    
    story.append(summary_table)
    story.append(Spacer(1, 16))
    
    # Detailed Lines Table
    story.append(Paragraph("<b>Line-by-Line Production & Bottleneck Status</b>", styles['Heading2']))
    story.append(Spacer(1, 8))
    
    headers = ["Line", "Buyer", "Target", "Actual", "Eff %", "Days Left", "Status", "Bottleneck Issue"]
    table_rows = [headers]
    
    row_colors = []
    
    for idx, row in df.iterrows():
        eff = float(row["Efficiency_Pct"])
        days = int(row["Days_Left"])
        actual = int(row["Actual_Output"])
        target = int(row["Planned_Daily_Target"])
        
        status = "On Track"
        bg_color = colors.HexColor("#F0FFF4") # soft green
        
        if eff < 45.0 or (actual / target) < 0.70 or days <= 5:
            status = "CRITICAL"
            bg_color = colors.HexColor("#FFF5F5") # soft red
        elif (actual / target) < 0.85:
            status = "At Risk"
            bg_color = colors.HexColor("#FFFFF0") # soft yellow
            
        row_colors.append(bg_color)
        
        table_rows.append([
            str(row["Line"]),
            str(row["Buyer"]),
            f"{target:,}",
            f"{actual:,}",
            f"{eff}%",
            f"{days}d",
            status,
            Paragraph(str(row["Bottleneck_Note"]), styles['Normal'])
        ])
        
    line_table = Table(table_rows, colWidths=[55, 60, 50, 50, 45, 55, 65, 170])
    
    t_style = [
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#4A5568")),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 8),
        ('ALIGN', (0, 0), (-2, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E0")),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
    ]
    
    for i, bg in enumerate(row_colors):
        t_style.append(('BACKGROUND', (0, i+1), (-1, i+1), bg))
        
    line_table.setStyle(TableStyle(t_style))
    story.append(line_table)
    
    doc.build(story)
    return output_pdf_path

if __name__ == "__main__":
    pdf_path = generate_pdf_report(
        "/workspace/fbzDWC3hGJU4OPI0PYTgK86a09C2/eee4c090-14e7-451f-ae3b-0b5ec37ba055/outputs/render_deploy/knit_planning_dpr.xlsx",
        "/workspace/fbzDWC3hGJU4OPI0PYTgK86a09C2/eee4c090-14e7-451f-ae3b-0b5ec37ba055/outputs/Executive_Knit_Report.pdf"
    )
    print(f"Generated PDF report at {pdf_path}")
