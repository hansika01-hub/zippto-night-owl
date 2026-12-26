# 🦉 Zippto Night Owl – Business Analytics Project

## 🚀 About the Project

Zippto Night Owl is a business analytics project that studies late-night food delivery operations between **12:00 AM and 4:00 AM**.

The project analyses 16 weeks of order data across four cities to understand customer behaviour, delivery performance, business profitability and the impact of a free night-delivery experiment.

The goal is to help the business decide whether its night-delivery service should continue, improve or stop.

## 🔗 Project Links

| Resource                       | Link                                                                                                           |
| ------------------------------ | -------------------------------------------------------------------------------------------------------------- |
| 💻 GitHub Repository           | [View Source Code](https://github.com/hansika01-hub/zippto-night-owl)                                          |
| 🌐 Live Streamlit Dashboard    | [Open Dashboard](https://zippto-night-owl-msfaaex3zctxigae5njnih.streamlit.app)                                |
| 📄 Project Report              | [View Report on Canva](https://canva.link/d7a217734shaws9)                                                     |
| 📦 Project ZIP / Dataset Files | [Download Project ZIP](https://d2ufls9ug2ki79.cloudfront.net/uploaded/1797833337810-zippto_night_owl_v1.1.zip) |

## 📸 Dashboard Screenshots

Explore the dashboard and its interactive visualizations.

![Main Dashboard](screenshots/Screenshot%202026-12-26%20225635.png)


![City and Store Drill-down](screenshots/Screenshot%202026-12-26%20225921.png)


![Weekly Performance Trend](screenshots/Screenshot%202026-12-26%20225819.png)



## 📌 What This Project Includes

- **Data Cleaning:** Prepared and validated the original order data.
- **Business Analysis:** Answered 12 important business questions using SQL and Python.
- **Unit Economics:** Analysed revenue, delivery costs and contribution margins.
- **Experiment Analysis:** Evaluated the impact of free night delivery.
- **Demand Forecasting:** Built a four-week night-order forecast.
- **Interactive Dashboard:** Created a Streamlit dashboard to explore business performance.
- **Ask the Data:** Built an AI-powered chatbot that allows users to ask questions about the data using natural language.
- **Business Report:** Prepared findings and recommendations for business decision-making.

## 📂 Project Folder Guide

| File / Folder               | What it contains                                   |
| --------------------------- | -------------------------------------------------- |
| `app.py`                    | Main Streamlit dashboard application               |
| `pages/`                    | Additional dashboard pages, including Ask the Data |
| `data/clean_orders.parquet` | Cleaned dataset used for analysis                  |
| `analysis.py`               | Main data analysis                                 |
| `audit.py`                  | Data quality checks                                |
| `verify.py`                 | Verification of analysis results                   |
| `sql/`                      | SQL queries used to answer business questions      |
| `REPORT.md`                 | Detailed project report                            |
| `AUDIT.md`                  | Data quality audit findings                        |
| `answers.md`                | Answers to the 12 business questions               |
| `forecast.csv`              | Four-week demand forecast                          |
| `screenshots/`              | Dashboard and chatbot screenshots                  |
| `requirements.txt`          | Python packages required to run the project        |

## 🔬 My Approach

| Task                                            | Key Files                               | Short Summary                                                                                                                                                                                                                                                                                                |
| ----------------------------------------------- | --------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| **🧹 M1: Data Quality Audit**                   | `audit.py`, `analysis.py`, `AUDIT.md`   | Audited 340,249 raw rows; removed 3,702 duplicate excess rows and 900 test orders, retaining 335,647 clean orders. Standardized cities, corrected UTC timestamps to IST and validated refund relationships.                                                                                                  |
| **💰 M2: Unit Economics**                       | `analysis.py`, `REPORT.md`              | Analysed 896 night-enabled store-nights and 29,343 night orders. Night contribution margin was −₹21.52/order, compared with day +₹97.17/order. Variable margin was +₹48.71/order; break-even required approximately 47 orders per store-night versus an actual average of 32.75.                             |
| **❓ M3: 12 Business Questions**                 | `verify.py`, SQL scripts, `answers.md`  | Answered 12 business questions using DuckDB and pandas. Analysed city performance, night-order share, AOV, on-time delivery, contribution margin, repeat rate, refunds and experiment-group performance.                                                                                                     |
| **🧪 M4: A/B Experiment & Statistical Testing** | `analysis.py`, `REPORT.md`              | Evaluated free night delivery against the control group using hypothesis tests, p-values and confidence intervals. Analysed experiment balance (SRM), weekly treatment effects and the decline in night-order lift. Bootstrap confidence intervals were used to assess uncertainty in weekly lift estimates. |
| **📊 M5: Interactive Dashboard**                | `app.py`, `pages/1_Ask_the_data.py`     | Developed a Streamlit dashboard with KPI cards, interactive filters, city and time-band analysis, weekly trends, contribution-margin comparisons and an AI-powered Ask the Data chatbot.                                                                                                                     |
| **📝 M6: CFO Memo & Report**                    | `REPORT.md`, `docs/`                    | Prepared business recommendations using unit economics and experiment results. Recommended against expanding the current free night-delivery model because of negative contribution margin and insufficient order volume.                                                                                    |
| **🤖 M7: AI Judgment**                          | `REPORT.md`, `pages/1_Ask_the_data.py`  | Documented AI-assisted analysis, SQL generation, data verification and limitations. Used read-only DuckDB queries and conversation history for natural-language data exploration.                                                                                                                            |
| **⭐ Bonus: Additional Analysis**                | `forecast.csv`, `analysis.py`, `app.py` | Analysed daytime-order halo effects, created a four-week night-order forecast of approximately 3,633 orders/week, and added natural-language data exploration.                                                                                                                                               |

## 📈 Key Findings (Since the 28 September Night Launch)

| Measure                       |       Night |         Day |
| ----------------------------- | ----------: | ----------: |
| Contribution margin per order | **−₹21.52** | **+₹97.17** |
| Average order value           |        ₹475 |        ₹575 |
| On-time delivery              |       80.3% |       66.6% |
| Refund rate                   |       2.72% |       1.81% |

- Night represents **16.9% of orders** and has negative contribution margin across all four cities.
- The largest losses per order are in **Hyderabad (−₹52.14)** and **Gurugram (−₹50.65)**.
- **85.7%** of night customers placed at least two night orders.
- Free night delivery increased night-order activity, but the lift faded over time.
- Increased order activity did not translate into improved overall contribution margin.

## 🛠️ Technologies Used

- Python
- SQL
- Pandas
- DuckDB
- Streamlit
- Google Gemini API
- Plotly
- Statistical Analysis
- Data Visualization

## ⚙️ How to Run the Project

### 1. Clone the repository

```bash
git clone https://github.com/hansika01-hub/zippto-night-owl.git
cd zippto-night-owl
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure the Gemini API key

Create `.streamlit/secrets.toml` and add:

```toml
GEMINI_API_KEY = "your_api_key_here"
```

Keep this file private. Never upload your API key to GitHub.

### 4. Run the dashboard

```bash
streamlit run app.py
```

## 🎯 Final Objective

This project combines data analytics, business intelligence, experimentation, statistical testing, forecasting and AI to transform raw delivery data into meaningful business insights and actionable recommendations.
