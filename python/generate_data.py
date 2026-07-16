import os
import numpy as np
import pandas as pd
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

def generate_synthetic_data(n_applicants=175):
    # Set seed for reproducibility
    np.random.seed(42)
    
    # 1. Generate base customer attributes
    # Log-normal distribution for annual income
    income = np.random.lognormal(mean=11.1, sigma=0.35, size=n_applicants)
    income = np.round(income / 100) * 100
    income = np.clip(income, 25000, 220000)
    
    # Employment status: Employed (80%), Self-Employed (15%), Unemployed (5%)
    employment_choices = ['Employed', 'Self-Employed', 'Unemployed']
    employment_status = np.random.choice(employment_choices, size=n_applicants, p=[0.80, 0.15, 0.05])
    
    # Adjust income downwards for unemployed applicants
    for i in range(n_applicants):
        if employment_status[i] == 'Unemployed':
            income[i] = np.round(np.random.uniform(12000, 25000) / 100) * 100
            
    # Loan purpose
    purpose_choices = ['Debt Consolidation', 'Home Improvement', 'Business', 'Education', 'Major Purchase']
    loan_purpose = np.random.choice(purpose_choices, size=n_applicants, p=[0.35, 0.25, 0.15, 0.15, 0.10])
    
    # Existing debt (annual debt payments)
    # Generated as a base DTI percentage (before new loan)
    dti_base = np.random.beta(a=2.0, b=5.0, size=n_applicants) * 0.40  # median baseline ~13%
    for i in range(n_applicants):
        if employment_status[i] == 'Unemployed':
            dti_base[i] += np.random.uniform(0.05, 0.15)
    existing_debt = np.round((income * dti_base) / 100) * 100
    
    # Credit history years
    credit_history_years = np.random.randint(2, 18, size=n_applicants) + (income / 15000).astype(int)
    credit_history_years = np.clip(credit_history_years, 2, 35)
    
    # Credit score (FICO proxy, 500-850)
    # Higher income, longer history -> higher credit score
    # Higher existing DTI -> lower credit score
    credit_score_base = 700 + (income / 12000) * 10 - (dti_base * 250) + (credit_history_years * 1.5) + np.random.normal(0, 35, size=n_applicants)
    for i in range(n_applicants):
        if employment_status[i] == 'Unemployed':
            credit_score_base[i] -= np.random.uniform(90, 150)
        elif employment_status[i] == 'Self-Employed':
            credit_score_base[i] -= np.random.uniform(15, 45)
    credit_score = np.clip(credit_score_base.astype(int), 500, 850)
    
    # Loan amount requested
    # Correlates with income
    loan_ratio = np.random.uniform(0.12, 0.40, size=n_applicants)
    loan_amount_requested = np.round((income * loan_ratio) / 500) * 500
    loan_amount_requested = np.clip(loan_amount_requested, 5000, 95000)
    
    # Collateral value (for secured calculation)
    # Generate value around 1.1x to 2.5x of loan amount requested
    collateral_mult = np.random.uniform(1.15, 2.5, size=n_applicants)
    collateral_value = np.round((loan_amount_requested * collateral_mult) / 1000) * 1000
    
    # 2. Probability of Default (PD) and Default Flag simulation
    # Amortization payment proxy (8% rate, 5-year term) -> annual PMT factor is ~0.25
    pmt_approx = loan_amount_requested * 0.25
    total_dti_approx = (existing_debt + pmt_approx) / income
    ltv_approx = loan_amount_requested / collateral_value
    
    # Logit default function:
    # Lower FICO, higher DTI, higher LTV, shorter history, self-employed/unemployed -> higher defaults
    # Adjusted offset to yield ~12% to 18% default rate
    logit = -0.018 * (credit_score - 690) + 5.5 * (total_dti_approx - 0.32) + 1.8 * (ltv_approx - 0.70) - 0.04 * (credit_history_years - 10) - 1.6
    for i in range(n_applicants):
        if employment_status[i] == 'Unemployed':
            logit[i] += 2.0
        elif employment_status[i] == 'Self-Employed':
            logit[i] += 0.5
            
    pd_prob = 1 / (1 + np.exp(-logit))
    # Add a Bernoulli trial to generate the default flag
    default_flag = (np.random.rand(n_applicants) < pd_prob).astype(int)
    
    # Let's inspect the default rate
    print(f"Dataset generated. Size: {n_applicants} rows. Default rate: {default_flag.mean():.2%}")
    
    # Create the base DataFrame
    df = pd.DataFrame({
        'Applicant_ID': [f"APP-{i+1:03d}" for i in range(n_applicants)],
        'Income': income,
        'Existing_Debt': existing_debt,
        'Credit_History_Years': credit_history_years,
        'Credit_Score': credit_score,
        'Loan_Amount_Requested': loan_amount_requested,
        'Collateral_Value': collateral_value,
        'Employment_Status': employment_status,
        'Loan_Purpose': loan_purpose,
        'Default_Flag': default_flag
    })
    
    return df

