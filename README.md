# 🔮 Project FORESIGHT

### Retail Demand Forecasting & Inventory Intelligence Platform

Project FORESIGHT is an end-to-end retail analytics platform designed to help businesses understand sales performance, forecast future product demand, identify inventory risks, and generate actionable business recommendations.

The platform combines **data analytics, machine learning, FastAPI, and Streamlit** into a unified decision-support application.

---

## 🚀 Project Overview

Retail businesses often face two major inventory challenges:

- **Excess inventory** → increased holding costs and markdown requirements.
- **Insufficient inventory** → stockouts, lost sales, and reduced customer satisfaction.

Project FORESIGHT addresses these challenges through:

- 📊 Executive KPI analytics
- 📈 Historical demand analysis
- 🔮 Six-week ML demand forecasting
- ⚠️ Inventory risk classification
- 💰 Revenue-at-risk analysis
- 💡 Automated business recommendations

The system processes retail transaction, product, customer, store, promotion, and inventory data and exposes the analytical results through a FastAPI backend and Streamlit dashboard.

---

# 🎯 Key Features

## 📊 1. KPI Dashboard

Provides an executive-level overview of the retail business.

### Metrics

- Total Revenue
- Total Profit
- Customers
- Products
- Stores

### Visualizations

- Monthly Revenue Trend
- Inventory Risk Distribution
- Inventory Action Distribution
- Top Revenue Categories
- Top Revenue-at-Risk Products

---

## 🔮 2. Demand Forecasting

The forecasting module uses a trained machine learning model through the FastAPI backend.

Users can:

- Select an individual SKU
- View historical weekly demand
- Generate a six-week demand forecast
- Compare historical demand with predicted demand
- View average forecast demand
- Identify inventory risk associated with the SKU

### Forecast Features

The forecasting model uses engineered time-series and promotional features including:

- `promo_count`
- `has_promo`
- `year`
- `month`
- `quarter`
- `weekofyear`
- `lag_1`
- `lag_2`
- `lag_4`
- `lag_8`
- `rolling_mean_4`
- `rolling_mean_8`
- `rolling_std_4`
- `expanding_mean`

---

## ⚠️ 3. Inventory Risk Analysis

The risk analysis module classifies inventory into four operational categories:

| Risk Category | Meaning |
|---|---|
| 🔵 MARKDOWN | Excess inventory requiring reduction strategies |
| 🔴 REORDER NOW | Products requiring immediate replenishment |
| 🟢 HEALTHY | Inventory currently in a healthy position |
| 🟡 WATCH | Products requiring closer monitoring |

Current risk dataset:

| Metric | Records |
|---|---:|
| Total Risk Records | 21,228 |
| Markdown | 12,431 |
| Reorder Now | 3,746 |
| Healthy | 2,897 |
| Watch | 2,154 |

### Current Risk Distribution

- **MARKDOWN:** 58.56%
- **REORDER NOW:** 17.65%
- **HEALTHY:** 13.65%
- **WATCH:** 10.15%

The results indicate that excess inventory reduction and replenishment management are both important operational priorities.

---

## 💡 4. Business Recommendations

The recommendation module converts analytical results into business actions.

### Example recommendations

**REORDER NOW**

Prioritize immediate replenishment to reduce potential stockout risk.

**WATCH**

Closely monitor inventory before taking further action.

**MARKDOWN**

Use promotional campaigns, discounts, or optimized pricing to reduce excess inventory.

**HEALTHY**

Maintain the current inventory strategy while continuing regular monitoring.

---

# 🏗️ System Architecture

```text
                    ┌─────────────────────┐
                    │     Raw Retail      │
                    │        Data         │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │   Data Cleaning &   │
                    │ Feature Engineering │
                    │     Notebooks       │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │ Processed Datasets  │
                    │   Parquet / CSV     │
                    └──────────┬──────────┘
                               │
                 ┌─────────────┴─────────────┐
                 │                           │
                 ▼                           ▼
       ┌──────────────────┐       ┌──────────────────┐
       │ ML Forecasting   │       │ Inventory Risk   │
       │      Model       │       │     Scoring      │
       └────────┬─────────┘       └────────┬─────────┘
                │                          │
                └────────────┬─────────────┘
                             ▼
                   ┌────────────────────┐
                   │     FastAPI        │
                   │      Backend       │
                   └─────────┬──────────┘
                             │
                             ▼
                   ┌────────────────────┐
                   │     Streamlit      │
                   │     Dashboard      │
                   └────────────────────┘
```

---

# 🧰 Technology Stack

## Programming

- Python

## Data Analysis

- Pandas
- NumPy
- Matplotlib

## Machine Learning

- Scikit-learn
- Feature Engineering
- Time-Series Forecasting
- Lag Features
- Rolling Statistics

## Backend

- FastAPI
- Uvicorn
- Pydantic
- REST API

## Frontend / Dashboard

- Streamlit

## Data Storage

- CSV
- Parquet

## Development

- Jupyter Notebook
- VS Code
- Git
- GitHub

---

# 📁 Project Structure

