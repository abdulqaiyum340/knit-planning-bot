import pandas as pd
import datetime

def analyze_knit_planning(excel_path):
    df = pd.read_excel(excel_path, sheet_name="DPR_Master")
    
    red_alerts = []
    warnings = []
    on_track = []
    
    for _, row in df.iterrows():
        line = row["Line"]
        buyer = row["Buyer"]
        style = row["Style"]
        planned = int(row["Planned_Daily_Target"])
        actual = int(row["Actual_Output"])
        eff = float(row["Efficiency_Pct"])
        bal_qty = int(row["Balance_Qty"])
        days_left = int(row["Days_Left"])
        bottleneck = str(row["Bottleneck_Note"])
        
        # Calculate Required Daily Run Rate (RDRR) to hit Ex-Factory on time
        if days_left > 0:
            req_daily_output = round(bal_qty / days_left)
        else:
            req_daily_output = bal_qty
            
        shortfall_vs_target = planned - actual
        deficit_vs_required = req_daily_output - actual
        
        # Risk assessment logic
        is_critical = False
        is_warning = False
        reasons = []
        action_recommendation = ""
        
        # Rule 1: High deficit against required rate and shipment < 8 days
        if days_left <= 8 and actual < req_daily_output:
            is_critical = True
            reasons.append(f"Shipment at risk ({days_left}d left). Needed: {req_daily_output} pcs/day, producing: {actual} pcs/day.")
            
        # Rule 2: Efficiency below 45% or target achievement < 70%
        if eff < 45.0 or (actual / planned) < 0.70:
            if not is_critical:
                is_warning = True
            reasons.append(f"Low Output ({eff}% eff, {round((actual/planned)*100)}% of target).")
            
        # Recommendations generator based on garment bottle-necks
        if is_critical or is_warning:
            if "absenteeism" in bottleneck.lower() or "breakdown" in bottleneck.lower():
                action_recommendation = f"Immediate action: Allocate 2-3 floating operators from on-track lines & initiate 2 hrs OT."
            elif "changeover" in bottleneck.lower() or "learning curve" in bottleneck.lower():
                action_recommendation = f"Hourly tracking required. Assign Industrial Engineering (IE) technician for line balancing."
            elif "zipper" in bottleneck.lower() or "placket" in bottleneck.lower() or "cuff" in bottleneck.lower():
                action_recommendation = f"Station bottleneck: Set up off-line sub-assembly table for feeding pre-joined parts."
            else:
                action_recommendation = f"Increase line loading or run additional line shift to cover {bal_qty - (actual * days_left)} pcs deficit."
                
            entry = {
                "line": line,
                "buyer": buyer,
                "style": style,
                "planned": planned,
                "actual": actual,
                "efficiency": eff,
                "bal_qty": bal_qty,
                "days_left": days_left,
                "req_daily": req_daily_output,
                "reasons": reasons,
                "bottleneck": bottleneck,
                "action": action_recommendation
            }
            if is_critical:
                red_alerts.append(entry)
            else:
                warnings.append(entry)
        else:
            on_track.append({
                "line": line,
                "buyer": buyer,
                "style": style,
                "actual": actual,
                "efficiency": eff
            })
            
    return red_alerts, warnings, on_track

def generate_telegram_report(excel_path):
    reds, warns, greens = analyze_knit_planning(excel_path)
    now_str = datetime.datetime.now().strftime("%d-%b-%Y %I:%M %p")
    
    msg = f"🏭 *KNIT PLANNING — SHOP-FLOOR RED ALERT*\n"
    msg += f"📅 Report Time: `{now_str}`\n"
    msg += f"📊 Active Lines: {len(reds) + len(warns) + len(greens)} | 🔴 Critical: {len(reds)} | 🟡 At-Risk: {len(warns)} | 🟢 On-Track: {len(greens)}\n"
    msg += "━━━━━━━━━━━━━━━━━━━━━━━\n\n"
    
    if reds:
        msg += "🚨 *CRITICAL RED ALERTS (Immediate Attention)*\n"
        for r in reds:
            msg += f"• *{r['line']}* | `{r['buyer']}` - {r['style']}\n"
            msg += f"  Target: {r['planned']} | *Actual: {r['actual']}* ({r['efficiency']}% eff)\n"
            msg += f"  Ex-Fac: *{r['days_left']} days left* | Balance: {r['bal_qty']:,} pcs\n"
            msg += f"  Needed Daily: `{r['req_daily']} pcs/d` (Deficit: {r['req_daily'] - r['actual']} pcs)\n"
            msg += f"  ⚠️ Bottleneck: _{r['bottleneck']}_\n"
            msg += f"  💡 *Plan Action:* {r['action']}\n\n"
            
    if warns:
        msg += "⚠️ *AT-RISK / BOTTLENECK LINES*\n"
        for w in warns:
            msg += f"• *{w['line']}* | `{w['buyer']}` - {w['style']}\n"
            msg += f"  Target: {w['planned']} | *Actual: {w['actual']}* ({w['efficiency']}% eff)\n"
            msg += f"  Days Left: {w['days_left']}d | Bal: {w['bal_qty']:,} pcs\n"
            msg += f"  ⚠️ Issue: _{w['bottleneck']}_\n"
            msg += f"  💡 *Plan Action:* {w['action']}\n\n"
            
    msg += "━━━━━━━━━━━━━━━━━━━━━━━\n"
    msg += "🟢 *ON-TRACK LINES*\n"
    for g in greens:
        msg += f"• `{g['line']}`: {g['buyer']} ({g['actual']} pcs, {g['efficiency']}% eff)\n"
        
    return msg

if __name__ == "__main__":
    report_text = generate_telegram_report("/workspace/fbzDWC3hGJU4OPI0PYTgK86a09C2/eee4c090-14e7-451f-ae3b-0b5ec37ba055/outputs/knit_planning_dpr.xlsx")
    print(report_text)
