import os
import pandas as pd
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.chart import BarChart, Reference, PieChart

def main():
    print("--- Phase 3: Building Credit Portfolio Dashboard ---")
    
    # 1. Load data from Phase 2
    data_path = "data/loan_applicants_with_pd.csv"
    if not os.path.exists(data_path):
        raise FileNotFoundError(f"Data file not found at {data_path}. Please run Phase 2 first.")
        
    df = pd.read_csv(data_path)
    
    # 2. Sort by Expected Loss descending (calculated in pandas for sorting order)
    # Expected Loss = PD * LGD * EAD (LGD = 45%, EAD = Loan_Amount_Requested)
    df['Expected_Loss_Temp'] = df['Predicted_PD'] * 0.45 * df['Loan_Amount_Requested']
    df = df.sort_values(by='Expected_Loss_Temp', ascending=False).reset_index(drop=True)
    df = df.drop(columns=['Expected_Loss_Temp'])
    
    n_applicants = len(df)
    print(f"Sorted {n_applicants} applicants by Expected Loss descending.")
    
    # 3. Create Workbook
    wb = openpyxl.Workbook()
    
    # Define styles
    font_family = "Segoe UI"
    title_font = Font(name=font_family, size=16, bold=True, color="1F497D")
    section_font = Font(name=font_family, size=12, bold=True, color="1F497D")
    header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
    header_font = Font(name=font_family, size=10, bold=True, color="FFFFFF")
    cell_font = Font(name=font_family, size=10)
    cell_bold_font = Font(name=font_family, size=10, bold=True)
    kpi_title_font = Font(name=font_family, size=9, bold=True, color="595959")
    kpi_val_font = Font(name=font_family, size=16, bold=True, color="1F497D")
    kpi_fill = PatternFill(start_color="F2F5F9", end_color="F2F5F9", fill_type="solid")
    
    border_thin = Border(
        left=Side(style='thin', color='D9D9D9'),
        right=Side(style='thin', color='D9D9D9'),
        top=Side(style='thin', color='D9D9D9'),
        bottom=Side(style='thin', color='D9D9D9')
    )
    border_double_bottom = Border(
        left=Side(style='thin', color='D9D9D9'),
        right=Side(style='thin', color='D9D9D9'),
        top=Side(style='thin', color='D9D9D9'),
        bottom=Side(style='double', color='1F497D')
    )
    
    # Sheet 1: Dashboard (First tab)
    ws_dashboard = wb.active
    ws_dashboard.title = "Dashboard"
    ws_dashboard.views.sheetView[0].showGridLines = True
    
    # Sheet 2: Scorecard_Rules (Third tab)
    ws_rules = wb.create_sheet("Scorecard_Rules")
    ws_rules.views.sheetView[0].showGridLines = True
    
    # Sheet 3: Loan_Applicants (Second tab)
    ws_data = wb.create_sheet("Loan_Applicants", index=1)
    ws_data.views.sheetView[0].showGridLines = True

    # ==========================================
    # POPULATE SCORECARD RULES
    # ==========================================
    ws_rules["A1"] = "Weighted Scorecard Reference Lookup Tables"
    ws_rules["A1"].font = title_font
    
    # Global LGD setting
    ws_rules["P3"] = "Portfolio LGD"
    ws_rules["P3"].font = Font(name=font_family, size=10, bold=True, color="1F497D")
    ws_rules["Q3"] = 0.45
    ws_rules["Q3"].font = cell_bold_font
    ws_rules["Q3"].number_format = '0%'
    ws_rules["Q3"].border = border_thin
    ws_rules["Q3"].alignment = Alignment(horizontal="center")
    
    # Scorecard tables
    credit_bands = [(0, 10), (580, 30), (620, 55), (660, 80), (720, 100)]
    dti_bands = [(0.0, 100), (0.20, 80), (0.35, 55), (0.45, 30), (0.55, 10)]
    ltv_bands = [(0.0, 100), (0.60, 80), (0.80, 55), (1.00, 30), (1.20, 10)]
    emp_bands = [("Unemployed", 10), ("Self-Employed", 60), ("Employed", 100)]
    grade_bands = [(0, "High"), (45, "Medium"), (75, "Low")]

    ws_rules["A3"] = "Credit Score Bands"; ws_rules["A4"] = "Min Score"; ws_rules["B4"] = "Points"
    ws_rules["D3"] = "DTI Bands"; ws_rules["D4"] = "Min DTI"; ws_rules["E4"] = "Points"
    ws_rules["G3"] = "LTV Bands"; ws_rules["G4"] = "Min LTV"; ws_rules["H4"] = "Points"
    ws_rules["J3"] = "Employment Status"; ws_rules["J4"] = "Status"; ws_rules["K4"] = "Points"
    ws_rules["M3"] = "Risk Grade Mapping"; ws_rules["M4"] = "Min Score"; ws_rules["N4"] = "Grade"

    # Write tables
    for idx, (val, pts) in enumerate(credit_bands, start=5):
        ws_rules[f"A{idx}"] = val; ws_rules[f"B{idx}"] = pts
    for idx, (val, pts) in enumerate(dti_bands, start=5):
        ws_rules[f"D{idx}"] = val; ws_rules[f"E{idx}"] = pts; ws_rules[f"D{idx}"].number_format = '0%'
    for idx, (val, pts) in enumerate(ltv_bands, start=5):
        ws_rules[f"G{idx}"] = val; ws_rules[f"H{idx}"] = pts; ws_rules[f"G{idx}"].number_format = '0%'
    for idx, (val, pts) in enumerate(emp_bands, start=5):
        ws_rules[f"J{idx}"] = val; ws_rules[f"K{idx}"] = pts
    for idx, (val, pts) in enumerate(grade_bands, start=5):
        ws_rules[f"M{idx}"] = val; ws_rules[f"N{idx}"] = pts

    # Format rules
    for col in ["A", "B", "D", "E", "G", "H", "J", "K", "M", "N"]:
        ws_rules[f"{col}4"].fill = header_fill
        ws_rules[f"{col}4"].font = header_font
        ws_rules[f"{col}4"].alignment = Alignment(horizontal="center")
        
        max_r = 7 if col in ["J", "M", "N"] else 9
        for r in range(5, max_r + 1):
            cell = ws_rules[f"{col}{r}"]
            cell.font = cell_font
            cell.border = border_thin
            cell.alignment = Alignment(horizontal="center")

    # Column widths rules sheet
    for col in ws_rules.columns:
        col_letter = get_column_letter(col[0].column)
        ws_rules.column_dimensions[col_letter].width = 15
    ws_rules.column_dimensions['A'].width = 18
    ws_rules.column_dimensions['D'].width = 18
    ws_rules.column_dimensions['G'].width = 18
    ws_rules.column_dimensions['J'].width = 18
    ws_rules.column_dimensions['M'].width = 18

    # ==========================================
    # POPULATE UNDERWRITING DATA SHEET (Sorted)
    # ==========================================
    ws_data["A1"] = "Credit Risk Portfolio - Underwriting Database"
    ws_data["A1"].font = title_font
    ws_data["A2"] = "Database sorted by Expected Loss (EL) descending. LGD, EAD, and EL are calculated via live Excel formulas."
    ws_data["A2"].font = Font(name=font_family, size=10, italic=True, color="595959")
    
    headers = [
        "Applicant ID", "Annual Income", "Existing Annual Debt", "Credit History (Years)",
        "Credit Score", "Loan Amount Requested", "Collateral Value", "Employment Status",
        "Loan Purpose", "Default Flag", "DTI Ratio", "LTV Ratio", "Interest Coverage Ratio",
        "Credit Score Points", "DTI Points", "LTV Points", "Employment Points",
        "Total Risk Score", "Risk Grade", "Predicted PD", "LGD", "EAD (Exposure)", "Expected Loss (EL)"
    ]
    
    for c_idx, header in enumerate(headers, start=1):
        cell = ws_data.cell(row=4, column=c_idx)
        cell.value = header
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        
    ws_data.row_dimensions[4].height = 28
    
    # Write rows
    for i, row in df.iterrows():
        r_idx = i + 5
        
        ws_data.cell(row=r_idx, column=1, value=row['Applicant_ID'])
        ws_data.cell(row=r_idx, column=2, value=row['Income'])
        ws_data.cell(row=r_idx, column=3, value=row['Existing_Debt'])
        ws_data.cell(row=r_idx, column=4, value=row['Credit_History_Years'])
        ws_data.cell(row=r_idx, column=5, value=row['Credit_Score'])
        ws_data.cell(row=r_idx, column=6, value=row['Loan_Amount_Requested'])
        ws_data.cell(row=r_idx, column=7, value=row['Collateral_Value'])
        ws_data.cell(row=r_idx, column=8, value=row['Employment_Status'])
        ws_data.cell(row=r_idx, column=9, value=row['Loan_Purpose'])
        ws_data.cell(row=r_idx, column=10, value=row['Default_Flag'])
        
        # Formulas
        ws_data.cell(row=r_idx, column=11, value=f"=(C{r_idx}+PMT(0.08,5,-F{r_idx}))/B{r_idx}")
        ws_data.cell(row=r_idx, column=12, value=f"=F{r_idx}/G{r_idx}")
        ws_data.cell(row=r_idx, column=13, value=f"=B{r_idx}/(C{r_idx}*0.05+F{r_idx}*0.08)")
        ws_data.cell(row=r_idx, column=14, value=f"=VLOOKUP(E{r_idx},Scorecard_Rules!$A$5:$B$9,2,TRUE)")
        ws_data.cell(row=r_idx, column=15, value=f"=VLOOKUP(K{r_idx},Scorecard_Rules!$D$5:$E$9,2,TRUE)")
        ws_data.cell(row=r_idx, column=16, value=f"=VLOOKUP(L{r_idx},Scorecard_Rules!$G$5:$H$9,2,TRUE)")
        ws_data.cell(row=r_idx, column=17, value=f"=VLOOKUP(H{r_idx},Scorecard_Rules!$J$5:$K$7,2,FALSE)")
        ws_data.cell(row=r_idx, column=18, value=f"=0.4*N{r_idx}+0.3*O{r_idx}+0.2*P{r_idx}+0.1*Q{r_idx}")
        ws_data.cell(row=r_idx, column=19, value=f"=VLOOKUP(R{r_idx},Scorecard_Rules!$M$5:$N$7,2,TRUE)")
        
        # Predicted PD (from python model)
        ws_data.cell(row=r_idx, column=20, value=row['Predicted_PD'])
        
        # LGD referencing Scorecard_Rules global LGD cell
        ws_data.cell(row=r_idx, column=21, value=f"=Scorecard_Rules!$Q$3")
        
        # EAD = Loan_Amount_Requested
        ws_data.cell(row=r_idx, column=22, value=f"=F{r_idx}")
        
        # EL = PD * LGD * EAD
        ws_data.cell(row=r_idx, column=23, value=f"=T{r_idx}*U{r_idx}*V{r_idx}")

    # Formatting loop data sheet
    d_rows = range(5, n_applicants + 5)
    even_fill = PatternFill(start_color="F9FAFB", end_color="F9FAFB", fill_type="solid")
    odd_fill = PatternFill(start_color="FFFFFF", end_color="FFFFFF", fill_type="solid")
    
    # Conditional formatting styles
    low_risk_fill = PatternFill(start_color="E2EFDA", end_color="E2EFDA", fill_type="solid")
    low_risk_font = Font(name=font_family, size=10, color="375623", bold=True)
    med_risk_fill = PatternFill(start_color="FFF2CC", end_color="FFF2CC", fill_type="solid")
    med_risk_font = Font(name=font_family, size=10, color="D66000", bold=True)
    high_risk_fill = PatternFill(start_color="FCE4D6", end_color="FCE4D6", fill_type="solid")
    high_risk_font = Font(name=font_family, size=10, color="C00000", bold=True)

    for r in d_rows:
        ws_data.row_dimensions[r].height = 20
        z_fill = even_fill if r % 2 == 0 else odd_fill
        
        for c in range(1, 24):
            cell = ws_data.cell(row=r, column=c)
            cell.font = cell_font
            cell.border = border_thin
            cell.fill = z_fill
            
            # Formats
            if c == 1:
                cell.alignment = Alignment(horizontal="center")
            elif c in [2, 3, 6, 7, 22, 23]: # Currencies (EAD and EL included)
                cell.number_format = '"$"#,##0'
                cell.alignment = Alignment(horizontal="right")
            elif c in [4, 5, 10]:
                cell.number_format = '0'
                cell.alignment = Alignment(horizontal="right" if c != 10 else "center")
            elif c in [8, 9]:
                cell.alignment = Alignment(horizontal="left")
            elif c in [11, 12, 20, 21]: # Percentages (PD and LGD included)
                cell.number_format = '0.0%'
                cell.alignment = Alignment(horizontal="right")
            elif c == 13:
                cell.number_format = '0.00'
                cell.alignment = Alignment(horizontal="right")
            elif c in [14, 15, 16, 17]:
                cell.number_format = '0'
                cell.alignment = Alignment(horizontal="center")
            elif c == 18:
                cell.number_format = '0.0'
                cell.alignment = Alignment(horizontal="center")
                cell.font = cell_bold_font
            elif c == 19:
                cell.alignment = Alignment(horizontal="center")
                cell.font = cell_bold_font

    # Add conditional formatting to main data sheet
    from openpyxl.formatting.rule import CellIsRule
    ws_data.conditional_formatting.add(f"S5:S{n_applicants+4}", CellIsRule(operator='equal', formula=['"High"'], fill=high_risk_fill, font=high_risk_font))
    ws_data.conditional_formatting.add(f"S5:S{n_applicants+4}", CellIsRule(operator='equal', formula=['"Medium"'], fill=med_risk_fill, font=med_risk_font))
    ws_data.conditional_formatting.add(f"S5:S{n_applicants+4}", CellIsRule(operator='equal', formula=['"Low"'], fill=low_risk_fill, font=low_risk_font))
    ws_data.conditional_formatting.add(f"J5:J{n_applicants+4}", CellIsRule(operator='equal', formula=['1'], fill=high_risk_fill, font=high_risk_font))

    # Adjust widths for data sheet
    for col in ws_data.columns:
        col_letter = get_column_letter(col[0].column)
        ws_data.column_dimensions[col_letter].width = 14
    ws_data.column_dimensions['A'].width = 14
    ws_data.column_dimensions['C'].width = 18
    ws_data.column_dimensions['F'].width = 18
    ws_data.column_dimensions['H'].width = 18
    ws_data.column_dimensions['I'].width = 18
    ws_data.column_dimensions['M'].width = 16
    ws_data.column_dimensions['V'].width = 18
    ws_data.column_dimensions['W'].width = 18

    # ==========================================
    # BUILD DASHBOARD SHEET
    # ==========================================
    ws_dashboard["B2"] = "Credit Risk Portfolio - Underwriting Dashboard"
    ws_dashboard["B2"].font = title_font
    ws_dashboard["B3"] = "Dynamic credit portfolio analytics, concentrations, and top risk exposures."
    ws_dashboard["B3"].font = Font(name=font_family, size=10, italic=True, color="595959")
    
    # 1. KPI Blocks
    # Portfolio Exposure (EAD)
    ws_dashboard["B5"] = "Total Portfolio Exposure"
    ws_dashboard["B5"].font = kpi_title_font; ws_dashboard["B5"].fill = kpi_fill; ws_dashboard["B5"].alignment = Alignment(horizontal="center")
    ws_dashboard["B6"] = "=SUM(Loan_Applicants!F5:F179)"
    ws_dashboard["B6"].font = kpi_val_font; ws_dashboard["B6"].fill = kpi_fill; ws_dashboard["B6"].alignment = Alignment(horizontal="center")
    ws_dashboard["B6"].number_format = '"$"#,##0'
    ws_dashboard["B5"].border = Border(left=Side(style='thin', color='B0C4DE'), top=Side(style='thin', color='B0C4DE'), right=Side(style='thin', color='B0C4DE'))
    ws_dashboard["B6"].border = Border(left=Side(style='thin', color='B0C4DE'), bottom=Side(style='thin', color='B0C4DE'), right=Side(style='thin', color='B0C4DE'))

    # Total Expected Loss (EL)
    ws_dashboard["D5"] = "Total Expected Loss (EL)"
    ws_dashboard["D5"].font = kpi_title_font; ws_dashboard["D5"].fill = kpi_fill; ws_dashboard["D5"].alignment = Alignment(horizontal="center")
    ws_dashboard["D6"] = "=SUM(Loan_Applicants!W5:W179)"
    ws_dashboard["D6"].font = kpi_val_font; ws_dashboard["D6"].fill = kpi_fill; ws_dashboard["D6"].alignment = Alignment(horizontal="center")
    ws_dashboard["D6"].number_format = '"$"#,##0'
    ws_dashboard["D5"].border = Border(left=Side(style='thin', color='B0C4DE'), top=Side(style='thin', color='B0C4DE'), right=Side(style='thin', color='B0C4DE'))
    ws_dashboard["D6"].border = Border(left=Side(style='thin', color='B0C4DE'), bottom=Side(style='thin', color='B0C4DE'), right=Side(style='thin', color='B0C4DE'))

    # Portfolio EL Rate
    ws_dashboard["F5"] = "Portfolio EL Rate"
    ws_dashboard["F5"].font = kpi_title_font; ws_dashboard["F5"].fill = kpi_fill; ws_dashboard["F5"].alignment = Alignment(horizontal="center")
    ws_dashboard["F6"] = "=D6/B6"
    ws_dashboard["F6"].font = kpi_val_font; ws_dashboard["F6"].fill = kpi_fill; ws_dashboard["F6"].alignment = Alignment(horizontal="center")
    ws_dashboard["F6"].number_format = '0.00%'
    ws_dashboard["F5"].border = Border(left=Side(style='thin', color='B0C4DE'), top=Side(style='thin', color='B0C4DE'), right=Side(style='thin', color='B0C4DE'))
    ws_dashboard["F6"].border = Border(left=Side(style='thin', color='B0C4DE'), bottom=Side(style='thin', color='B0C4DE'), right=Side(style='thin', color='B0C4DE'))

    # Average Portfolio PD
    ws_dashboard["H5"] = "Average Borrower PD"
    ws_dashboard["H5"].font = kpi_title_font; ws_dashboard["H5"].fill = kpi_fill; ws_dashboard["H5"].alignment = Alignment(horizontal="center")
    ws_dashboard["H6"] = "=AVERAGE(Loan_Applicants!T5:T179)"
    ws_dashboard["H6"].font = kpi_val_font; ws_dashboard["H6"].fill = kpi_fill; ws_dashboard["H6"].alignment = Alignment(horizontal="center")
    ws_dashboard["H6"].number_format = '0.0%'
    ws_dashboard["H5"].border = Border(left=Side(style='thin', color='B0C4DE'), top=Side(style='thin', color='B0C4DE'), right=Side(style='thin', color='B0C4DE'))
    ws_dashboard["H6"].border = Border(left=Side(style='thin', color='B0C4DE'), bottom=Side(style='thin', color='B0C4DE'), right=Side(style='thin', color='B0C4DE'))

    # 2. Risk Concentration Table
    ws_dashboard["B8"] = "Risk Concentration Analysis"
    ws_dashboard["B8"].font = section_font
    
    conc_headers = ["Risk Grade", "Loan Count", "% of Count", "Total Exposure", "% of Exposure", "Average PD", "Expected Loss"]
    for c_idx, header in enumerate(conc_headers, start=2): # Col B to H
        cell = ws_dashboard.cell(row=9, column=c_idx, value=header)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        
    grades = ["Low", "Medium", "High"]
    for i, g in enumerate(grades):
        r_idx = i + 10
        ws_dashboard.cell(row=r_idx, column=2, value=g).font = cell_bold_font
        ws_dashboard.cell(row=r_idx, column=3, value=f'=COUNTIF(Loan_Applicants!$S$5:$S$179,"{g}")')
        ws_dashboard.cell(row=r_idx, column=4, value=f"=C{r_idx}/$C$13")
        ws_dashboard.cell(row=r_idx, column=5, value=f'=SUMIF(Loan_Applicants!$S$5:$S$179,"{g}",Loan_Applicants!$F$5:$F$179)')
        ws_dashboard.cell(row=r_idx, column=6, value=f"=E{r_idx}/$E$13")
        ws_dashboard.cell(row=r_idx, column=7, value=f'=AVERAGEIF(Loan_Applicants!$S$5:$S$179,"{g}",Loan_Applicants!$T$5:$T$179)')
        ws_dashboard.cell(row=r_idx, column=8, value=f'=SUMIF(Loan_Applicants!$S$5:$S$179,"{g}",Loan_Applicants!$W$5:$W$179)')

    # Total row Risk Concentration
    tot_row = 13
    ws_dashboard.cell(row=tot_row, column=2, value="Total").font = cell_bold_font
    ws_dashboard.cell(row=tot_row, column=3, value="=SUM(C10:C12)")
    ws_dashboard.cell(row=tot_row, column=4, value="=SUM(D10:D12)")
    ws_dashboard.cell(row=tot_row, column=5, value="=SUM(E10:E12)")
    ws_dashboard.cell(row=tot_row, column=6, value="=SUM(F10:F12)")
    ws_dashboard.cell(row=tot_row, column=7, value="=AVERAGE(Loan_Applicants!$T$5:$T$179)")
    ws_dashboard.cell(row=tot_row, column=8, value="=SUM(H10:H12)")

    # Format Risk Concentration table
    for r in range(10, 14):
        border_to_apply = border_double_bottom if r == 13 else border_thin
        for c in range(2, 9):
            cell = ws_dashboard.cell(row=r, column=c)
            cell.border = border_to_apply
            if r == 13:
                cell.font = cell_bold_font
            else:
                cell.font = cell_font
            
            # Formats
            if c == 2:
                cell.alignment = Alignment(horizontal="left")
            elif c in [3, 7]: # Count (Integer) & PD (Percent)
                cell.number_format = '0' if c == 3 else '0.0%'
                cell.alignment = Alignment(horizontal="right" if c == 7 else "center")
            elif c in [4, 6]: # Percentages of total
                cell.number_format = '0.0%'
                cell.alignment = Alignment(horizontal="right")
            elif c in [5, 8]: # Exposure & EL (Currency)
                cell.number_format = '"$"#,##0'
                cell.alignment = Alignment(horizontal="right")

    # 3. Top 10 Riskiest Accounts Table
    ws_dashboard["B15"] = "Top 10 Riskiest Accounts (Sorted by Expected Loss)"
    ws_dashboard["B15"].font = section_font
    
    top_headers = ["Rank", "Applicant ID", "Risk Grade", "Credit Score", "Predicted PD", "Exposure (EAD)", "Expected Loss (EL)"]
    for c_idx, header in enumerate(top_headers, start=2): # Col B to H
        cell = ws_dashboard.cell(row=16, column=c_idx, value=header)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

    # Link to first 10 rows of sorted Loan_Applicants sheet
    for r in range(1, 11):
        r_idx = r + 16 # Row 17 to 26
        data_row_idx = r + 4 # row 5 to 14 in Loan_Applicants
        
        ws_dashboard.cell(row=r_idx, column=2, value=r)
        ws_dashboard.cell(row=r_idx, column=3, value=f"=Loan_Applicants!A{data_row_idx}")
        ws_dashboard.cell(row=r_idx, column=4, value=f"=Loan_Applicants!S{data_row_idx}")
        ws_dashboard.cell(row=r_idx, column=5, value=f"=Loan_Applicants!E{data_row_idx}")
        ws_dashboard.cell(row=r_idx, column=6, value=f"=Loan_Applicants!T{data_row_idx}")
        ws_dashboard.cell(row=r_idx, column=7, value=f"=Loan_Applicants!F{data_row_idx}")
        ws_dashboard.cell(row=r_idx, column=8, value=f"=Loan_Applicants!W{data_row_idx}")

    # Format Top 10 table
    for r in range(17, 27):
        for c in range(2, 9):
            cell = ws_dashboard.cell(row=r, column=c)
            cell.border = border_thin
            cell.font = cell_font
            
            if c in [2, 3, 4]:
                cell.alignment = Alignment(horizontal="center")
                if c == 4: # Risk Grade styling bold
                    cell.font = cell_bold_font
            elif c == 5:
                cell.number_format = '0'
                cell.alignment = Alignment(horizontal="right")
            elif c == 6:
                cell.number_format = '0.0%'
                cell.alignment = Alignment(horizontal="right")
            elif c in [7, 8]:
                cell.number_format = '"$"#,##0'
                cell.alignment = Alignment(horizontal="right")

    # Column widths for Dashboard
    ws_dashboard.column_dimensions['A'].width = 3
    ws_dashboard.column_dimensions['B'].width = 18  # KPI / Risk Grade / Rank
    ws_dashboard.column_dimensions['C'].width = 14  # Loan Count / Applicant ID
    ws_dashboard.column_dimensions['D'].width = 14  # % of Count / Risk Grade
    ws_dashboard.column_dimensions['E'].width = 18  # Total Exposure / Credit Score
    ws_dashboard.column_dimensions['F'].width = 16  # % of Exposure / Predicted PD
    ws_dashboard.column_dimensions['G'].width = 18  # Average PD / Exposure (EAD)
    ws_dashboard.column_dimensions['H'].width = 18  # Expected Loss / Expected Loss (EL)

    # ==========================================
    # INSERT NATIVE EXCEL CHARTS
    # ==========================================
    # Chart 1: Risk Grade Distribution
    chart1 = BarChart()
    chart1.type = "col"
    chart1.style = 10
    chart1.title = "Number of Loans by Risk Grade"
    chart1.y_axis.title = "Number of Loans"
    chart1.x_axis.title = "Risk Grade"
    
    # We reference Dashboard C9 (header) to C12 (last data row)
    data1 = Reference(ws_dashboard, min_col=3, min_row=9, max_row=12)
    cats1 = Reference(ws_dashboard, min_col=2, min_row=10, max_row=12)
    chart1.add_data(data1, titles_from_data=True)
    chart1.set_categories(cats1)
    chart1.legend = None
    chart1.width = 14
    chart1.height = 6.8
    ws_dashboard.add_chart(chart1, "J4")

    # Chart 2: Exposure Concentration
    chart2 = PieChart()
    chart2.title = "Exposure Concentration by Risk Grade"
    
    # We reference Dashboard E9 (header) to E12 (last data row)
    data2 = Reference(ws_dashboard, min_col=5, min_row=9, max_row=12)
    cats2 = Reference(ws_dashboard, min_col=2, min_row=10, max_row=12)
    chart2.add_data(data2, titles_from_data=True)
    chart2.set_categories(cats2)
    chart2.width = 14
    chart2.height = 6.8
    ws_dashboard.add_chart(chart2, "J16")
    
    # Save Workbook
    portfolio_excel_path = "excel/loan_applicants_portfolio.xlsx"
    wb.save(portfolio_excel_path)
    print(f"Successfully generated dynamic dashboard in {portfolio_excel_path}")
    print("Phase 3 Execution complete!")

if __name__ == "__main__":
    main()