def build_excel_model(df, file_path):
    wb = openpyxl.Workbook()
    
    # 1. Create lookup rules sheet
    ws_rules = wb.active
    ws_rules.title = "Scorecard_Rules"
    ws_rules.views.sheetView[0].showGridLines = True
    
    # Style definitions
    font_family = "Segoe UI"
    title_font = Font(name=font_family, size=16, bold=True, color="1F497D")
    section_font = Font(name=font_family, size=11, bold=True, color="1F497D")
    header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
    header_font = Font(name=font_family, size=10, bold=True, color="FFFFFF")
    cell_font = Font(name=font_family, size=10)
    cell_bold_font = Font(name=font_family, size=10, bold=True)
    border_thin = Border(
        left=Side(style='thin', color='D9D9D9'),
        right=Side(style='thin', color='D9D9D9'),
        top=Side(style='thin', color='D9D9D9'),
        bottom=Side(style='thin', color='D9D9D9')
    )
    
    # Fill Scorecard_Rules contents
    ws_rules["A1"] = "Weighted Scorecard Reference Lookup Tables"
    ws_rules["A1"].font = title_font
    
    # A. Credit Score lookup
    ws_rules["A3"] = "Credit Score Bands"
    ws_rules["A3"].font = section_font
    ws_rules["A4"] = "Min Score"
    ws_rules["B4"] = "Points"
    credit_bands = [
        (0, 10),
        (580, 30),
        (620, 55),
        (660, 80),
        (720, 100)
    ]
    for idx, (val, pts) in enumerate(credit_bands, start=5):
        ws_rules[f"A{idx}"] = val
        ws_rules[f"B{idx}"] = pts
        
    # B. DTI lookup
    ws_rules["D3"] = "DTI Bands"
    ws_rules["D3"].font = section_font
    ws_rules["D4"] = "Min DTI"
    ws_rules["E4"] = "Points"
    dti_bands = [
        (0.0, 100),
        (0.20, 80),
        (0.35, 55),
        (0.45, 30),
        (0.55, 10)
    ]
    for idx, (val, pts) in enumerate(dti_bands, start=5):
        ws_rules[f"D{idx}"] = val
        ws_rules[f"E{idx}"] = pts
        ws_rules[f"D{idx}"].number_format = '0%'
        
    # C. LTV lookup
    ws_rules["G3"] = "LTV Bands"
    ws_rules["G3"].font = section_font
    ws_rules["G4"] = "Min LTV"
    ws_rules["H4"] = "Points"
    ltv_bands = [
        (0.0, 100),
        (0.60, 80),
        (0.80, 55),
        (1.00, 30),
        (1.20, 10)
    ]
    for idx, (val, pts) in enumerate(ltv_bands, start=5):
        ws_rules[f"G{idx}"] = val
        ws_rules[f"H{idx}"] = pts
        ws_rules[f"G{idx}"].number_format = '0%'
        
    # D. Employment Status lookup
    ws_rules["J3"] = "Employment Status"
    ws_rules["J3"].font = section_font
    ws_rules["J4"] = "Status"
    ws_rules["K4"] = "Points"
    emp_bands = [
        ("Unemployed", 10),
        ("Self-Employed", 60),
        ("Employed", 100)
    ]
    for idx, (val, pts) in enumerate(emp_bands, start=5):
        ws_rules[f"J{idx}"] = val
        ws_rules[f"K{idx}"] = pts
        
    # E. Risk Grade lookup
    ws_rules["M3"] = "Risk Grade Mapping"
    ws_rules["M3"].font = section_font
    ws_rules["M4"] = "Min Score"
    ws_rules["N4"] = "Grade"
    grade_bands = [
        (0, "High"),
        (45, "Medium"),
        (75, "Low")
    ]
    for idx, (val, pts) in enumerate(grade_bands, start=5):
        ws_rules[f"M{idx}"] = val
        ws_rules[f"N{idx}"] = pts

    # Format Scorecard_Rules
    for col in ["A", "B", "D", "E", "G", "H", "J", "K", "M", "N"]:
        # Header
        ws_rules[f"{col}4"].fill = header_fill
        ws_rules[f"{col}4"].font = header_font
        ws_rules[f"{col}4"].alignment = Alignment(horizontal="center")
        
        # Data cells
        # Determine last row for that lookup table
        max_r = 7 if col in ["J", "M", "N"] else 9
        for r in range(5, max_r + 1):
            cell = ws_rules[f"{col}{r}"]
            cell.font = cell_font
            cell.border = border_thin
            cell.alignment = Alignment(horizontal="center")

    # Auto-adjust column widths for rules sheet
    for col in ws_rules.columns:
        col_letter = get_column_letter(col[0].column)
        ws_rules.column_dimensions[col_letter].width = 15
    ws_rules.column_dimensions['A'].width = 18
    ws_rules.column_dimensions['D'].width = 18
    ws_rules.column_dimensions['G'].width = 18
    ws_rules.column_dimensions['J'].width = 18
    ws_rules.column_dimensions['M'].width = 18

    # 2. Create the main data sheet
    ws_data = wb.create_sheet("Loan_Applicants")
    ws_data.views.sheetView[0].showGridLines = True
    
    # Title Block
    ws_data["A1"] = "Credit Risk Portfolio - Underwriting Dataset"
    ws_data["A1"].font = title_font
    ws_data["A2"] = "Calculated metrics and weighted risk scores are live formulas referencing the Scorecard_Rules table."
    ws_data["A2"].font = Font(name=font_family, size=10, italic=True, color="595959")
    
    # Main headers (Row 4)
    headers = [
        "Applicant ID", "Annual Income", "Existing Annual Debt", "Credit History (Years)",
        "Credit Score", "Loan Amount Requested", "Collateral Value", "Employment Status",
        "Loan Purpose", "Default Flag", "DTI Ratio", "LTV Ratio", "Interest Coverage Ratio",
        "Credit Score Points", "DTI Points", "LTV Points", "Employment Points",
        "Total Risk Score", "Risk Grade"
    ]
    
    for c_idx, header in enumerate(headers, start=1):
        cell = ws_data.cell(row=4, column=c_idx)
        cell.value = header
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        
    ws_data.row_dimensions[4].height = 28
    
    # Populate applicant data and formulas
    # Data starts at row 5
    for i, row in df.iterrows():
        r_idx = i + 5
        
        # Values from dataframe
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
        
        # Live Excel Formulas!
        # Col 11: DTI Ratio = (Existing_Debt + PMT(0.08, 5, -Loan_Amount))/Income
        # Formula: =(C{r} + PMT(0.08, 5, -F{r}))/B{r}
        ws_data.cell(row=r_idx, column=11, value=f"=(C{r_idx}+PMT(0.08,5,-F{r_idx}))/B{r_idx}")
        
        # Col 12: LTV Ratio = Loan_Amount / Collateral_Value
        # Formula: =F{r}/G{r}
        ws_data.cell(row=r_idx, column=12, value=f"=F{r_idx}/G{r_idx}")
        
        # Col 13: Interest Coverage Ratio = Income / (Existing_Debt*0.05 + Loan_Amount*0.08)
        # Formula: =B{r}/(C{r}*0.05+F{r}*0.08)
        ws_data.cell(row=r_idx, column=13, value=f"=B{r_idx}/(C{r_idx}*0.05+F{r_idx}*0.08)")
        
        # Col 14: Credit Score Points
        # Formula: =VLOOKUP(E{r}, Scorecard_Rules!$A$5:$B$9, 2, TRUE)
        ws_data.cell(row=r_idx, column=14, value=f"=VLOOKUP(E{r_idx},Scorecard_Rules!$A$5:$B$9,2,TRUE)")
        
        # Col 15: DTI Points
        # Formula: =VLOOKUP(K{r}, Scorecard_Rules!$D$5:$E$9, 2, TRUE)
        ws_data.cell(row=r_idx, column=15, value=f"=VLOOKUP(K{r_idx},Scorecard_Rules!$D$5:$E$9,2,TRUE)")
        
        # Col 16: LTV Points
        # Formula: =VLOOKUP(L{r}, Scorecard_Rules!$G$5:$H$9, 2, TRUE)
        ws_data.cell(row=r_idx, column=16, value=f"=VLOOKUP(L{r_idx},Scorecard_Rules!$G$5:$H$9,2,TRUE)")
        
        # Col 17: Employment Points
        # Formula: =VLOOKUP(H{r}, Scorecard_Rules!$J$5:$K$7, 2, FALSE)
        ws_data.cell(row=r_idx, column=17, value=f"=VLOOKUP(H{r_idx},Scorecard_Rules!$J$5:$K$7,2,FALSE)")
        
        # Col 18: Total Risk Score (0.4*Credit + 0.3*DTI + 0.2*LTV + 0.1*Employment)
        # Formula: =0.4*N{r} + 0.3*O{r} + 0.2*P{r} + 0.1*Q{r}
        ws_data.cell(row=r_idx, column=18, value=f"=0.4*N{r_idx}+0.3*O{r_idx}+0.2*P{r_idx}+0.1*Q{r_idx}")
        
        # Col 19: Risk Grade
        # Formula: =VLOOKUP(R{r}, Scorecard_Rules!$M$5:$N$7, 2, TRUE)
        ws_data.cell(row=r_idx, column=19, value=f"=VLOOKUP(R{r_idx},Scorecard_Rules!$M$5:$N$7,2,TRUE)")

    # Data formatting & styling
    d_rows = range(5, len(df) + 5)
    
    # Fills for Zebra striping
    even_fill = PatternFill(start_color="F9FAFB", end_color="F9FAFB", fill_type="solid")
    odd_fill = PatternFill(start_color="FFFFFF", end_color="FFFFFF", fill_type="solid")
    
    # Conditional formatting color fills for Risk Grades
    low_risk_fill = PatternFill(start_color="E2EFDA", end_color="E2EFDA", fill_type="solid")
    low_risk_font = Font(name=font_family, size=10, color="375623", bold=True)
    
    med_risk_fill = PatternFill(start_color="FFF2CC", end_color="FFF2CC", fill_type="solid")
    med_risk_font = Font(name=font_family, size=10, color="D66000", bold=True)
    
    high_risk_fill = PatternFill(start_color="FCE4D6", end_color="FCE4D6", fill_type="solid")
    high_risk_font = Font(name=font_family, size=10, color="C00000", bold=True)
    
    # Format and border styling loop
    for r in d_rows:
        ws_data.row_dimensions[r].height = 20
        # Determine zebra fill
        z_fill = even_fill if r % 2 == 0 else odd_fill
        
        for c in range(1, 20):
            cell = ws_data.cell(row=r, column=c)
            cell.font = cell_font
            cell.border = border_thin
            cell.fill = z_fill
            
            # Alignments & Number Formats
            if c == 1: # ID
                cell.alignment = Alignment(horizontal="center")
            elif c in [2, 3, 6, 7]: # Currency
                cell.number_format = '"$"#,##0'
                cell.alignment = Alignment(horizontal="right")
            elif c in [4, 5]: # Integers
                cell.number_format = '0'
                cell.alignment = Alignment(horizontal="right")
            elif c in [8, 9]: # Categories
                cell.alignment = Alignment(horizontal="left")
            elif c == 10: # Default flag
                cell.number_format = '0'
                cell.alignment = Alignment(horizontal="center")
            elif c in [11, 12]: # Percentages
                cell.number_format = '0.0%'
                cell.alignment = Alignment(horizontal="right")
            elif c == 13: # ICR (decimal)
                cell.number_format = '0.00'
                cell.alignment = Alignment(horizontal="right")
            elif c in [14, 15, 16, 17]: # Points (integers)
                cell.number_format = '0'
                cell.alignment = Alignment(horizontal="center")
            elif c == 18: # Total Score
                cell.number_format = '0.0'
                cell.alignment = Alignment(horizontal="center")
                cell.font = cell_bold_font
            elif c == 19: # Risk Grade
                cell.alignment = Alignment(horizontal="center")
                cell.font = cell_bold_font

    # Let's write conditional formatting rules for Risk Grade (Col S, index 19)
    from openpyxl.formatting.rule import CellIsRule
    
    ws_data.conditional_formatting.add(
        f"S5:S{len(df)+4}",
        CellIsRule(operator='equal', formula=['"High"'], fill=high_risk_fill, font=high_risk_font)
    )
    ws_data.conditional_formatting.add(
        f"S5:S{len(df)+4}",
        CellIsRule(operator='equal', formula=['"Medium"'], fill=med_risk_fill, font=med_risk_font)
    )
    ws_data.conditional_formatting.add(
        f"S5:S{len(df)+4}",
        CellIsRule(operator='equal', formula=['"Low"'], fill=low_risk_fill, font=low_risk_font)
    )

    # Highlight Default Flag (Col J, index 10) if equal to 1 (soft red)
    ws_data.conditional_formatting.add(
        f"J5:J{len(df)+4}",
        CellIsRule(operator='equal', formula=['1'], fill=high_risk_fill, font=high_risk_font)
    )

    # Set initial column widths
    ws_data.column_dimensions['A'].width = 14  # Applicant ID
    ws_data.column_dimensions['B'].width = 16  # Income
    ws_data.column_dimensions['C'].width = 18  # Existing Debt
    ws_data.column_dimensions['D'].width = 16  # Credit History (Years)
    ws_data.column_dimensions['E'].width = 14  # Credit Score
    ws_data.column_dimensions['F'].width = 18  # Loan Amount Requested
    ws_data.column_dimensions['G'].width = 16  # Collateral Value
    ws_data.column_dimensions['H'].width = 18  # Employment Status
    ws_data.column_dimensions['I'].width = 18  # Loan Purpose
    ws_data.column_dimensions['J'].width = 14  # Default Flag
    ws_data.column_dimensions['K'].width = 14  # DTI
    ws_data.column_dimensions['L'].width = 14  # LTV
    ws_data.column_dimensions['M'].width = 18  # ICR
    ws_data.column_dimensions['N'].width = 14  # Credit points
    ws_data.column_dimensions['O'].width = 12  # DTI points
    ws_data.column_dimensions['P'].width = 12  # LTV points
    ws_data.column_dimensions['Q'].width = 14  # Emp points
    ws_data.column_dimensions['R'].width = 14  # Total Score
    ws_data.column_dimensions['S'].width = 14  # Risk Grade
    
    # Save the file
    os.makedirs(os.path.dirname(file_path), exist_ok=True)
    wb.save(file_path)
    print(f"Excel file successfully saved at: {file_path}")

if __name__ == "__main__":
    df = generate_synthetic_data(175)
    
    # Save raw CSV in data folder
    df.to_csv("data/loan_applicants_raw.csv", index=False)
    print("Saved raw data to data/loan_applicants_raw.csv")
    
    # Build styled Excel sheet in excel folder
    build_excel_model(df, "excel/loan_applicants.xlsx")
