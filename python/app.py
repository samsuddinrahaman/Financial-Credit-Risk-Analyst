import os
import pandas as pd
import numpy as np
import streamlit as st
import plotly.graph_objects as go
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression

# ==========================================
# 1. PAGE SETUP & THEME INITIALIZATION
# ==========================================
st.set_page_config(
    page_title="Credit Risk Portfolio Engine",
    page_icon="◆",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Theme Toggle State
if "theme" not in st.session_state:
    st.session_state.theme = "light"

def toggle_theme():
    st.session_state.theme = "dark" if st.session_state.theme == "light" else "light"

IS_DARK = st.session_state.theme == "dark"

# Define CSS Variables dynamically
bg_color = "#09090b" if IS_DARK else "#ffffff"
bg_subtle = "#0c0c0f" if IS_DARK else "#f9fafb"
card_color = "#0c0c0f" if IS_DARK else "#ffffff"
card_hover = "#131316" if IS_DARK else "#f4f4f5"
border_color = "#1e1e24" if IS_DARK else "#e4e4e7"
border_subtle = "#16161a" if IS_DARK else "#f0f0f2"
text_color = "#fafafa" if IS_DARK else "#09090b"
text_muted = "#71717a"
text_dim = "#52525b" if IS_DARK else "#a1a1aa"
green_color = "#22c55e" if IS_DARK else "#16a34a"
green_muted = "rgba(34,197,94,0.12)" if IS_DARK else "rgba(22,163,74,0.08)"
red_color = "#ef4444" if IS_DARK else "#dc2626"
red_muted = "rgba(239,68,68,0.12)" if IS_DARK else "rgba(220,38,38,0.08)"
amber_color = "#f59e0b" if IS_DARK else "#d97706"
amber_muted = "rgba(245,158,11,0.12)" if IS_DARK else "rgba(217,119,6,0.08)"
shadow_val = "none" if IS_DARK else "0 1px 3px rgba(0,0,0,0.04), 0 1px 2px rgba(0,0,0,0.03)"

# Inject Custom CSS Design System
custom_css = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Outfit:wght@500;600;700;800&display=swap');

/* Hide Streamlit chrome */
header[data-testid="stHeader"], #MainMenu, footer, [data-testid="stToolbar"],
[data-testid="stDecoration"], [data-testid="stStatusWidget"], .stDeployButton,
div[data-testid="stSidebarCollapsedControl"] {{
    display: none !important;
}}

/* Global Application Styling */
html, body, [data-testid="stAppViewContainer"], [data-testid="stApp"], .main, .block-container, section[data-testid="stMain"] {{
    background-color: {bg_color} !important;
    color: {text_color} !important;
    font-family: 'Inter', sans-serif !important;
}}
.block-container {{
    padding: 2rem 2.5rem 3rem !important;
    max-width: 1360px !important;
    animation: fadeIn 0.4s ease-out;
}}

@keyframes fadeIn {{
    from {{ opacity: 0; transform: translateY(8px); }}
    to {{ opacity: 1; transform: translateY(0); }}
}}

/* Custom Grid Gap */
[data-testid="stHorizontalBlock"] {{
    gap: 1.25rem !important;
}}

/* Brand Header */
.brand {{
    display: flex;
    align-items: center;
    gap: 0.5rem;
    margin-bottom: 0.2rem;
}}
.brand-icon {{
    background: linear-gradient(135deg, #6366f1, #a855f7);
    -webkit-background-clip: text !important;
    -webkit-text-fill-color: transparent !important;
    font-size: 1.65rem !important;
    font-weight: 800 !important;
}}
.brand-name {{
    background: linear-gradient(135deg, #6366f1 0%, #a855f7 50%, #ec4899 100%) !important;
    -webkit-background-clip: text !important;
    -webkit-text-fill-color: transparent !important;
    font-size: 1.5rem !important;
    font-weight: 800 !important;
    letter-spacing: -0.03em !important;
    font-family: 'Outfit', sans-serif !important;
}}
.brand-subtitle {{
    font-size: 0.8rem;
    color: {text_muted};
    margin-bottom: 1.5rem;
}}

/* Tab Styling (Pill-style) */
button[data-baseweb="tab"] {{
    background: transparent !important;
    color: {text_muted} !important;
    font-size: 0.85rem !important;
    font-weight: 600 !important;
    padding: 0.5rem 1.1rem !important;
    border: 1px solid transparent !important;
    border-radius: 7px !important;
    font-family: 'Outfit', sans-serif !important;
    transition: all 0.2s ease !important;
}}
button[data-baseweb="tab"]:hover {{
    color: {text_color} !important;
    background: {card_hover} !important;
}}
button[data-baseweb="tab"][aria-selected="true"] {{
    color: {text_color} !important;
    background: {card_color} !important;
    border-color: {border_color} !important;
}}
[data-baseweb="tab-highlight"], [data-baseweb="tab-border"] {{
    display: none !important;
}}
[data-baseweb="tab-list"] {{
    gap: 6px !important;
    background: {bg_subtle} !important;
    border: 1px solid {border_color} !important;
    border-radius: 10px !important;
    padding: 4px !important;
}}

/* Metric Cards (Glassmorphism & Micro-animations) */
.metric-card {{
    background: {"rgba(12, 12, 15, 0.7)" if IS_DARK else "rgba(255, 255, 255, 0.8)"} !important;
    backdrop-filter: blur(10px);
    border: 1px solid {border_color};
    border-radius: 12px;
    padding: 1.25rem 1.4rem;
    box-shadow: {shadow_val};
    transition: all 0.3s cubic-bezier(0.16, 1, 0.3, 1) !important;
}}
.metric-card:hover {{
    transform: translateY(-4px) !important;
    box-shadow: 0 12px 24px -10px rgba(0, 0, 0, 0.15), 0 0 12px -3px rgba(99, 102, 241, 0.08) !important;
    border-color: rgba(99, 102, 241, 0.35) !important;
}}
.metric-label {{
    font-size: 0.76rem;
    color: {text_muted};
    font-weight: 500;
    margin-bottom: 0.2rem;
    text-transform: uppercase;
    letter-spacing: 0.03em;
}}
.metric-value {{
    font-size: 1.8rem;
    font-weight: 700;
    color: {text_color};
    letter-spacing: -0.03em;
    margin-bottom: 0.2rem;
    font-family: 'Outfit', sans-serif !important;
}}
.metric-delta {{
    font-size: 0.74rem;
    font-weight: 600;
    padding: 2px 8px;
    border-radius: 6px;
    display: inline-flex;
    align-items: center;
    gap: 3px;
}}
.delta-up {{ color: {green_color}; background: {green_muted}; }}
.delta-down {{ color: {red_color}; background: {red_muted}; }}
.delta-warn {{ color: {amber_color}; background: {amber_muted}; }}

/* Chart Wrapper */
.chart-wrap {{
    background: {"rgba(12, 12, 15, 0.7)" if IS_DARK else "rgba(255, 255, 255, 0.8)"} !important;
    backdrop-filter: blur(10px);
    border: 1px solid {border_color};
    border-radius: 12px;
    padding: 1.25rem;
    box-shadow: {shadow_val};
    margin-bottom: 1rem;
    transition: all 0.3s cubic-bezier(0.16, 1, 0.3, 1) !important;
}}
.chart-wrap:hover {{
    transform: translateY(-4px) !important;
    box-shadow: 0 12px 24px -10px rgba(0, 0, 0, 0.15), 0 0 12px -3px rgba(99, 102, 241, 0.08) !important;
    border-color: rgba(99, 102, 241, 0.35) !important;
}}
.chart-header-title {{
    font-size: 0.88rem;
    font-weight: 700;
    color: {text_color};
    font-family: 'Outfit', sans-serif !important;
}}
.chart-header-sub {{
    font-size: 0.72rem;
    color: {text_dim};
    margin-bottom: 0.8rem;
}}

/* Data Tables */
.data-table-container {{
    border: 1px solid {border_color};
    border-radius: 12px;
    background: {"rgba(12, 12, 15, 0.7)" if IS_DARK else "rgba(255, 255, 255, 0.8)"} !important;
    backdrop-filter: blur(10px);
    box-shadow: {shadow_val};
    overflow: hidden;
    margin-bottom: 1rem;
    transition: all 0.3s cubic-bezier(0.16, 1, 0.3, 1) !important;
}}
.data-table-container:hover {{
    transform: translateY(-2px) !important;
    border-color: rgba(99, 102, 241, 0.25) !important;
}}
.data-table-title {{
    font-size: 0.88rem;
    font-weight: 700;
    color: {text_color};
    padding: 1.2rem 1.4rem 0.4rem;
    font-family: 'Outfit', sans-serif !important;
}}
.data-table-sub {{
    font-size: 0.72rem;
    color: {text_dim};
    padding: 0 1.4rem 0.8rem;
    border-bottom: 1px solid {border_subtle};
}}
.data-table {{
    width: 100%;
    border-collapse: separate;
    border-spacing: 0;
    font-size: 0.8rem;
}}
.data-table th {{
    text-align: left;
    padding: 0.75rem 1.4rem;
    color: {text_muted};
    font-weight: 600;
    font-size: 0.72rem;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    border-bottom: 1px solid {border_color};
    background: {bg_subtle};
    font-family: 'Outfit', sans-serif !important;
}}
.data-table td {{
    padding: 0.78rem 1.4rem;
    color: {text_color};
    border-bottom: 1px solid {border_subtle};
}}
.data-table tr:last-child td {{
    border-bottom: none;
}}
.data-table tr.total-row td {{
    font-weight: 700;
    border-top: 1px solid {border_color};
    border-bottom: double 3px {border_color};
    background: {bg_subtle};
}}

/* Status Badges */
.badge {{
    display: inline-block;
    padding: 2px 9px;
    border-radius: 6px;
    font-size: 0.72rem;
    font-weight: 600;
    text-align: center;
}}
.badge-low {{ color: {green_color}; background: {green_muted}; }}
.badge-med {{ color: {amber_color}; background: {amber_muted}; }}
.badge-high {{ color: {red_color}; background: {red_muted}; }}
.badge-default {{ color: {red_color}; background: {red_muted}; }}
.badge-good {{ color: {green_color}; background: {green_muted}; }}

/* Streamlit Input Overrides */
div[data-baseweb="select"] > div, div[data-baseweb="input"] > div, input[type="number"] {{
    background-color: {bg_subtle} !important;
    border: 1px solid {border_color} !important;
    border-radius: 8px !important;
    color: {text_color} !important;
    font-size: 0.85rem !important;
    transition: all 0.2s ease !important;
}}
div[data-baseweb="select"]:hover > div, div[data-baseweb="input"]:hover > div {{
    border-color: rgba(99, 102, 241, 0.45) !important;
}}
div[data-baseweb="select"]:focus-within > div, div[data-baseweb="input"]:focus-within > div {{
    border-color: #6366f1 !important;
    box-shadow: 0 0 0 1px #6366f1 !important;
}}
div[data-testid="stWidgetLabel"] p {{
    font-size: 0.74rem !important;
    text-transform: uppercase !important;
    letter-spacing: 0.05em !important;
    color: {text_muted} !important;
    font-weight: 600 !important;
    margin-bottom: 5px !important;
}}

/* Stress Testing Severity Alert Card */
.stress-alert-card {{
    border-radius: 12px;
    padding: 1.25rem;
    margin-top: 1rem;
    border: 1px solid transparent;
    transition: all 0.3s ease;
}}
.stress-level-low {{
    border-color: rgba(16, 185, 129, 0.3) !important;
    background: rgba(16, 185, 129, 0.06) !important;
    color: #10b981 !important;
}}
.stress-level-med {{
    border-color: rgba(245, 158, 11, 0.35) !important;
    background: rgba(245, 158, 11, 0.06) !important;
    color: #f59e0b !important;
}}
.stress-level-high {{
    border-color: rgba(244, 63, 94, 0.45) !important;
    background: rgba(244, 63, 94, 0.07) !important;
    color: #f43f5e !important;
    animation: pulse-border 1.5s infinite alternate;
}}
.stress-alert-title {{
    font-family: 'Outfit', sans-serif !important;
    font-size: 0.95rem;
    font-weight: 700;
    margin-bottom: 0.3rem;
}}
.stress-alert-desc {{
    font-size: 0.78rem;
    opacity: 0.9;
    line-height: 1.4;
}}

@keyframes pulse-border {{
    0% {{ border-color: rgba(244, 63, 94, 0.35); box-shadow: 0 0 4px rgba(244, 63, 94, 0.1); }}
    100% {{ border-color: rgba(244, 63, 94, 0.8); box-shadow: 0 0 12px rgba(244, 63, 94, 0.25); }}
}}
</style>
"""
st.markdown(custom_css, unsafe_allow_html=True)

# Helper function to calculate PMT
def excel_pmt(rate, nper, pv):
    return (rate * pv) / (1 - (1 + rate) ** (-nper))

# ==========================================
# 2. MODEL ENGINE & DATA LOADING
# ==========================================
@st.cache_resource
def load_baseline_model():
    """Trains the baseline logistic regression model on the raw dataset."""
    df_raw = pd.read_csv("data/loan_applicants_raw.csv")
    new_loan_pmt = excel_pmt(rate=0.08, nper=5, pv=df_raw['Loan_Amount_Requested'])
    df_raw['DTI'] = (df_raw['Existing_Debt'] + new_loan_pmt) / df_raw['Income']
    df_raw['LTV'] = df_raw['Loan_Amount_Requested'] / df_raw['Collateral_Value']
    
    # Preprocessing
    df_encoded = pd.get_dummies(df_raw, columns=['Employment_Status', 'Loan_Purpose'], drop_first=True, dtype=int)
    exclude_cols = ['Applicant_ID', 'Income', 'Existing_Debt', 'Loan_Amount_Requested', 'Collateral_Value', 'Default_Flag']
    feature_cols = [col for col in df_encoded.columns if col not in exclude_cols]
    
    X = df_encoded[feature_cols]
    y = df_encoded['Default_Flag']
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.20, random_state=42, stratify=y)
    
    scaler = StandardScaler()
    scaler.fit(X_train)
    
    model = LogisticRegression(random_state=42)
    model.fit(scaler.transform(X_train), y_train)
    
    return model, scaler, feature_cols, df_raw

# Initialize model
try:
    model, scaler, feature_cols, df_raw = load_baseline_model()
except Exception as e:
    st.error(f"Error loading baseline models. Please run Phase 1 and 2 scripts first. Details: {e}")
    st.stop()

# Helper function for Scorecard Calculation
def calculate_scorecard_points(fico, dti, ltv, employment):
    # FICO points
    fico_pts = 10 if fico < 580 else 30 if fico < 620 else 55 if fico < 660 else 80 if fico < 720 else 100
    # DTI points
    dti_pts = 100 if dti < 0.20 else 80 if dti < 0.35 else 55 if dti < 0.45 else 30 if dti < 0.55 else 10
    # LTV points
    ltv_pts = 100 if ltv < 0.60 else 80 if ltv < 0.80 else 55 if ltv < 1.00 else 30 if ltv < 1.20 else 10
    # Employment points
    emp_pts = 10 if employment == "Unemployed" else 60 if employment == "Self-Employed" else 100
    
    score = 0.40 * fico_pts + 0.30 * dti_pts + 0.20 * ltv_pts + 0.10 * emp_pts
    grade = "High" if score < 45 else "Medium" if score < 75 else "Low"
    
    return fico_pts, dti_pts, ltv_pts, emp_pts, score, grade

# Helper function to run model prediction on single user
def predict_pd(fico, dti, ltv, credit_history, employment, purpose):
    # Recreate encoded features matching training columns
    # training columns: ['Credit_History_Years', 'Credit_Score', 'DTI', 'LTV',
    #                    'Employment_Status_Self-Employed', 'Employment_Status_Unemployed',
    #                    'Loan_Purpose_Debt Consolidation', 'Loan_Purpose_Education',
    #                    'Loan_Purpose_Home Improvement', 'Loan_Purpose_Major Purchase']
    row_data = {
        'Credit_History_Years': [credit_history],
        'Credit_Score': [fico],
        'DTI': [dti],
        'LTV': [ltv],
        'Employment_Status_Self-Employed': [1 if employment == "Self-Employed" else 0],
        'Employment_Status_Unemployed': [1 if employment == "Unemployed" else 0],
        'Loan_Purpose_Debt Consolidation': [1 if purpose == "Debt Consolidation" else 0],
        'Loan_Purpose_Education': [1 if purpose == "Education" else 0],
        'Loan_Purpose_Home Improvement': [1 if purpose == "Home Improvement" else 0],
        'Loan_Purpose_Major Purchase': [1 if purpose == "Major Purchase" else 0]
    }
    df_row = pd.DataFrame(row_data)
    X_scaled = scaler.transform(df_row[feature_cols])
    return model.predict_proba(X_scaled)[0, 1]

# ==========================================
# 3. INTERACTIVE HEADER & TABS
# ==========================================
head_left, head_right = st.columns([7, 1.25])
with head_left:
    st.markdown("""
    <div class="brand">
        <span class="brand-icon">◆</span>
        <span class="brand-name">Credit Risk Portfolio Engine</span>
    </div>
    """, unsafe_allow_html=True)
    st.markdown('<div class="brand-subtitle">Automated Underwriting & Real-Time Stress Testing Dashboard</div>', unsafe_allow_html=True)
with head_right:
    theme_label = "☀️ Light Mode" if IS_DARK else "🌙 Dark Mode"
    st.button(theme_label, on_click=toggle_theme, width='stretch')

# Build baseline dataset metrics
df_base = df_raw.copy()
new_loan_pmt = excel_pmt(0.08, 5, df_base['Loan_Amount_Requested'])
df_base['DTI'] = (df_base['Existing_Debt'] + new_loan_pmt) / df_base['Income']
df_base['LTV'] = df_base['Loan_Amount_Requested'] / df_base['Collateral_Value']
df_base['Predicted_PD'] = model.predict_proba(scaler.transform(pd.get_dummies(df_base, columns=['Employment_Status', 'Loan_Purpose'], drop_first=True, dtype=int)[feature_cols]))[:, 1]
df_base['EL'] = df_base['Predicted_PD'] * 0.45 * df_base['Loan_Amount_Requested']

# Apply Scorecard to df_base for grading
fico_pts_list = []
dti_pts_list = []
ltv_pts_list = []
emp_pts_list = []
score_list = []
grades = []
for idx, r in df_base.iterrows():
    fico_p, dti_p, ltv_p, emp_p, score, grade = calculate_scorecard_points(r['Credit_Score'], r['DTI'], r['LTV'], r['Employment_Status'])
    fico_pts_list.append(fico_p)
    dti_pts_list.append(dti_p)
    ltv_pts_list.append(ltv_p)
    emp_pts_list.append(emp_p)
    score_list.append(score)
    grades.append(grade)

df_base['FICO_pts'] = fico_pts_list
df_base['DTI_pts'] = dti_pts_list
df_base['LTV_pts'] = ltv_pts_list
df_base['Emp_pts'] = emp_pts_list
df_base['Score'] = score_list
df_base['Grade'] = grades

tab1, tab2, tab3 = st.tabs(["📊 Portfolio Dashboard", "⚡ Stress Testing Sandbox", "🔍 Underwriter Sandbox"])

# Plotly styling based on theme
PLOT_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="DM Sans, sans-serif", color="#71717a" if not IS_DARK else "#a1a1aa", size=11),
    margin=dict(l=0, r=0, t=10, b=0),
    xaxis=dict(
        gridcolor="rgba(0,0,0,0.04)" if not IS_DARK else "rgba(255,255,255,0.04)",
        zerolinecolor="rgba(0,0,0,0.04)" if not IS_DARK else "rgba(255,255,255,0.04)",
        tickfont=dict(size=10, color="#71717a"),
    ),
    yaxis=dict(
        gridcolor="rgba(0,0,0,0.04)" if not IS_DARK else "rgba(255,255,255,0.04)",
        zerolinecolor="rgba(0,0,0,0.04)" if not IS_DARK else "rgba(255,255,255,0.04)",
        tickfont=dict(size=10, color="#71717a"),
    ),
)

# ==========================================
# TAB 1: PORTFOLIO DASHBOARD
# ==========================================
with tab1:
    # KPI Row
    total_ead = df_base['Loan_Amount_Requested'].sum()
    total_el = df_base['EL'].sum()
    el_rate = total_el / total_exposure if 'total_exposure' in locals() else total_el / total_ead
    avg_pd = df_base['Predicted_PD'].mean()
    
    k1, k2, k3, k4 = st.columns(4)
    with k1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Total Portfolio Exposure (EAD)</div>
            <div class="metric-value">${total_ead:,.0f}</div>
            <div class="metric-delta delta-up">→ Normal</div>
        </div>
        """, unsafe_allow_html=True)
    with k2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Total Expected Loss (EL)</div>
            <div class="metric-value">${total_el:,.0f}</div>
            <div class="metric-delta delta-up">→ Target Range</div>
        </div>
        """, unsafe_allow_html=True)
    with k3:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Portfolio EL Rate</div>
            <div class="metric-value">{el_rate:.2%}</div>
            <div class="metric-delta delta-up">→ Target < 3.5%</div>
        </div>
        """, unsafe_allow_html=True)
    with k4:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Average Borrower PD</div>
            <div class="metric-value">{avg_pd:.2%}</div>
            <div class="metric-delta delta-up">→ Strong Quality</div>
        </div>
        """, unsafe_allow_html=True)
        
    st.write("")
    
    # Graphs Row
    g1, g2 = st.columns([1, 1])
    
    # Risk Grade Counts
    grade_counts = df_base['Grade'].value_counts().reindex(["Low", "Medium", "High"], fill_value=0)
    with g1:
        st.markdown("""
        <div class="chart-wrap">
            <div class="chart-header-title">Risk Grade Distribution</div>
            <div class="chart-header-sub">Number of active accounts in each underwriting grade</div>
        """, unsafe_allow_html=True)
        fig_bar = go.Figure(go.Bar(
            x=grade_counts.index,
            y=grade_counts.values,
            marker_color=['#16a34a', '#d97706', '#dc2626'],
            width=0.45
        ))
        fig_bar.update_layout(PLOT_LAYOUT, height=220)
        st.plotly_chart(fig_bar, width='stretch', config={"displayModeBar": False})
        st.markdown("</div>", unsafe_allow_html=True)
        
    # Exposure Concentration
    grade_exp = df_base.groupby('Grade')['Loan_Amount_Requested'].sum().reindex(["Low", "Medium", "High"], fill_value=0)
    with g2:
        st.markdown("""
        <div class="chart-wrap">
            <div class="chart-header-title">Exposure Concentration</div>
            <div class="chart-header-sub">Distribution of total credit capital (EAD) by risk grade</div>
        """, unsafe_allow_html=True)
        fig_pie = go.Figure(go.Pie(
            labels=grade_exp.index,
            values=grade_exp.values,
            hole=0.6,
            marker=dict(colors=['#16a34a', '#d97706', '#dc2626']),
            textinfo='percent'
        ))
        fig_pie.update_layout(PLOT_LAYOUT, height=220, showlegend=True, legend=dict(orientation="h", y=-0.1, x=0.25))
        st.plotly_chart(fig_pie, width='stretch', config={"displayModeBar": False})
        st.markdown("</div>", unsafe_allow_html=True)
        
    # Concentration Table & Top 10 exposures
    t1, t2 = st.columns([1.2, 1.8])
    
    with t1:
        # Build HTML table for Risk Concentration
        table1_rows = ""
        for g in ["Low", "Medium", "High"]:
            df_g = df_base[df_base['Grade'] == g]
            cnt = len(df_g)
            exp = df_g['Loan_Amount_Requested'].sum()
            avg_pd_g = df_g['Predicted_PD'].mean() if cnt > 0 else 0
            el_g = df_g['EL'].sum()
            table1_rows += f"<tr><td><b>{g}</b></td><td style='text-align: right;'>{cnt}</td><td style='text-align: right;'>${exp:,.0f}</td><td style='text-align: right;'>{avg_pd_g:.1%}</td><td style='text-align: right;'>${el_g:,.0f}</td></tr>"
            
        html1 = (
            f'<div class="data-table-container">'
            f'<div class="data-table-title">Risk Concentration Analysis</div>'
            f'<div class="data-table-sub">Dynamic segment aggregations pointing to main ledger</div>'
            f'<table class="data-table">'
            f'<thead><tr><th>Grade</th><th style="text-align: right;">Count</th><th style="text-align: right;">Exposure</th><th style="text-align: right;">Avg PD</th><th style="text-align: right;">Exp Loss</th></tr></thead>'
            f'<tbody>{table1_rows}'
            f'<tr class="total-row"><td>Total</td><td style="text-align: right;">{len(df_base)}</td><td style="text-align: right;">${total_ead:,.0f}</td><td style="text-align: right;">{avg_pd:.1%}</td><td style="text-align: right;">${total_el:,.0f}</td></tr>'
            f'</tbody></table></div>'
        )
        st.markdown(html1, unsafe_allow_html=True)
        
    with t2:
        # Build HTML table for Top 10 exposures
        table2_rows = ""
        df_top10 = df_base.sort_values(by='EL', ascending=False).head(10)
        for idx, (index, r) in enumerate(df_top10.iterrows(), start=1):
            badge_class = f"badge-{r['Grade'].lower()}"
            table2_rows += (
                f"<tr><td><b>{idx}</b></td><td>{r['Applicant_ID']}</td>"
                f"<td><span class=\"badge {badge_class}\">{r['Grade']}</span></td>"
                f"<td style=\"text-align: right;\">{r['Credit_Score']}</td>"
                f"<td style=\"text-align: right;\">{r['Predicted_PD']:.1%}</td>"
                f"<td style=\"text-align: right;\">${r['Loan_Amount_Requested']:,.0f}</td>"
                f"<td style=\"text-align: right; font-weight: 600; color: #dc2626;\">${r['EL']:,.0f}</td></tr>"
            )
            
        html2 = (
            f'<div class="data-table-container">'
            f'<div class="data-table-title">Top 10 Risk Exposures</div>'
            f'<div class="data-table-sub">Active ledger lines sorted by Expected Loss (EL) descending</div>'
            f'<table class="data-table">'
            f'<thead><tr><th>Rank</th><th>Applicant ID</th><th>Risk Grade</th><th style="text-align: right;">FICO</th><th style="text-align: right;">PD</th><th style="text-align: right;">Exposure</th><th style="text-align: right;">Expected Loss</th></tr></thead>'
            f'<tbody>{table2_rows}</tbody></table></div>'
        )
        st.markdown(html2, unsafe_allow_html=True)

# ==========================================
# TAB 2: STRESS TESTING SANDBOX
# ==========================================
with tab2:
    col_left, col_right = st.columns([1, 2.5])
    
    with col_left:
        st.markdown('<div class="chart-wrap" style="height: 100%;">', unsafe_allow_html=True)
        st.markdown("##### Downturn Parameters")
        st.markdown("Simulate macroeconomic stress scenarios in real-time.")
        
        # Sliders
        inc_shock = st.slider("Borrower Income Shock (%)", min_value=0, max_value=50, value=20, step=5)
        asset_haircut = st.slider("Collateral Value Haircut (%)", min_value=0, max_value=40, value=15, step=5)
        
        st.markdown("---")
        st.markdown("**Economic Rationale**:")
        st.write(f"- A **{inc_shock}% income shock** increases borrower DTI ratios by **{1/(1 - inc_shock/100) - 1:.1%}** relative, stretching budget capacities.")
        st.write(f"- A **{asset_haircut}% asset haircut** represents a real-estate contraction, increasing loan-to-value (LTV) ratios by **{1/(1 - asset_haircut/100) - 1:.1%}**.")
        st.write("- higher DTI and LTV feed into the model to predict stressed default probabilities (PDs) non-linearly.")
        st.markdown("</div>", unsafe_allow_html=True)

    # Recalculate Stressed PDs and Expected Losses
    df_stressed = df_base.copy()
    if inc_shock > 0:
        df_stressed['Income'] = df_base['Income'] * (1 - inc_shock/100)
    if asset_haircut > 0:
        df_stressed['Collateral_Value'] = df_base['Collateral_Value'] * (1 - asset_haircut/100)
        
    # Recalculate DTI and LTV
    new_loan_pmt = excel_pmt(0.08, 5, df_stressed['Loan_Amount_Requested'])
    df_stressed['DTI'] = (df_stressed['Existing_Debt'] + new_loan_pmt) / df_stressed['Income']
    df_stressed['LTV'] = df_stressed['Loan_Amount_Requested'] / df_stressed['Collateral_Value']
    
    # Stress PDs
    df_stressed_encoded = pd.get_dummies(df_stressed, columns=['Employment_Status', 'Loan_Purpose'], drop_first=True, dtype=int)
    X_str = df_stressed_encoded[feature_cols]
    df_base['Stressed_PD'] = model.predict_proba(scaler.transform(X_str))[:, 1]
    df_base['Stressed_EL'] = df_base['Stressed_PD'] * 0.45 * df_base['Loan_Amount_Requested']
    
    # Calculate Stressed Metrics
    total_stress_el = df_base['Stressed_EL'].sum()
    stress_el_rate = total_stress_el / total_ead
    avg_stress_pd = df_base['Stressed_PD'].mean()
    
    el_delta_usd = total_stress_el - total_el
    el_delta_pct = (total_stress_el - total_el) / total_el if total_el > 0 else 0
    pd_delta = avg_stress_pd - avg_pd
    
    with col_right:
        # KPI Row
        sk1, sk2, sk3 = st.columns(3)
        with sk1:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">Stressed Expected Loss (EL)</div>
                <div class="metric-value">${total_stress_el:,.0f}</div>
                <div class="metric-delta delta-down">+{el_delta_pct:.1%} vs Base</div>
            </div>
            """, unsafe_allow_html=True)
        with sk2:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">Stressed EL Loss Rate</div>
                <div class="metric-value">{stress_el_rate:.2%}</div>
                <div class="metric-delta {"delta-down" if stress_el_rate > el_rate else "delta-up"}">+{stress_el_rate-el_rate:.2%} absolute</div>
            </div>
            """, unsafe_allow_html=True)
        with sk3:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">Stressed Average Borrower PD</div>
                <div class="metric-value">{avg_stress_pd:.2%}</div>
                <div class="metric-delta delta-down">+{pd_delta:.2%} absolute</div>
            </div>
            """, unsafe_allow_html=True)
            
        st.write("")
        
        # Comparison Plots
        g3, g4 = st.columns(2)
        
        with g3:
            st.markdown("""
            <div class="chart-wrap">
                <div class="chart-header-title">Total expected Loss (USD)</div>
                <div class="chart-header-sub">Expected Loss comparison: Baseline vs Stressed scenario</div>
            """, unsafe_allow_html=True)
            fig_el = go.Figure(go.Bar(
                x=['Baseline', 'Stressed Scenario'],
                y=[total_el, total_stress_el],
                marker_color=['#4F81BD', '#C00000'],
                width=0.4
            ))
            fig_el.update_layout(PLOT_LAYOUT, height=220)
            st.plotly_chart(fig_el, width='stretch', config={"displayModeBar": False})
            st.markdown("</div>", unsafe_allow_html=True)
            
        with g4:
            st.markdown("""
            <div class="chart-wrap">
                <div class="chart-header-title">Portfolio Expected Loss Rate (%)</div>
                <div class="chart-header-sub">Loss Rate comparison: Baseline vs Stressed scenario</div>
            """, unsafe_allow_html=True)
            fig_rate = go.Figure(go.Bar(
                x=['Baseline', 'Stressed Scenario'],
                y=[el_rate*100, stress_el_rate*100],
                marker_color=['#4F81BD', '#C00000'],
                width=0.4
            ))
            fig_rate.update_layout(PLOT_LAYOUT, height=220)
            st.plotly_chart(fig_rate, width='stretch', config={"displayModeBar": False})
            st.markdown("</div>", unsafe_allow_html=True)
            
        # Dynamic Stress Severity Card
        if inc_shock <= 15:
            severity = "low"
            title = "💚 STABLE PORTFOLIO QUALITY"
            description = f"Under mild stress ({inc_shock}% income shock, {asset_haircut}% asset haircut), the portfolio remains highly resilient. Total expected losses rise by +${el_delta_usd:,.0f} (+{el_delta_pct:.1%}). No immediate underwriting shifts are required."
        elif inc_shock <= 30:
            severity = "med"
            title = "💛 CAPITAL CAPACITY IMPACTED"
            description = f"Under moderate stress ({inc_shock}% income shock, {asset_haircut}% asset haircut), portfolio losses rise by +${el_delta_usd:,.0f} (+{el_delta_pct:.1%}) to {stress_el_rate:.2%} loss rate. Recommend increasing credit reserves and reviewing applicants with DTI above 40%."
        else:
            severity = "high"
            title = "❤️ CRITICAL: CAPITAL ADEQUACY ALERT!"
            description = f"WARNING: Severe economic downturn simulated ({inc_shock}% income shock, {asset_haircut}% asset haircut). Expected losses jump by +${el_delta_usd:,.0f} (+{el_delta_pct:.1%}). Take action immediately: cap baseline DTI at 35%, halt unemployed originations, and provision ${el_delta_usd:,.0f} in capital reserves."
            
        st.markdown(f"""
        <div class="stress-alert-card stress-level-{severity}">
            <div class="stress-alert-title">{title}</div>
            <div class="stress-alert-desc">{description}</div>
        </div>
        """, unsafe_allow_html=True)

