# Zippto Night Owl – Business Analytics Project

## About the Project

Zippto Night Owl is a business analytics project that studies late-night food delivery operations between **12:00 AM and 4:00 AM**.

The project analyses 16 weeks of order data across four cities to understand customer behaviour, delivery performance, business profitability and the impact of a free night-delivery experiment.

The goal is to help the business decide whether its night-delivery service should continue, improve or stop.

## What This Project Includes

- **Data Cleaning:** Prepared and validated the original order data.
- **Business Analysis:** Answered 12 important business questions using SQL and Python.
- **Unit Economics:** Analysed revenue, delivery costs and contribution margins.
- **Experiment Analysis:** Evaluated the impact of free night delivery.
- **Demand Forecasting:** Built a four-week night-order forecast.
- **Interactive Dashboard:** Created a Streamlit dashboard to explore business performance.
- **Ask the Data:** Built an AI-powered chatbot that allows users to ask questions about the data using natural language.
- **Business Report:** Prepared findings and recommendations for business decision-making.

## Project Folder Guide

| File / Folder | What it contains |
|---|---|
| `app.py` | Main Streamlit dashboard application |
| `pages/` | Additional dashboard pages, including Ask the Data |
| `data/clean_orders.parquet` | Cleaned dataset used for analysis |
| `analysis.py` | Main data analysis |
| `audit.py` | Data quality checks |
| `verify.py` | Verification of analysis results |
| `sql/` | SQL queries used to answer business questions |
| `REPORT.md` | Detailed project report |
| `AUDIT.md` | Data quality audit findings |
| `answers.md` | Answers to the 12 business questions |
| `forecast.csv` | Four-week demand forecast |
| `requirements.txt` | Python packages required to run the project |

## Technologies Used

- Python
- SQL
- Pandas
- DuckDB
- Streamlit
- Google Gemini API
- Data Visualization
- Statistical Analysis

## How to Run the Project

### 1. Clone the repository

```bash
git clone https://github.com/hansika01-hub/zipto-night-owl.git
cd zipto-night-owl
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure the Gemini API key

Create `.streamlit/secrets.toml` and add your API key:

```toml
GEMINI_API_KEY = "your_api_key_here"
```

Keep this file private. Never upload your API key to GitHub.

### 4. Run the dashboard

```bash
streamlit run app.py
```

## Project Deliverables

- GitHub Repository: https://github.com/hansika01-hub/zipto-night-owl
- Live Dashboard: [Add your Streamlit deployment URL]
- Project Report: [Add your report link]

## Final Objective

This project combines data analytics, experimentation, forecasting and AI to turn raw delivery data into meaningful business insights and actionable recommendations.