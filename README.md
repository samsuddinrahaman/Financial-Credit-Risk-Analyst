# Financial Credit Risk Analyst

[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![scikit-learn](https://img.shields.io/badge/scikit--learn-Logistic%20Regression-F7931E?logo=scikit-learn&logoColor=white)](https://scikit-learn.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-Interactive%20App-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io/)
[![openpyxl](https://img.shields.io/badge/openpyxl-Excel%20Dashboards-217346?logo=microsoftexcel&logoColor=white)](https://openpyxl.readthedocs.io/)
[![Plotly](https://img.shields.io/badge/Plotly-Interactive%20Charts-3F4F75?logo=plotly&logoColor=white)](https://plotly.com/)

An end-to-end **Credit Risk Analytics & Underwriting Engine** bridging statistical credit modeling (**Python / scikit-learn**) with executive risk reporting (**Excel**) and interactive decision support (**Streamlit**).

This repository implements a complete consumer credit risk workflow: synthetic borrower ledger generation with a rules-based underwriting scorecard, a **Logistic Regression Probability of Default (PD)** model, an **Expected Loss (EL)** portfolio dashboard with live Excel formulas, a **macroeconomic downturn stress test**, and a multi-view **Streamlit underwriting cockpit**.

---

## Key Results & Portfolio Snapshot

| Metric | Baseline | Downturn Stress (-20% Income) | Change |
| :--- | :---: | :---: | :---: |
| **Active Loans** | 175 | 175 | — |
| **Total Exposure (EAD)** | \$2,988,000.00 | \$2,988,000.00 | — |
| **Average Borrower PD** | 9.77% | 10.79% | +10.4% (relative) |
| **Portfolio Expected Loss (EL)** | \$82,542.72 | \$95,513.78 | +\$12,971.05 (+15.7%) |
| **Expected Loss Rate** | 2.76% | 3.20% | +44 bps |
| **Full Portfolio ROC-AUC** | 87.11% | — | — |

### Baseline Risk Grade Breakdown

| Risk Grade | Loan Count | % of Loans | Total Exposure (EAD) | % of Exposure | Avg. PD | Expected Loss (EL) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Low Risk** | 159 | 90.9% | \$2,829,500.00 | 94.7% | 4.64% | \$53,687.91 |
| **Medium Risk** | 15 | 8.6% | \$152,000.00 | 5.1% | 58.79% | \$26,232.36 |
| **High Risk** | 1 | 0.6% | \$6,500.00 | 0.2% | 89.66% | \$2,622.46 |
| **Total** | **175** | **100.0%** | **\$2,988,000.00** | **100.0%** | **9.77%** | **\$82,542.72** |

---

## Diagnostic & Stress Test Visuals

| Model Discrimination (ROC Curve) | Downturn Stress Test (-20% Income Shock) |
| :---: | :---: |
| ![ROC Curve](outputs/roc_curve.png) | ![Stress Test Comparison](outputs/stress_test_comparison.png) |

---

## Project Structure

```text
Financial-Credit-Risk-Analyst/
│
├── data/
│   ├── loan_applicants_raw.csv          # Synthetic applicant ledger (175 loans)
│   ├── loan_applicants_with_pd.csv      # Applicant dataset with Predicted PD
│   └── loan_applicants_stressed.csv     # Baseline vs. stressed PD & EL dataset
│
├── excel/
│   ├── loan_applicants.xlsx             # Underwriting ledger with live Excel formulas
│   ├── loan_applicants_with_pd.xlsx     # Underwriting ledger with appended PD column
│   └── loan_applicants_portfolio.xlsx   # Executive Portfolio Dashboard with native charts
│
├── python/
│   ├── generate_data.py                 # Synthetic data & styled Excel underwriting ledger
│   ├── train_model.py                   # Logistic Regression PD model & ROC evaluation
│   ├── build_dashboard.py               # LGD/EAD/EL calculations & Excel dashboard compiler
│   ├── stress_test.py                   # -20% income shock simulation & loss comparison
│   └── app.py                           # Interactive Streamlit underwriting cockpit
│
├── outputs/
│   ├── roc_curve.png                    # Classifier diagnostic ROC curve
│   ├── stress_test_comparison.png       # Baseline vs. stressed portfolio comparison chart
│   ├── stress_test_summary.txt          # Stressed expected loss summary report
│   ├── executive_memo.md                # Formal Credit Committee risk memorandum
│   └── resume_framing.md                # Project summary & resume bullet points
│
├── requirements.txt                     # Python dependencies
└── README.md                            # Project documentation
```

---

## Setup & Installation

### Prerequisites
* **Python 3.11+**
* **Git** and a terminal (**PowerShell** or **Bash**)

### 1. Clone the Repository
```bash
git clone https://github.com/samsuddinrahaman/Financial-Credit-Risk-Analyst.git
cd Financial-Credit-Risk-Analyst
```

### 2. Create & Activate Virtual Environment
* **Windows (PowerShell)**:
  ```powershell
  python -m venv .venv
  .\.venv\Scripts\Activate.ps1
  ```
* **macOS / Linux**:
  ```bash
  python3 -m venv .venv
  source .venv/bin/activate
  ```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

---

## Running the Pipeline

Run the full workflow sequentially from the repository root, or launch the Streamlit dashboard directly (pre-generated data and outputs are included).

### 1. Generate the Underwriting Ledger
Synthesizes the 175-applicant borrower database and builds the styled Excel workbook with live formulas:
```bash
python python/generate_data.py
```
> **Outputs:** `data/loan_applicants_raw.csv`, `excel/loan_applicants.xlsx`

### 2. Train the Probability of Default (PD) Model
Engineers DTI and LTV ratios, applies one-hot encoding (`drop_first=True`) and standard scaling on an 80/20 stratified split, trains a Logistic Regression classifier, and plots the ROC curve:
```bash
python python/train_model.py
```
> **Outputs:** `outputs/roc_curve.png`, `data/loan_applicants_with_pd.csv`, `excel/loan_applicants_with_pd.xlsx`

### 3. Build the Executive Excel Portfolio Dashboard
Sorts loans by risk, embeds LGD/EAD/EL formulas, and compiles an executive dashboard with native Excel charts:
```bash
python python/build_dashboard.py
```
> **Outputs:** `excel/loan_applicants_portfolio.xlsx`

### 4. Run Macroeconomic Stress Testing
Simulates a **-20% gross income shock** across all borrowers, recalculates stressed DTI and PD, and generates loss comparison outputs:
```bash
python python/stress_test.py
```
> **Outputs:** `outputs/stress_test_comparison.png`, `outputs/stress_test_summary.txt`, `data/loan_applicants_stressed.csv`

### 5. Launch the Interactive Streamlit Cockpit
Starts the local web application at `http://localhost:8501`:
```bash
streamlit run python/app.py
```

---

## Credit Risk Methodology

### 1. Debt-to-Income (DTI) Ratio
Incorporates existing annual debt obligations plus the annualized payment of the newly requested 5-year loan at 8% APR:

$$\text{New Annual Payment} = \text{PMT}(\text{Rate}=8\%, \text{Term}=5, \text{PV}=-\text{Requested Loan})$$

$$\text{DTI} = \frac{\text{Existing Annual Debt} + \text{New Annual Payment}}{\text{Gross Annual Income}}$$

### 2. Loan-to-Value (LTV) Ratio

$$\text{LTV} = \frac{\text{Loan Amount Requested}}{\text{Collateral Value}}$$

### 3. Interest Coverage Ratio (ICR)
Estimates interest serviceability assuming 5% interest on existing debt and 8% on the requested loan:

$$\text{ICR} = \frac{\text{Gross Annual Income}}{\text{Existing Debt} \times 5\% + \text{Requested Loan} \times 8\%}$$

### 4. Expected Loss (EL) Framework

$$\text{Expected Loss (EL)} = \text{PD} \times \text{LGD} \times \text{EAD}$$

* **PD (Probability of Default):** Continuous probability output from the Logistic Regression model.
* **LGD (Loss Given Default):** Fixed at **45%** (standard senior unsecured/collateralized benchmark assuming 55% recovery).
* **EAD (Exposure at Default):** Requested loan amount.

---

## Streamlit Cockpit Features

1. **Portfolio Dashboard:** Aggregates total exposure (EAD), Expected Loss, and average PD with interactive Plotly visualizations and light/dark theme support.
2. **Stress Testing Sandbox:** Interactive recession slider (**0% to 50% income contraction**) to dynamically model stressed PD inflation and Expected Loss degradation.
3. **Underwriter Sandbox:** Search any applicant by ID and adjust FICO score, income, or loan size in real time to observe scorecard points, risk grade migration, and updated statistical PD.

---

## Reports & Deliverables

* [Credit Committee Executive Memorandum](outputs/executive_memo.md) — Formal risk assessment, baseline portfolio profile, and underwriting policy recommendations.
* [Stress Test Summary Report](outputs/stress_test_summary.txt) — Detailed breakdown of the -20% income shock scenario.
