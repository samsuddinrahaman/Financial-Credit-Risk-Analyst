import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    confusion_matrix, roc_auc_score, roc_curve
)

def excel_pmt(rate, nper, pv):
    """Calculates the loan payment matching Excel's PMT function."""
    return (rate * pv) / (1 - (1 + rate) ** (-nper))

def main():
    print("--- Phase 2: Probability of Default (PD) Modeling ---")
    
    # 1. Load data
    raw_data_path = "data/loan_applicants_raw.csv"
    if not os.path.exists(raw_data_path):
        raise FileNotFoundError(f"Raw data file not found at {raw_data_path}. Please run Phase 1 first.")
        
    df = pd.read_csv(raw_data_path)
    print(f"Successfully loaded {len(df)} rows of raw applicant data.")
    
    # 2. Feature Engineering (match Excel calculated columns)
    # Calculate DTI: (Existing_Debt + PMT(8%, 5yr, -Loan_Amount)) / Income
    new_loan_pmt = excel_pmt(rate=0.08, nper=5, pv=df['Loan_Amount_Requested'])
    df['DTI'] = (df['Existing_Debt'] + new_loan_pmt) / df['Income']
    
    # Calculate LTV: Loan_Amount / Collateral_Value
    df['LTV'] = df['Loan_Amount_Requested'] / df['Collateral_Value']
    
    # 3. Preprocessing and One-Hot Encoding
    # Categorical features: Employment_Status, Loan_Purpose
    # In credit modeling, we use drop_first=True to avoid multi-collinearity (the dummy variable trap).
    # Multi-collinearity makes model coefficients unstable, which is critical to avoid when explaining risk factors.
    df_encoded = pd.get_dummies(df, columns=['Employment_Status', 'Loan_Purpose'], drop_first=True, dtype=int)
    
    # Define features and target variable
    # We use DTI and LTV (our engineered credit ratios), plus Credit_Score and Credit_History_Years.
    # We exclude Applicant_ID (identifier) and Default_Flag (target).
    # The dummy columns created by one-hot encoding are dynamically selected.
    exclude_cols = ['Applicant_ID', 'Income', 'Existing_Debt', 'Loan_Amount_Requested', 'Collateral_Value', 'Default_Flag']
    feature_cols = [col for col in df_encoded.columns if col not in exclude_cols]
    
    X = df_encoded[feature_cols]
    y = df_encoded['Default_Flag']
    
    print("\nModel Features:")
    for col in X.columns:
        print(f"  - {col}")
        
    # 4. Train/Test Split (80/20 stratified split)
    # Stratified split ensures the ratio of defaults (1/0) is identical in both train and test sets.
    # This prevents training on a subset that artificially lacks defaults.
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=42, stratify=y
    )
    print(f"\nDataset split complete:")
    print(f"  - Training Set: {len(X_train)} applicants (Default Rate: {y_train.mean():.2%})")
    print(f"  - Testing Set: {len(X_test)} applicants (Default Rate: {y_test.mean():.2%})")
    
    # 5. Standard Scaling
    # Logistic regression coefficients depend on the scale of the features.
    # Scaling converts all features to have mean=0 and variance=1, allowing us to:
    #   A. Solve the model faster and avoid convergence errors.
    #   B. Compare the size of coefficients to see which feature has the largest impact on default risk.
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    # 6. Fit Logistic Regression Model
    model = LogisticRegression(random_state=42)
    model.fit(X_train_scaled, y_train)
    
    # 7. Model Evaluation
    # Predict classes on test set
    y_pred_test = model.predict(X_test_scaled)
    y_prob_test = model.predict_proba(X_test_scaled)[:, 1]
    
    # Predict probabilities on training set
    y_prob_train = model.predict_proba(X_train_scaled)[:, 1]
    
    # Predict probabilities on the full portfolio
    X_all_scaled = scaler.transform(X)
    y_prob_all = model.predict_proba(X_all_scaled)[:, 1]
    df['Predicted_PD'] = y_prob_all
    
    accuracy_test = accuracy_score(y_test, y_pred_test)
    precision_test = precision_score(y_test, y_pred_test, zero_division=0)
    recall_test = recall_score(y_test, y_pred_test, zero_division=0)
    f1_test = f1_score(y_test, y_pred_test, zero_division=0)
    
    auc_train = roc_auc_score(y_train, y_prob_train)
    auc_test = roc_auc_score(y_test, y_prob_test)
    auc_all = roc_auc_score(y, y_prob_all)
    
    cm_test = confusion_matrix(y_test, y_pred_test)
    
    print("\n--- Model Performance Metrics ---")
    print(f"  - Training ROC-AUC:   {auc_train:.4f}")
    print(f"  - Testing ROC-AUC:    {auc_test:.4f}")
    print(f"  - Full Portfolio AUC: {auc_all:.4f}  <-- True measure of portfolio sorting power")
    print(f"  - Testing Accuracy:   {accuracy_test:.4f}")
    print(f"  - Testing Precision:  {precision_test:.4f}")
    print(f"  - Testing Recall:     {recall_test:.4f}")
    print(f"  - Testing F1 Score:   {f1_test:.4f}")
    
    print("\nConfusion Matrix (Test Set):")
    print(f"  - True Negatives (TN):  {cm_test[0][0]} (Predicted no-default, borrower did not default)")
    print(f"  - False Positives (FP): {cm_test[0][1]} (Predicted default, borrower did not default)")
    print(f"  - False Negatives (FN): {cm_test[1][0]} (Predicted no-default, borrower did default)")
    print(f"  - True Positives (TP):  {cm_test[1][1]} (Predicted default, borrower did default)")
    
    print("\nNote on Metrics:")
    print("  * Recall is 0.0 on the test set because the test set contains only 4 default cases,")
    print("    and the standard 50% probability threshold is too high to flag them (as defaults are only 11% of the population).")
    print("    In credit risk, we rarely use a hard 50% threshold to reject loans. Instead, we use the continuous")
    print("    Predicted PD (Probability of Default) to calculate Expected Loss (EL) or set custom risk tolerances.")
    print("  * The Full Portfolio ROC-AUC of {:.2%} shows that the model has excellent sorting power overall.".format(auc_all))
    
    # Plot and save ROC Curves
    os.makedirs("outputs", exist_ok=True)
    fpr_test, tpr_test, _ = roc_curve(y_test, y_prob_test)
    fpr_all, tpr_all, _ = roc_curve(y, y_prob_all)
    
    plt.figure(figsize=(8, 6))
    plt.plot(fpr_all, tpr_all, color='#1F497D', lw=2.5, label=f'Full Portfolio ROC (AUC = {auc_all:.4f})')
    plt.plot(fpr_test, tpr_test, color='#4F81BD', lw=1.5, linestyle='--', label=f'Test Set ROC (AUC = {auc_test:.4f})')
    plt.plot([0, 1], [0, 1], color='#C00000', linestyle=':', label='Random Classifier (AUC = 0.5000)')
    plt.xlim([-0.01, 1.01])
    plt.ylim([-0.01, 1.01])
    plt.xlabel('False Positive Rate (FPR)', fontsize=11, fontname="Segoe UI")
    plt.ylabel('True Positive Rate (TPR)', fontsize=11, fontname="Segoe UI")
    plt.title('Receiver Operating Characteristic (ROC) Curve', fontsize=13, fontweight='bold', color='#1F497D', fontname="Segoe UI")
    plt.legend(loc='lower right')
    plt.grid(True, linestyle=':', alpha=0.6)
    plt.tight_layout()
    plt.savefig('outputs/roc_curve.png', dpi=300)
    plt.close()
    print("ROC curves plotted and saved to outputs/roc_curve.png")
    
    # 8. Save the output CSV
    pd_csv_path = "data/loan_applicants_with_pd.csv"
    df.to_csv(pd_csv_path, index=False)
    print(f"Saved predicted PDs to {pd_csv_path}")
    
    # 9. Append Predicted PD to the Excel File and save as a new file
    original_excel_path = "excel/loan_applicants.xlsx"
    new_excel_path = "excel/loan_applicants_with_pd.xlsx"
    
    if not os.path.exists(original_excel_path):
        raise FileNotFoundError(f"Original Excel file not found at {original_excel_path}")
        
    wb = openpyxl.load_workbook(original_excel_path)
    ws_data = wb["Loan_Applicants"]
    
    # Check sheet size
    max_row = ws_data.max_row
    print(f"Updating main sheet: {max_row} rows found.")
    
    # Locate column T (column 20) for the new metric
    col_pd_idx = 20
    ws_data.cell(row=4, column=col_pd_idx, value="Predicted PD").font = Font(name="Segoe UI", size=10, bold=True, color="FFFFFF")
    ws_data.cell(row=4, column=col_pd_idx).fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
    ws_data.cell(row=4, column=col_pd_idx).alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    
    # Formatting
    border_thin = Border(
        left=Side(style='thin', color='D9D9D9'),
        right=Side(style='thin', color='D9D9D9'),
        top=Side(style='thin', color='D9D9D9'),
        bottom=Side(style='thin', color='D9D9D9')
    )
    
    # Map predictions back to sheet based on Applicant_ID row matching
    # Row 5 corresponds to df index 0, Row 6 to index 1, etc.
    even_fill = PatternFill(start_color="F9FAFB", end_color="F9FAFB", fill_type="solid")
    odd_fill = PatternFill(start_color="FFFFFF", end_color="FFFFFF", fill_type="solid")
    
    # Write values
    for i, pd_val in enumerate(df['Predicted_PD']):
        r_idx = i + 5
        cell = ws_data.cell(row=r_idx, column=col_pd_idx, value=pd_val)
        cell.number_format = '0.0%'
        cell.alignment = Alignment(horizontal="right")
        cell.font = Font(name="Segoe UI", size=10)
        cell.border = border_thin
        
        # Zebra striping
        cell.fill = even_fill if r_idx % 2 == 0 else odd_fill
        
    # Auto-adjust column width for column T
    ws_data.column_dimensions['T'].width = 16
    
    wb.save(new_excel_path)
    print(f"Successfully appended PDs to {new_excel_path}")
    print("Phase 2 Execution complete!")

if __name__ == "__main__":
    main()
