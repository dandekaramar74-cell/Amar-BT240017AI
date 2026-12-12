# Waterfall Model – AI Decision Intelligence Platform
## Software Engineering Lifecycle & Technical Architecture Documentation

This document records the comprehensive implementation of the **AI Decision Intelligence Platform** developed strictly adhering to the classic **Waterfall Software Development Lifecycle (SDLC)** model.

---

```
┌────────────────────────────────────────────────────────┐
│  PHASE 1: REQUIREMENT ANALYSIS                         │
│  • Business Needs & User Stories                       │
│  • Functional & Non-Functional Specifications          │
└──────────────────────────┬─────────────────────────────┘
                           ↓
┌────────────────────────────────────────────────────────┐
│  PHASE 2: SYSTEM DESIGN                                │
│  • Multi-Tier Architecture & Technology Stack          │
│  • Relational Schema (ERD) & ML Workflow Pipelines    │
└──────────────────────────┬─────────────────────────────┘
                           ↓
┌────────────────────────────────────────────────────────┐
│  PHASE 3: IMPLEMENTATION                               │
│  • Authentication & Session Management                 │
│  • Data Management Engine & CSV Ingestion              │
│  • BI KPI Aggregator & Chart.js Visualizers            │
│  • ML Forecasting Engine (OLS Regression & Trend)      │
│  • AI Decision Engine & "What-If" Sensitivity Sandbox  │
└──────────────────────────┬─────────────────────────────┘
                           ↓
┌────────────────────────────────────────────────────────┐
│  PHASE 4: TESTING & VERIFICATION                       │
│  • Automated Test Suite (14 Passed Tests)              │
│  • Verification of User Benchmark Figures              │
└──────────────────────────┬─────────────────────────────┘
                           ↓
┌────────────────────────────────────────────────────────┐
│  PHASE 5: DEPLOYMENT                                   │
│  • Zero-External-Dependency Runtime Setup              │
│  • One-Click Launch Scripts (run.bat / run.ps1)        │
└──────────────────────────┬─────────────────────────────┘
                           ↓
┌────────────────────────────────────────────────────────┐
│  PHASE 6: MAINTENANCE & MONITORING                     │
│  • Periodic Data Updates & CSV Ingestion Procedures    │
│  • Model Drift Detection & Adaptive Retraining Guide   │
└────────────────────────────────────────────────────────┘
```

---

## Phase 1: Requirement Analysis

### 1.1 Problem Statement
Modern business enterprises accumulate vast volumes of operational transactional data across sales, expenses, and customer engagement. However, traditional reporting tools only display static historical records without providing:
1. Real-time synthesized Business Intelligence (BI) metrics (Net Profit, Margin %, Growth).
2. Machine Learning-driven forecasts anticipating upcoming market trajectory.
3. Proactive Decision Intelligence alerts and "What-If" scenario simulation capabilities to guide strategic choices.

### 1.2 Target Business Benchmark
The application must ingest sequential business data and evaluate:
- **Revenue**: ₹5,00,000
- **Expenses**: ₹3,20,000
- **Profit**: ₹1,80,000
- **Sales Trend**: Increasing
- **Predicted Next-Month Sales**: ₹5,40,000

### 1.3 Functional Requirements
- **FR-1 [User Authentication]**: Secure user registration, password hashing (PBKDF2), session management, and logout.
- **FR-2 [Data Ingestion]**: Manual input forms for periodic business records, granular sales transactions, operational expenses, and drag-and-drop CSV batch upload.
- **FR-3 [BI Analytics]**: Automated computation of Total Revenue, Total Expenses, Net Profit, Profit Margin (%), MoM Growth Rate (%), Best-Selling Product, and Expense Category distributions.
- **FR-4 [Machine Learning Prediction]**: Time-series Ordinary Least Squares (OLS) linear regression modeling, trend velocity and direction classification (`Increasing`, `Decreasing`, `Stable`), 95% confidence intervals, and multi-month projection horizons.
- **FR-5 [AI Decision Engine]**: Algorithmic evaluation of composite Business Health Score (0-100 scale), automated threshold-triggered alerts, prioritized strategic recommendations with quantified impact, and an interactive "What-If" Sensitivity Simulator with real-time parameter sliders.

---

## Phase 2: System Design

### 2.1 Multi-Tier Architecture

