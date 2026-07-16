# MEMORANDUM

**TO:** Credit Committee  
**FROM:** Lead Credit Risk Analyst  
**DATE:** July 15, 2026  
**SUBJECT:** Credit Portfolio Underwriting Review & Downturn Stress Testing Results  

---

## 1. Executive Summary

This memorandum provides a comprehensive credit risk assessment of the bank's active loan portfolio, which comprises **175 consumer loans** with a total outstanding exposure (Exposure at Default, or EAD) of **$2,988,000.00**. 

Under baseline underwriting conditions, the portfolio exhibits strong credit quality, with a projected **Expected Loss (EL) of $82,542.72**, representing a low **Expected Loss Rate of 2.76%**. This performance is driven by a portfolio heavily concentrated in Low-Risk underwriting grades (94.7% of exposure).

To assess portfolio resilience, we simulated a **macroeconomic downturn scenario** consisting of a **20% flat contraction in borrower gross incomes**. Under this stress scenario:
* The average borrower Probability of Default (PD) inflates from **9.77% to 10.79%**.
* Portfolio Expected Loss rises by **+$12,971.05 (+15.7%)** to a total of **$95,513.78**.
* The Expected Loss Rate degrades from **2.76% to 3.20%**.

To cover these potential losses, we recommend that the bank increase its credit loss provisioning by **$12,971.05** and implement tighter underwriting limits on high DTI applicants.

---

## 2. Risk Assessment Methodology

We built a three-layered quantitative credit risk framework to evaluate this portfolio:
1. **Underwriting Scorecard (Rules-Based)**: Applicants are graded based on Credit Score, Debt-to-Income (DTI) ratio, Loan-to-Value (LTV) ratio, and Employment Status. Scores range from 0 to 100 and are mapped to High, Medium, and Low Risk Grades.
2. **Probability of Default (PD) Modeling (Statistical)**: We trained a **Logistic Regression model** in Python using stratified 80/20 train/test splits, feature scaling, and one-hot encoding for categoricals. The model achieved a **Full Portfolio ROC-AUC of 87.11%**, showing outstanding ability to rank-order default risk.
3. **Expected Loss (EL) Integration**: For each loan, Expected Loss is calculated via live Excel formulas:
   $$\text{EL} = \text{Predicted PD} \times \text{LGD} \times \text{EAD}$$
   Where **EAD** is the requested loan amount, and **LGD** (Loss Given Default) is set at a flat regulatory standard of **45%** (assuming a 55% recovery rate through collection efforts).

---

## 3. Portfolio Risk Profile (Baseline)

Our rules-based scorecard segments the portfolio into three risk grades. The concentration of exposure is highly favorable:

| Risk Grade | Loan Count | % of Loans | Total Exposure (EAD) | % of Exposure | Average Borrower PD | Expected Loss (EL) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Low Risk** | 159 | 90.9% | $2,829,500.00 | 94.7% | 4.64% | $53,687.91 |
| **Medium Risk** | 15 | 8.6% | $152,000.00 | 5.1% | 58.79% | $26,232.36 |
| **High Risk** | 1 | 0.6% | $6,500.00 | 0.2% | 89.66% | $2,622.46 |
| **Total** | **175** | **100.0%** | **$2,988,000.00** | **100.0%** | **9.77%** | **$82,542.72** |

* **Portfolio Concentration**: 94.7% of the bank's exposure is in Low-Risk loans, creating a highly stable core.
* **Risk Disproportionality**: High and Medium risk segments make up only 5.3% of exposure but generate **35.0% of the portfolio's expected losses** ($28,854.82).

---

## 4. Downturn Stress Test Results

We simulated a recessionary shock where borrower incomes decline by 20%, inflating Debt-to-Income (DTI) ratios across the board. Feeding these stressed profiles back into the Logistic Regression model yields:

* **PD Inflation**: The average borrower PD rose by **+10.4% relative** (from 9.77% to 10.79%). This risk inflation is concentrated in borderline borrowers who migrate from Low to Medium risk.
* **Expected Loss Jump**: Expected Loss rose from **$82,542.72 to $95,513.78** ($12,971.05 absolute increase). In a downturn, the bank's credit cost rate will increase from 2.76% to 3.20% of outstanding capital.

---

## 5. Strategic Recommendations

To mitigate these risks, we recommend that the Credit Committee approve the following actions:

1. **Capital Reserves (Provisioning)**: 
   Increase the bank's credit risk allowance by **$12,971.05** immediately to absorb the projected increase in expected losses under stressed conditions, preserving capital adequacy.
2. **Tighten Underwriting Guidelines**:
   * **Cap Baseline DTI**: Establish a hard limit of **35% baseline DTI** for new loan originations. Currently, a 35% DTI inflates to 43.8% under stress, which remains within manageable bounds. 
   * **Unemployed Borrowers**: Instantly decline all unemployed applicants. Unemployed applicants in our dataset exhibited a near 100% default rate.
   * **Self-Employed Borrowers**: Require enhanced income verification (e.g., 2 years of tax returns) and apply a 5% FICO premium to self-employed applications to account for their higher default volatility.
3. **Risk-Based Pricing Adjustments**:
   Increase the interest rate margin by **150 basis points** on loans graded Medium Risk and **300 basis points** on loans graded High Risk to cover their high loss rates.
