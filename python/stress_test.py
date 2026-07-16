import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression

def excel_pmt(rate, nper, pv):
    """Calculates the loan payment matching Excel's PMT function."""
    return (rate * pv) / (1 - (1 + rate) ** (-nper))

def main():
    print("--- Phase 4: Macroeconomic Downturn Stress Testing ---")
    
    # 1. Load data
    raw_data_path = "data/loan_applicants_raw.csv"
    if not os.path.exists(raw_data_path):
        raise FileNotFoundError(f"Raw data file not found at {raw_data_path}. Please run Phase 1 first.")
    
    df = pd.read_csv(raw_data_path)
    
    # ==========================================
    # RE-TRAIN BASELINE MODEL (Same as Phase 2)
    # ==========================================
    # Re-compute baseline DTI and LTV
    new_loan_pmt = excel_pmt(rate=0.08, nper=5, pv=df['Loan_Amount_Requested'])
    df['DTI'] = (df['Existing_Debt'] + new_loan_pmt) / df['Income']
    df['LTV'] = df['Loan_Amount_Requested'] / df['Collateral_Value']
    
    # One-hot encode categoricals
    df_encoded = pd.get_dummies(df, columns=['Employment_Status', 'Loan_Purpose'], drop_first=True, dtype=int)
    
    # Define features and target
    exclude_cols = ['Applicant_ID', 'Income', 'Existing_Debt', 'Loan_Amount_Requested', 'Collateral_Value', 'Default_Flag']
    feature_cols = [col for col in df_encoded.columns if col not in exclude_cols]
    
    X_baseline = df_encoded[feature_cols]
    y_baseline = df_encoded['Default_Flag']
    
    # Train/Test Split (same random state to replicate scaler and model coefficients exactly)
    X_train, X_test, y_train, y_test = train_test_split(
        X_baseline, y_baseline, test_size=0.20, random_state=42, stratify=y_baseline
    )
    
    # Fit baseline Scaler and Model
    scaler = StandardScaler()
    scaler.fit(X_train)
    
    model = LogisticRegression(random_state=42)
    model.fit(scaler.transform(X_train), y_train)
    
    # Predict baseline PD for all applicants
    df['Baseline_PD'] = model.predict_proba(scaler.transform(X_baseline))[:, 1]
    
    # ==========================================
    # SIMULATE ECONOMIC SHOCKS (STRESS SCENARIO)
    # ==========================================
    # Shock: 20% Income Reduction (recession scenario)
    # This directly affects the DTI ratio as income is the denominator.
    df_stressed = df.copy()
    df_stressed['Income'] = df['Income'] * 0.80
    
    # Recalculate DTI under stressed conditions
    df_stressed['DTI'] = (df_stressed['Existing_Debt'] + new_loan_pmt) / df_stressed['Income']
    df_stressed['LTV'] = df['LTV']  # LTV remains at baseline since collateral is not shocked
    
    # One-hot encode the stressed dataset and align columns with the baseline training features
    df_stressed_encoded = pd.get_dummies(df_stressed, columns=['Employment_Status', 'Loan_Purpose'], drop_first=True, dtype=int)
    X_stressed = df_stressed_encoded[feature_cols]
    
    # Scale stressed features using the fitted baseline scaler
    X_stressed_scaled = scaler.transform(X_stressed)
    
    # Predict Stressed PD using the baseline model
    # Because DTI is higher, the logistic model will output higher PD estimates.
    df['Stressed_PD'] = model.predict_proba(X_stressed_scaled)[:, 1]
    
    # ==========================================
    # CALCULATE EXPECTED LOSS COMPARISONS
    # ==========================================
    # EAD = Loan_Amount_Requested, LGD = 45%
    df['Baseline_EL'] = df['Baseline_PD'] * 0.45 * df['Loan_Amount_Requested']
    df['Stressed_EL'] = df['Stressed_PD'] * 0.45 * df['Loan_Amount_Requested']
    
    # Portfolio-level aggregates
    total_exposure = df['Loan_Amount_Requested'].sum()
    
    total_baseline_el = df['Baseline_EL'].sum()
    total_stressed_el = df['Stressed_EL'].sum()
    
    baseline_el_rate = total_baseline_el / total_exposure
    stressed_el_rate = total_stressed_el / total_exposure
    
    avg_baseline_pd = df['Baseline_PD'].mean()
    avg_stressed_pd = df['Stressed_PD'].mean()
    
    el_increase_pct = (total_stressed_el - total_baseline_el) / total_baseline_el
    
    print("\n--- Portfolio Stress Test Summary ---")
    print(f"Total Portfolio Exposure (EAD): ${total_exposure:,.2f}")
    print(f"Baseline Portfolio Metrics:")
    print(f"  - Average Borrower PD: {avg_baseline_pd:.2%}")
    print(f"  - Total Expected Loss: ${total_baseline_el:,.2f}")
    print(f"  - Expected Loss Rate:  {baseline_el_rate:.2%}")
    print(f"Stressed Portfolio Metrics (20% Income Shock):")
    print(f"  - Average Borrower PD: {avg_stressed_pd:.2%}")
    print(f"  - Total Expected Loss: ${total_stressed_el:,.2f}")
    print(f"  - Expected Loss Rate:  {stressed_el_rate:.2%}")
    print(f"Downturn Impact:")
    print(f"  - Expected Loss Increase: +${(total_stressed_el - total_baseline_el):,.2f} ({el_increase_pct:.1%})")
    
    # ==========================================
    # VISUALIZATION
    # ==========================================
    os.makedirs("outputs", exist_ok=True)
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5.5))
    
    # Color palette matching Slate theme
    colors = ['#4F81BD', '#C00000']
    
    # Left Chart: Total Expected Loss (in USD)
    bars1 = ax1.bar(['Baseline', 'Stressed (Downturn)'], 
                    [total_baseline_el, total_stressed_el], 
                    color=colors, width=0.5, edgecolor='black', linewidth=0.7)
    ax1.set_ylabel('Expected Loss ($)', fontsize=11, fontname="Segoe UI")
    ax1.set_title('Total Portfolio Expected Loss (EL)', fontsize=12, fontweight='bold', color='#1F497D', fontname="Segoe UI")
    ax1.grid(True, linestyle=':', alpha=0.6, axis='y')
    
    # Add value labels on top of bars
    for bar in bars1:
        height = bar.get_height()
        ax1.annotate(f'${height:,.0f}',
                    xy=(bar.get_x() + bar.get_width() / 2, height),
                    xytext=(0, 3),  # 3 points vertical offset
                    textcoords="offset points",
                    ha='center', va='bottom', fontsize=10, fontweight='bold')
                    
    # Right Chart: Expected Loss Rate (in %)
    bars2 = ax2.bar(['Baseline', 'Stressed (Downturn)'], 
                    [baseline_el_rate * 100, stressed_el_rate * 100], 
                    color=colors, width=0.5, edgecolor='black', linewidth=0.7)
    ax2.set_ylabel('Expected Loss Rate (%)', fontsize=11, fontname="Segoe UI")
    ax2.set_title('Portfolio Expected Loss Rate (%)', fontsize=12, fontweight='bold', color='#1F497D', fontname="Segoe UI")
    ax2.grid(True, linestyle=':', alpha=0.6, axis='y')
    
    # Add percentage labels on top of bars
    for bar in bars2:
        height = bar.get_height()
        ax2.annotate(f'{height:.2f}%',
                    xy=(bar.get_x() + bar.get_width() / 2, height),
                    xytext=(0, 3),
                    textcoords="offset points",
                    ha='center', va='bottom', fontsize=10, fontweight='bold')
                    
    plt.suptitle('Credit Portfolio Stress Test Comparison\nScenario: 20% Income Reduction', 
                 fontsize=14, fontweight='bold', color='#1F497D', fontname="Segoe UI", y=0.98)
    plt.tight_layout()
    plt.savefig('outputs/stress_test_comparison.png', dpi=300)
    plt.close()
    print("Stress test comparison chart saved to outputs/stress_test_comparison.png")
    
    # ==========================================
    # SAVE DATA AND INTERPRETATION SUMMARY
    # ==========================================
    # Save raw CSV
    df.to_csv("data/loan_applicants_stressed.csv", index=False)
    
    # Written Summary Interpretation
    summary_text = f"""========================================================================
PORTFOLIO STRESS TESTING INTERPRETATION SUMMARY
========================================================================
Scenario Simulated:
- Borrower Income Shock: -20% gross annual income across all applicants

Macroeconomic Context:
This scenario represents a moderate-to-severe recession. A 20% contraction
in income simulates widespread wage cuts or reduced business earnings (for
self-employed borrowers), leading to reduced repayment capacity.

Credit Portfolio Impacts:

1. Probability of Default (PD) Inflation:
- Baseline Average Borrower PD: {avg_baseline_pd:.2%}
- Stressed Average Borrower PD: {avg_stressed_pd:.2%}
- Impact: Reducing borrower incomes inflates Debt-to-Income (DTI) ratios,
  stretching borrower debt capacity. Our predictive credit model captures
  these effects, resulting in a {((avg_stressed_pd - avg_baseline_pd) / avg_baseline_pd):.1%} relative increase
  in default probability across the portfolio.

2. Expected Loss (EL) Degradation:
- Total Portfolio Exposure (EAD): ${total_exposure:,.2f}
- Baseline Expected Loss (EL): ${total_baseline_el:,.2f} (Loss Rate: {baseline_el_rate:.2%})
- Stressed Expected Loss (EL): ${total_stressed_el:,.2f} (Loss Rate: {stressed_el_rate:.2%})
- Total EL Increase: +${(total_stressed_el - total_baseline_el):,.2f} (relative increase of {el_increase_pct:.1%})

Strategic Risk Recommendations:
1. Capital Provisioning: The credit committee must increase loan loss reserves
   by ${(total_stressed_el - total_baseline_el):,.2f} to cover potential write-offs in a downturn.
2. Underwriting Tightening: For new loan originations, the bank should:
   - Cap maximum baseline DTI at 35% (to build in a downturn cushion).
   - Adjust risk pricing upwards for Medium and High risk applicants to reflect
     recessionary loss expectations.
========================================================================
"""
    summary_path = "outputs/stress_test_summary.txt"
    with open(summary_path, "w") as f:
        f.write(summary_text)
    print(f"Written stress test interpretation summary to {summary_path}")
    print("Phase 4 Execution complete!")

if __name__ == "__main__":
    main()
