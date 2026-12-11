import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

wb = openpyxl.Workbook()

# --- TAB 1: AMFE / FMEA Register ---
ws = wb.active
ws.title = "AMFE_Pump_Skid"

headers = [
    "ID", "Subsystem", "Domain", "Failure Mode", "Root Cause / Mechanism",
    "Primary SCADA Telemetry Signature", "S (1-10)", "O (1-10)", "D (1-10)",
    "Initial RPN", "Recommended PdM / OT / NDT Action (PRL 60h & ASNT Level II)"
]

rows = [
    ["FM-01", "Drive-End Bearing", "Mechanical PdM", "Inner/outer race spalling & lubrication breakdown",
     "Cyclic fatigue, contaminated grease, or shaft misalignment",
     "vib_casing_rms_g > 2.55 g + temp_bearing_de_c > 55 °C", 8, 6, 6, "=G2*H2*I2",
     "Isolation Forest early alert; ultrasonic/vibration spectrum check (ASNT NDT); LOTO regreasing/bearing swap"],
    ["FM-02", "Mechanical Seal & Impeller", "Hydraulic PdM", "Pump cavitation & seal face thermal dry-running",
     "Suction strainer blockage or low NPSH margin",
     "pressure_discharge_bar drop (< 35 bar) + flow_rate_lpm oscillation + vib_casing_rms_g spike", 9, 5, 6, "=G3*H3*I3",
     "Trigger low-flow interlock; acoustic cavitation inspection; clean suction strainer under LOTO"],
    ["FM-03", "Hydraulic Oil Cooler", "Thermal PdM", "Heat exchanger fouling & viscosity degradation",
     "Scale buildup or cooling fan degradation reducing heat rejection",
     "temp_hydraulic_oil_c > 54 °C + gradual temp_bearing_nde_c rise", 7, 6, 5, "=G4*H4*I4",
     "IR thermography scan (ASNT NDT) across cooler inlet/outlet; flush cooling circuit during scheduled PM"],
    ["FM-04", "3-Phase Induction Motor", "Electrical PdM", "Stator winding turn-to-turn imbalance / phase overload",
     "Insulation aging or supply voltage unbalance",
     "motor_current_a > 84 A + temp_bearing_de_c rise without hydraulic load increase", 8, 4, 6, "=G5*H5*I5",
     "Motor current signature analysis (MCSA) & megohmmeter insulation test; verify thermal overload relay"],
    ["FM-05", "Flexible Shaft Coupling", "Mechanical PdM", "Angular/parallel misalignment & elastomer wear",
     "Thermal growth or anchor bolt loosening after maintenance recovery",
     "vib_casing_rms_g step-change immediately post-RECOVERING state", 7, 5, 5, "=G6*H6*I6",
     "Laser shaft alignment verification before restart sign-off; torque check baseplate bolts"],
    ["FM-06", "PLC Discharge Loop", "OT Cyber / Integrity", "Unauthorized PLC pressure setpoint manipulation",
     "Compromised engineering workstation or unauthenticated Modbus/OPC UA write",
     "pressure_discharge_bar abrupt step shift while flow_rate_lpm & motor_current_a decouple", 9, 3, 8, "=G7*H7*I7",
     "Cross-signal physics rule alert; lock PLC write permissions, audit OPC UA session logs & compare setpoint hash"],
    ["FM-07", "VFD Speed Reference", "OT Cyber / Integrity", "VFD frequency spoofing / sensor replay attack",
     "Man-in-the-middle injection freezing telemetry while motor speeds up",
     "motor_current_a surges (> 85 A) while vib_casing_rms_g & flow_rate_lpm remain flat/frozen", 9, 3, 9, "=G8*H8*I8",
     "Zero-variance / flatline detector + current-to-flow correlation check; isolate OT VLAN & verify VFD local HMI"],
    ["FM-08", "Non-Drive-End Bearing", "Mechanical PdM", "Bearing housing looseness / grease starvation",
     "Extended continuous duty (> 700 h MTBF run) without lubrication interval",
     "temp_bearing_nde_c > 48 °C + rising rolling Z-score slope", 6, 5, 5, "=G9*H9*I9",
     "Schedule condition-based lubrication work order in GMAO/CMMS before alarm threshold"]
]

header_fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
header_font = Font(color="FFFFFF", bold=True, size=10)
thin_border = Border(
    left=Side(style="thin", color="D9D9D9"), right=Side(style="thin", color="D9D9D9"),
    top=Side(style="thin", color="D9D9D9"), bottom=Side(style="thin", color="D9D9D9")
)

ws.append(headers)
for col_idx in range(1, len(headers) + 1):
    cell = ws.cell(row=1, column=col_idx)
    cell.fill = header_fill
    cell.font = header_font
    cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

for r_idx, row in enumerate(rows, start=2):
    ws.append(row)
    s, o, d = row[6], row[7], row[8]
    rpn_val = s * o * d
    for c_idx in range(1, len(headers) + 1):
        cell = ws.cell(row=r_idx, column=c_idx)
        cell.border = thin_border
        cell.alignment = Alignment(vertical="center", wrap_text=True)
        if c_idx in (1, 7, 8, 9, 10):
            cell.alignment = Alignment(horizontal="center", vertical="center")
        if c_idx == 10:
            cell.font = Font(bold=True)
            if rpn_val >= 200:
                cell.fill = PatternFill(start_color="F8CBAD", end_color="F8CBAD", fill_type="solid")
            elif rpn_val >= 150:
                cell.fill = PatternFill(start_color="FFE699", end_color="FFE699", fill_type="solid")

col_widths = [8, 22, 18, 34, 36, 42, 10, 10, 10, 12, 48]
for i, w in enumerate(col_widths, start=1):
    ws.column_dimensions[openpyxl.utils.get_column_letter(i)].width = w
ws.row_dimensions[1].height = 28

# --- TAB 2: Baseline Reliability KPIs ---
ws2 = wb.create_sheet(title="Baseline_KPIs")
ws2.append(["Metric", "Baseline Value (Kaggle SCADA)", "Target Post-PdM + OT Monitoring", "Engineering Basis"])
kpi_rows = [
    ["Monitored Asset", "High-Pressure Cooling & Hydraulic Pump Skid", "Same (Automotive Laser/Stamping Line)", "7 physical channels mapped from 52-sensor SCADA historian"],
    ["Total Failure Episodes", 7, "0 Unplanned Breakdowns", "Extracted from machine_status transitions across 220,320 min"],
    ["Baseline MTBF (hours)", 374.68, "> 550.00 hours (+47%)", "Mean uptime between consecutive BROKEN/RECOVERING episodes"],
    ["Baseline MTTR (hours)", 34.49, "< 12.00 hours (-65%)", "Early anomaly triage avoids 51.85 h & 139.85 h catastrophic seizures"],
    ["Inherent Availability (Ai)", "91.57%", "> 97.80%", "Ai = MTBF / (MTBF + MTTR)"]
]
for r in kpi_rows:
    ws2.append(r)
for col_idx in range(1, 5):
    c = ws2.cell(row=1, column=col_idx)
    c.fill = header_fill
    c.font = header_font
    ws2.column_dimensions[openpyxl.utils.get_column_letter(col_idx)].width = 34

wb.save("reliability/AMFE_Pump_Skid_FMEA.xlsx")
print("Saved reliability/AMFE_Pump_Skid_FMEA.xlsx successfully.")