# ==========================================
# TAB 3: UNDERWRITER SANDBOX
# ==========================================
with tab3:
    col_sb_left, col_sb_right = st.columns([1.2, 1.8])
    
    with col_sb_left:
        st.markdown('<div class="chart-wrap">', unsafe_allow_html=True)
        st.markdown("##### Underwriter Parameters")
        st.markdown("Select an applicant and modify parameters to run a what-if risk sandbox.")
        
        # Dropdown
        selected_id = st.selectbox("Search Applicant ID", df_base['Applicant_ID'].tolist())
        
        # Fetch selected applicant baseline
        app_base = df_base[df_base['Applicant_ID'] == selected_id].iloc[0]
        
        st.markdown("---")
        # Sandbox sliders pre-populated with baseline values
        sandbox_fico = st.slider("Credit Score (FICO)", min_value=500, max_value=850, value=int(app_base['Credit_Score']), step=5)
        sandbox_income = st.number_input("Annual Income ($)", min_value=10000, max_value=500000, value=int(app_base['Income']), step=1000)
        sandbox_debt = st.number_input("Existing Annual Debt Payments ($)", min_value=0, max_value=100000, value=int(app_base['Existing_Debt']), step=500)
        sandbox_loan = st.number_input("Loan Amount Requested ($)", min_value=1000, max_value=150000, value=int(app_base['Loan_Amount_Requested']), step=500)
        sandbox_collateral = st.number_input("Collateral Value ($)", min_value=1000, max_value=500000, value=int(app_base['Collateral_Value']), step=1000)
        sandbox_emp = st.selectbox("Employment Status", ["Employed", "Self-Employed", "Unemployed"], index=["Employed", "Self-Employed", "Unemployed"].index(app_base['Employment_Status']))
        sandbox_purpose = st.selectbox("Loan Purpose", ["Debt Consolidation", "Home Improvement", "Business", "Education", "Major Purchase"], index=["Debt Consolidation", "Home Improvement", "Business", "Education", "Major Purchase"].index(app_base['Loan_Purpose']))
        sandbox_history = st.number_input("Credit History Years", min_value=1, max_value=50, value=int(app_base['Credit_History_Years']), step=1)
        
        st.markdown("</div>", unsafe_allow_html=True)

    # Recalculate in real-time
    sandbox_pmt = excel_pmt(0.08, 5, sandbox_loan)
    sandbox_dti = (sandbox_debt + sandbox_pmt) / sandbox_income
    sandbox_ltv = sandbox_loan / sandbox_collateral
    
    # Calculate scorecard score
    fico_pts, dti_pts, ltv_pts, emp_pts, s_score, s_grade = calculate_scorecard_points(sandbox_fico, sandbox_dti, sandbox_ltv, sandbox_emp)
    
    # Predict statistical PD
    s_pd = predict_pd(sandbox_fico, sandbox_dti, sandbox_ltv, sandbox_history, sandbox_emp, sandbox_purpose)
    s_el = s_pd * 0.45 * sandbox_loan
    
    with col_sb_right:
        # Risk Score Gauge Chart
        st.markdown("""
        <div class="chart-wrap" style="margin-bottom: 1.25rem; padding: 1rem 1rem 0.5rem;">
            <div class="chart-header-title" style="text-align: center;">Interactive Sandbox Underwriting Score</div>
        """, unsafe_allow_html=True)
        
        fig_gauge = go.Figure(go.Indicator(
            mode="gauge+number",
            value=s_score,
            domain={'x': [0, 1], 'y': [0, 1]},
            number={'font': {'size': 32, 'family': 'Outfit, sans-serif', 'color': text_color}, 'suffix': ' / 100'},
            gauge={
                'axis': {'range': [0, 100], 'tickwidth': 1, 'tickcolor': text_muted, 'tickfont': {'size': 9}},
                'bar': {'color': '#6366f1', 'thickness': 0.22},
                'bgcolor': bg_subtle,
                'borderwidth': 1,
                'bordercolor': border_color,
                'steps': [
                    {'range': [0, 45], 'color': 'rgba(244, 63, 94, 0.12)'},
                    {'range': [45, 75], 'color': 'rgba(245, 158, 11, 0.12)'},
                    {'range': [75, 100], 'color': 'rgba(16, 185, 129, 0.12)'}
                ],
                'threshold': {
                    'line': {'color': '#6366f1', 'width': 3},
                    'thickness': 0.75,
                    'value': s_score
                }
            }
        ))
        fig_gauge.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=30, r=30, t=10, b=0),
            height=140
        )
        st.plotly_chart(fig_gauge, width='stretch', config={"displayModeBar": False})
        st.markdown("</div>", unsafe_allow_html=True)

        # Compare Baseline vs Sandbox Side by side
        sb_c1, sb_c2 = st.columns(2)
        
        # Baseline Profile Card
        with sb_c1:
            st.markdown(f"""
            <div class="data-table-container">
                <div class="data-table-title" style="color: {text_muted};">Baseline Risk Profile</div>
                <div class="data-table-sub">Original submitted metrics (EAD-Sorted Index)</div>
                <table class="data-table">
                    <tr><td>Applicant ID</td><td><b>{app_base['Applicant_ID']}</b></td></tr>
                    <tr><td>Risk Score</td><td><b>{app_base['Score']:.1f} / 100</b></td></tr>
                    <tr><td>Risk Grade</td><td><span class="badge badge-{app_base['Grade'].lower()}">{app_base['Grade']}</span></td></tr>
                    <tr><td>Statistical PD</td><td><b>{app_base['Predicted_PD']:.2%}</b></td></tr>
                    <tr><td>Expected Loss (EL)</td><td style="color: #dc2626; font-weight: 600;">${app_base['EL']:,.2f}</td></tr>
                    <tr><td>DTI Ratio</td><td>{app_base['DTI']:.1%}</td></tr>
                    <tr><td>LTV Ratio</td><td>{app_base['LTV']:.1%}</td></tr>
                </table>
            </div>
            """, unsafe_allow_html=True)
            
        # Sandbox Profile Card
        with sb_c2:
            badge_class = f"badge-{s_grade.lower()}"
            st.markdown(f"""
            <div class="data-table-container" style="border-color: #2563eb;">
                <div class="data-table-title" style="color: #2563eb;">What-If Risk Profile</div>
                <div class="data-table-sub">Recalculated in real-time based on sandbox sliders</div>
                <table class="data-table">
                    <tr><td>Applicant ID</td><td><b>{app_base['Applicant_ID']} (Modified)</b></td></tr>
                    <tr><td>Risk Score</td><td style="color: #2563eb;"><b>{s_score:.1f} / 100</b></td></tr>
                    <tr><td>Risk Grade</td><td><span class="badge {badge_class}">{s_grade}</span></td></tr>
                    <tr><td>Statistical PD</td><td style="color: #2563eb;"><b>{s_pd:.2%}</b></td></tr>
                    <tr><td>Expected Loss (EL)</td><td style="color: #dc2626; font-weight: 600;">${s_el:,.2f}</td></tr>
                    <tr><td>DTI Ratio</td><td>{sandbox_dti:.1%}</td></tr>
                    <tr><td>LTV Ratio</td><td>{sandbox_ltv:.1%}</td></tr>
                </table>
            </div>
            """, unsafe_allow_html=True)
            
        # Detailed scorecard points breakdown table
        st.markdown(f"""
        <div class="data-table-container">
            <div class="data-table-title">Underwriting Scorecard Points Breakdown</div>
            <div class="data-table-sub">Comparative points allocated to risk metrics (Higher points = Lower risk)</div>
            <table class="data-table">
                <thead>
                    <tr>
                        <th>Risk Metric</th>
                        <th>Baseline Value</th>
                        <th style="text-align: center;">Baseline Points</th>
                        <th>Sandbox Value</th>
                        <th style="text-align: center;">Sandbox Points</th>
                    </tr>
                </thead>
                <tbody>
                    <tr>
                        <td><b>Credit Score (FICO)</b></td>
                        <td>{app_base['Credit_Score']}</td>
                        <td style="text-align: center;">{app_base['FICO_pts']}</td>
                        <td style="color: #2563eb;">{sandbox_fico}</td>
                        <td style="text-align: center; color: #2563eb; font-weight: 600;">{fico_pts}</td>
                    </tr>
                    <tr>
                        <td><b>Debt-to-Income (DTI)</b></td>
                        <td>{app_base['DTI']:.1%}</td>
                        <td style="text-align: center;">{app_base['DTI_pts']}</td>
                        <td style="color: #2563eb;">{sandbox_dti:.1%}</td>
                        <td style="text-align: center; color: #2563eb; font-weight: 600;">{dti_pts}</td>
                    </tr>
                    <tr>
                        <td><b>Loan-to-Value (LTV)</b></td>
                        <td>{app_base['LTV']:.1%}</td>
                        <td style="text-align: center;">{app_base['LTV_pts']}</td>
                        <td style="color: #2563eb;">{sandbox_ltv:.1%}</td>
                        <td style="text-align: center; color: #2563eb; font-weight: 600;">{ltv_pts}</td>
                    </tr>
                    <tr>
                        <td><b>Employment Status</b></td>
                        <td>{app_base['Employment_Status']}</td>
                        <td style="text-align: center;">{app_base['Emp_pts']}</td>
                        <td style="color: #2563eb;">{sandbox_emp}</td>
                        <td style="text-align: center; color: #2563eb; font-weight: 600;">{emp_pts}</td>
                    </tr>
                    <tr class="total-row">
                        <td>Total Risk Score</td>
                        <td>—</td>
                        <td style="text-align: center;">{app_base['Score']:.1f}</td>
                        <td>—</td>
                        <td style="text-align: center; color: #2563eb;">{s_score:.1f}</td>
                    </tr>
                </tbody>
            </table>
        </div>
        """, unsafe_allow_html=True)
        
        # Display credit decision message based on sandbox grade
        if s_grade == "Low":
            st.success("✔️ **Underwriting Decision Guideline**: **APPROVED** (Low Risk Grade). The borrower exhibits strong credit scores, sufficient income coverage, and low default probability.")
        elif s_grade == "Medium":
            st.info("ℹ️ **Underwriting Decision Guideline**: **REFER TO COMMITTEE** (Medium Risk Grade). Underwriting guidelines recommend manual review. Consider requesting additional collateral or charging a higher interest rate margin.")
        else:
            st.error("❌ **Underwriting Decision Guideline**: **DECLINE** (High Risk Grade). The applicant presents elevated credit risk, high debt ratios, or poor credit history, resulting in a high default probability.")
