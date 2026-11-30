---
name: financial-credit-risk-analyst
description: >-
  End-to-end consumer credit risk analytics, Probability of Default (PD) modeling,
  Expected Loss (EL) Excel dashboarding, macroeconomic downturn stress testing,
  and Streamlit underwriting cockpit workflow for the Financial-Credit-Risk-Analyst repository.
  Use this skill when running, modifying, extending, or explaining the credit risk pipeline.
---

# Financial Credit Risk Analyst

A complete consumer credit risk analytics and underwriting workflow combining synthetic borrower ledger generation, rules-based scorecarding, Logistic Regression Probability of Default (PD) modeling, live-formula Excel portfolio dashboards, macroeconomic downturn stress testing, and an interactive Streamlit underwriting cockpit.

## Repository Layout

```text
Financial-Credit-Risk-Analyst/
├── data/
│   ├── loan_applicants_raw.csv          # 175 synthetic loan applicants
│   ├── loan_applicants_with_pd.csv      # Dataset with Predicted_PD from Logistic Regression
│   └── loan_applicants_stressed.csv     # Baseline vs. -20% income shock PD & EL
├── excel/
│   ├── loan_applicants.xlsx             # Underwriting ledger + Scorecard_Rules lookup tables
│   ├── loan_applicants_with_pd.xlsx     # Underwriting ledger with Predicted PD (column T)
│   └── loan_applicants_portfolio.xlsx   # Sorted Dashboard + Loan_Applicants + Scorecard_Rules
├── python/
│   ├── generate_data.py                 # Phase 1: Synthetic data & styled Excel ledger
│   ├── train_model.py                   # Phase 2: Logistic Regression PD model & ROC curve
│   ├── build_dashboard.py               # Phase 3: LGD/EAD/EL calculations & Excel dashboard
│   ├── stress_test.py                   # Phase 4: -20% income shock simulation
│   └── app.py                           # Phase 5: Interactive Streamlit underwriting cockpit
├── outputs/
│   ├── roc_curve.png                    # Full portfolio vs. test set ROC-AUC plot
│   ├── stress_test_comparison.png       # Baseline vs. stressed EL & EL rate chart
│   ├── stress_test_summary.txt          # Narrative & numerical stress test report
│   ├── executive_memo.md                # Credit Committee memorandum
│   └── resume_framing.md                # Portfolio summary & resume bullets
├── requirements.txt                     # pandas, numpy, scikit-learn, matplotlib, seaborn, openpyxl, streamlit, plotly
├── README.md
└── skill.md
```

## Prerequisites & Setup

1. **Python 3.11+**
2. Create and activate a virtual environment from the repository root:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
   *(macOS/Linux: `python3 -m venv .venv && source .venv/bin/activate`)*
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Execution Pipeline

Run all scripts from the **repository root** (paths like `data/...`, `excel/...`, and `outputs/...` are relative to the root).

| Phase | Command | Key Outputs |
| :--- | :--- | :--- |
| **1. Data & Ledger** | `python python/generate_data.py` | `data/loan_applicants_raw.csv`, `excel/loan_applicants.xlsx` |
| **2. PD Modeling** | `python python/train_model.py` | `outputs/roc_curve.png`, `data/loan_applicants_with_pd.csv`, `excel/loan_applicants_with_pd.xlsx` |
| **3. Excel Dashboard** | `python python/build_dashboard.py` | `excel/loan_applicants_portfolio.xlsx` |
| **4. Stress Testing** | `python python/stress_test.py` | `outputs/stress_test_comparison.png`, `outputs/stress_test_summary.txt`, `data/loan_applicants_stressed.csv` |
| **5. Streamlit UI** | `streamlit run python/app.py` | Local web app at `http://localhost:8501` |

## Technical Specifications

### 1. Credit Ratios & Formulas
- **New Annual Payment**: `PMT(rate=0.08, nper=5, pv=-Loan_Amount_Requested)`
- **DTI Ratio**: `(Existing_Debt + New_Annual_Payment) / Income`
- **LTV Ratio**: `Loan_Amount_Requested / Collateral_Value`
- **Interest Coverage Ratio (ICR)**: `Income / (Existing_Debt * 0.05 + Loan_Amount_Requested * 0.08)`

### 2. Rules-Based Underwriting Scorecard (`Scorecard_Rules` sheet)
- **Total Risk Score**: `0.4 * Credit_Score_Points + 0.3 * DTI_Points + 0.2 * LTV_Points + 0.1 * Employment_Points`
- **Risk Grade Mapping**:
  - `0 – 44`: **High**
  - `45 – 74`: **Medium**
  - `75+`: **Low**

### 3. Statistical PD Model (`python/train_model.py`)
- **Features**: Engineered `DTI` and `LTV`, `Credit_Score`, `Credit_History_Years`, plus one-hot encoded (`drop_first=True`) `Employment_Status` and `Loan_Purpose`.
- **Excluded raw columns**: `Applicant_ID`, `Income`, `Existing_Debt`, `Loan_Amount_Requested`, `Collateral_Value`, `Default_Flag`.
- **Split & Scaling**: 80/20 stratified split (`random_state=42`) with `StandardScaler` fit on `X_train`.
- **Classifier**: `LogisticRegression(random_state=42)`, outputting continuous `Predicted_PD`.

### 4. Expected Loss (EL) & Stress Testing
- **Expected Loss**: `EL = Predicted_PD * LGD * EAD`, where `LGD = 0.45` (stored in `Scorecard_Rules!$Q$3`) and `EAD = Loan_Amount_Requested`.
- **Downturn Shock (`python/stress_test.py`)**: Multiplies `Income` by `0.80` (-20% shock), recalculates `DTI` (keeping `LTV` constant), transforms with the baseline `StandardScaler`, and re-scores `Stressed_PD` and `Stressed_EL`.

### 5. Interactive Streamlit Cockpit (`python/app.py`)
- Includes a light/dark theme toggle and three main views:
  1. **Portfolio Dashboard**: EAD, Expected Loss, average PD, and Plotly risk breakdowns.
  2. **Stress Testing Sandbox**: Interactive income contraction slider (`0%` to `50%`).
  3. **Underwriter Sandbox**: Applicant lookup by `Applicant_ID` with live adjustments for FICO, income, and loan size.

## Extending or Modifying the Workflow

- **Changing portfolio size or seed**: Edit `generate_synthetic_data(n_applicants=175)` and `np.random.seed(42)` in `python/generate_data.py`, then re-run Phases 1–4.
- **Swapping the PD model**: Replace `LogisticRegression` in `python/train_model.py` (and `python/stress_test.py` / `python/app.py` to stay consistent), keeping the output column named `Predicted_PD` in `data/loan_applicants_with_pd.csv`.
- **Adjusting LGD**: Update `0.45` in `python/build_dashboard.py` (both the pandas sort calculation and `ws_rules["Q3"]`) and `python/stress_test.py`.