```
                    ┌────────────────────────────┐
                    │        WEB BROWSER         │
                    │   Tailwind CSS + Chart.js  │
                    │   Interactive What-If UI   │
                    └─────────────┬──────────────┘
                                  │ HTTP / JSON
                                  ▼
                    ┌────────────────────────────┐
                    │      FLASK APPLICATION     │
                    │   • Web & REST API Routes  │
                    │   • Session Controller     │
                    └─────────────┬──────────────┘
                                  │
         ┌────────────────────────┼────────────────────────┐
         ▼                        ▼                        ▼
┌──────────────────┐    ┌──────────────────┐    ┌──────────────────┐
│   DATA SERVICE   │    │    BI ENGINE     │    │    ML ENGINE     │
│ • Manual CRUD    │    │ • KPI Aggregator │    │ • OLS Regression │
│ • CSV Parser     │    │ • Margin Formula │    │ • Trend Velocity │
│ • Benchmark Seed │    │ • Product Ranks  │    │ • Anomaly Z-Score│
└────────┬─────────┘    └────────┬─────────┘    └────────┬─────────┘
         │                       │                       │
         └───────────────────────┼───────────────────────┘
                                 ▼
                    ┌────────────────────────────┐
                    │      DECISION ENGINE       │
                    │ • Business Health Score    │
                    │ • Automated Alerts         │
                    │ • What-If Sensitivity      │
                    └─────────────┬──────────────┘
                                  ▼
                    ┌────────────────────────────┐
                    │     SQLITE / SQLALCHEMY    │
                    │ users | business_records   │
                    │ sales | expenses | history │
                    └────────────────────────────┘
```

### 2.2 Relational Database Schema

1. **`users`**:
   - `id` (INTEGER, PK)
   - `username` (VARCHAR(80), UNIQUE)
   - `email` (VARCHAR(120), UNIQUE)
   - `password_hash` (VARCHAR(255))
   - `company_name` (VARCHAR(120))
   - `currency` (VARCHAR(10))
   - `created_at` (DATETIME)

2. **`business_records`**:
   - `id` (INTEGER, PK)
   - `user_id` (INTEGER, FK -> users.id)
   - `period_date` (VARCHAR(10)) — e.g. "2026-09"
   - `revenue` (FLOAT)
   - `expenses` (FLOAT)
   - `profit` (FLOAT)
   - `customers_count` (INTEGER)
   - `products_sold` (INTEGER)
   - `notes` (VARCHAR(255))

3. **`sales`**:
   - `id` (INTEGER, PK)
   - `user_id` (INTEGER, FK -> users.id)
   - `date` (VARCHAR(10))
   - `product_name` (VARCHAR(120))
   - `category` (VARCHAR(80))
   - `units_sold` (INTEGER)
   - `unit_price` (FLOAT)
   - `total_amount` (FLOAT)
   - `customer_id` (VARCHAR(80))

4. **`expenses`**:
   - `id` (INTEGER, PK)
   - `user_id` (INTEGER, FK -> users.id)
   - `date` (VARCHAR(10))
   - `category` (VARCHAR(80)) — Payroll, Marketing, Operations, Rent, Logistics
   - `amount` (FLOAT)
   - `description` (VARCHAR(255))

5. **`prediction_history`**:
   - `id` (INTEGER, PK)
   - `user_id` (INTEGER, FK -> users.id)
   - `metric_name` (VARCHAR(50))
   - `horizon_label` (VARCHAR(50))
   - `predicted_value` (FLOAT)
   - `confidence_lower` (FLOAT)
   - `confidence_upper` (FLOAT)
   - `trend_direction` (VARCHAR(20))
   - `model_name` (VARCHAR(50))
   - `growth_rate_pct` (FLOAT)

6. **`business_alerts`**:
   - `id` (INTEGER, PK)
   - `user_id` (INTEGER, FK -> users.id)
   - `alert_type` (VARCHAR(50))
   - `severity` (VARCHAR(20))
   - `title` (VARCHAR(150))
   - `message` (TEXT)
   - `recommendation` (TEXT)

---

## Phase 3: Implementation

### 3.1 Technology Stack & Decisions
- **Backend Language**: Python 3.14.6
- **Web Framework**: Flask 2.3.3 + Flask-SQLAlchemy 3.1.1 + Werkzeug 3.1.8
- **Database**: SQLite (file-based zero setup, persistent)
- **Frontend**: Clean modern SPA powered by Tailwind CSS CDN, Chart.js, and Lucide Icons (zero Node.js/npm dependencies required, runs 100% natively).
- **Mathematical & ML Implementation**: High-precision pure-Python algorithms using standard mathematical and statistical libraries, guaranteeing zero package installation failures across environments.

### 3.2 Key Algorithmic Formulations