```text
Project-FORESIGHT/
│
├── api/
│   └── main.py
│
├── app/
│   ├── app.py
│   │
│   ├── pages/
│   │   ├── 1_KPI_Dashboard.py
│   │   ├── 2_Forecasting.py
│   │   ├── 3_Risk_Analysis.py
│   │   └── 4_Recommendations.py
│   │
│   └── utils/
│       ├── config.py
│       └── loader.py
│
├── notebooks/
│   ├── 01_data_understanding.ipynb
│   ├── 02_data_cleaning.ipynb
│   ├── 03_master_table_creation.ipynb
│   ├── 04_eda.ipynb
│   ├── 05_inventory_analysis.ipynb
│   ├── 06_forecast_preprocessing.ipynb
│   ├── 07_forecasting.ipynb
│   ├── 08_risk_scoring.ipynb
│   └── 09_dashboard.ipynb
│
├── reports/
│   └── images/
│
├── data/
│   ├── raw/
│   └── processed/
│
├── models/
│   └── forecast_model.pkl
│
├── .env
├── .gitignore
├── README.md
└── requirements.txt
```

> **Note:** `data/`, trained model files, and `.env` are excluded from the public GitHub repository because of their size and/or sensitive configuration. They are required for the complete local application environment.

---

# 🔌 FastAPI Backend

The FastAPI backend provides REST endpoints for the dashboard and machine learning services.

### Core API Areas

```text
/kpi
/forecast
/risk
```

### Example endpoints

```text
GET  /kpi/summary
GET  /kpi/categories
GET  /kpi/monthly-revenue
GET  /kpi/top-categories
GET  /kpi/revenue-risk

GET  /forecast/history/{sku_id}

POST /predict

GET  /risk/summary
GET  /risk/distribution
GET  /risk/products/{action}
```

The API also provides a health/status endpoint for verifying that the backend and forecasting model are available.

---

# 📈 Current Data Scale

The project currently processes a large retail dataset.

| Dataset | Approximate Records |
|---|---:|
| Master Dataset | 9,959,019 |
| Weekly Sales | 738,143 |
| Inventory Risk | 21,228 |

The raw and processed datasets are intentionally excluded from GitHub because of their large file sizes.

---

# 🔮 Forecasting Workflow

The forecasting pipeline follows these major steps:

```text
Raw Sales Data
      ↓
Data Cleaning
      ↓
Weekly Aggregation
      ↓
Feature Engineering
      ↓
Lag Features
      ↓
Rolling Statistics
      ↓
Time-Based Features
      ↓
Promotion Features
      ↓
Model Training
      ↓
Six-Week Forecast
      ↓
FastAPI Prediction Endpoint
      ↓
Streamlit Visualization
```

---

# ⚠️ Inventory Risk Workflow

```text
Inventory Data
      +
Forecast Demand
      +
Inventory Metrics
      ↓
Risk Scoring
      ↓
Recommended Action
      │
      ├── MARKDOWN
      ├── REORDER NOW
      ├── WATCH
      └── HEALTHY
      ↓
Business Recommendations
```

---

# 🖥️ Dashboard Modules

## KPI Dashboard

Executive overview of:

- Revenue
- Profit
- Customers
- Products
- Stores
- Monthly revenue
- Inventory actions
- Top categories
- Revenue-at-risk products

## Forecasting

SKU-level:

- Historical demand
- Forecast dataset
- Six-week ML forecast
- Forecast summary
- Forecast trend
- Inventory recommendation

## Risk Analysis

Provides:

- Risk distribution
- Risk percentages
- Product-level risk filtering
- Executive summary
- Key business insights
- Recommended actions

## Business Recommendations

Provides:

- Recommendation summary
- Priority actions
- Risk distribution
- Executive summary
- Key business insights
- Overall business priority

---

# ⚙️ Local Setup

## 1. Clone the repository

```bash
git clone https://github.com/sibamsen/Project-FORESIGHT.git

cd Project-FORESIGHT
```

## 2. Create a virtual environment

```bash
python -m venv .venv
```

### Windows

```bash
.venv\Scripts\activate
```

## 3. Install dependencies

```bash
pip install -r requirements.txt
```

## 4. Create the environment file

Create:

```text
Project-FORESIGHT/.env
```

Example:

```env
API_URL=http://127.0.0.1:8000
```

> Never commit `.env` to GitHub.

---

# ▶️ Run the Application

## Start FastAPI

From the project root:

```bash
uvicorn api.main:app --reload
```

FastAPI will be available at:

```text
http://127.0.0.1:8000
```

Interactive API documentation:

```text
http://127.0.0.1:8000/docs
```

## Start Streamlit

Open another terminal:

```bash
streamlit run app/app.py
```

The Streamlit dashboard will then open in your browser.

---

# 🔐 Environment Variables

The application uses environment variables for configuration.

The `.env` file should remain local:

```text
Project-FORESIGHT/
└── .env
```

The `.gitignore` file prevents the environment file from being uploaded to GitHub.

---

# 📊 Business Value

Project FORESIGHT is designed to support retail decision-making by connecting:

**Historical Analytics → Forecasting → Risk Detection → Business Action**

The platform can help businesses:

- Reduce excess inventory
- Reduce potential stockouts
- Improve inventory turnover
- Prioritize replenishment
- Identify high-risk products
- Support pricing and markdown decisions
- Improve visibility into revenue risk

---

# 🚧 Future Improvements

Planned improvements include:

- [ ] Cloud deployment
- [ ] Production database integration
- [ ] Authentication and role-based access
- [ ] Automated model retraining
- [ ] Forecast accuracy monitoring
- [ ] Model performance dashboard
- [ ] Automated inventory alerts
- [ ] Advanced pricing optimization
- [ ] CI/CD pipeline
- [ ] Automated API testing
- [ ] Docker containerization
- [ ] Production monitoring

---

# 👨‍💻 Author

**Sibam Sen**

B.Tech — Electronics & Communication Engineering

Interested in:

- Data Analytics
- Data Science
- Machine Learning
- Backend Development
- AI/ML Applications

---

# 📜 License

This project is currently available for educational and portfolio purposes.