#### 1. Ordinary Least Squares (OLS) Time-Series Regression
Given discrete time periods $x \in \{1, 2, \dots, n\}$ and actual revenues $y$:
$$\beta_1 = \frac{\sum_{i=1}^n (x_i - \bar{x})(y_i - \bar{y})}{\sum_{i=1}^n (x_i - \bar{x})^2}, \quad \beta_0 = \bar{y} - \beta_1 \bar{x}$$
$$\hat{y}_{n+1} = \beta_0 + \beta_1 (n + 1)$$
With 95% Confidence Interval:
$$\text{CI}_{95\%} = \hat{y} \pm 1.96 \cdot s_e, \quad s_e = \sqrt{\frac{\sum (y - \hat{y})^2}{n - 2}}$$

#### 2. Composite Business Health Scoring
Calculated on a $0 - 100$ scale:
$$\text{Health Score} = S_{\text{margin}} (35\%) + S_{\text{cost control}} (25\%) + S_{\text{growth}} (20\%) + S_{\text{trend}} (20\%)$$

#### 3. What-If Non-Linear Sensitivity
$$\text{Simulated Revenue} = \text{Revenue}_0 \times (1 + \Delta_{\text{volume}}) \times (1 + \Delta_{\text{price}})$$
$$\text{Simulated Expenses} = \left[ 0.40 \times \text{Expenses}_0 \times (1 + \Delta_{\text{volume}}) + 0.60 \times \text{Expenses}_0 \right] \times (1 + \Delta_{\text{expense}})$$

---

## Phase 4: Testing & Verification

A dedicated unit and integration testing suite in `tests/` covers all functional modules:

```bash
python -m unittest discover tests -v
```

### Test Execution Results Matrix

| Test Suite | Test Case | Target Checked | Status |
|:---|:---|:---|:---:|
| `test_auth.py` | `test_user_registration` | Password hashing & model creation | ✅ PASS |
| `test_auth.py` | `test_duplicate_user_rejection` | Unique constraint protection | ✅ PASS |
| `test_auth.py` | `test_user_authentication` | Valid & invalid credential checks | ✅ PASS |
| `test_data.py` | `test_add_business_record` | Direct record insertion & profit formula | ✅ PASS |
| `test_data.py` | `test_csv_import_business_records` | Multi-row CSV parsing & error safety | ✅ PASS |
| `test_data.py` | `test_seed_demo_dataset` | Benchmark dataset population | ✅ PASS |
| `test_bi.py` | `test_summary_kpis_calculation` | ₹5,00,000 rev, ₹3,20,000 exp, ₹1,80,000 profit | ✅ PASS |
| `test_bi.py` | `test_monthly_trends_data` | Multi-period historical array ordering | ✅ PASS |
| `test_bi.py` | `test_expense_breakdown` | Category aggregation & percentages | ✅ PASS |
| `test_bi.py` | `test_best_selling_products` | Top revenue ranking (AI Analytics Pro) | ✅ PASS |
| `test_ml.py` | `test_ols_linear_regression` | Mathematical slope & intercept verification | ✅ PASS |
| `test_ml.py` | `test_predict_next_sales_target` | **Increasing trend & ₹5,40,000 forecast** | ✅ PASS |
| `test_ml.py` | `test_decision_engine_evaluation` | Health score, dynamic alerts & recommendations | ✅ PASS |
| `test_ml.py` | `test_what_if_simulator` | Interactive sensitivity delta computation | ✅ PASS |

**Total Suite Result**: `14 Passed, 0 Failed, 0 Skipped` (100% Success).

---

## Phase 5: Deployment

### 5.1 Local Launch Instructions
1. Navigate to the project directory:
   ```powershell
   cd C:\Users\Asus\.gemini\antigravity\scratch\ai-decision-intelligence
   ```
2. Initialize database and benchmark data (pre-executed):
   ```powershell
   python init_db.py
   ```
3. Run the application:
   ```powershell
   python app.py
   # Or double click: run.bat
   ```
4. Access the application in any web browser at:
   ```
   http://127.0.0.1:5000
   ```
5. Log in using default credentials:
   - **Username**: `admin`
   - **Password**: `admin123`

---

## Phase 6: Maintenance & Operations

### 6.1 Routine Data Ingestion
- Upload monthly CSV files through the web portal at `/data` using standard column headers (`period_date,revenue,expenses,customers_count,products_sold`).
- To reset or verify the standard benchmark figures at any time, click **Seed Demo Data** in the top navigation bar.

### 6.2 ML Model Monitoring & Calibration
- The OLS linear regression model recalibrates dynamically as new periodic records are added.
- Residual standard error ($s_e$) and $R^2$ coefficient of determination are evaluated on each forecast pass.
- If $R^2 < 0.70$ (indicating higher non-linear volatility), consider activating the Exponential Smoothing algorithm (`MLEngine.exponential_smoothing`).
