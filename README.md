# RavenStack SaaS Analytics

## Project Overview

RavenStack SaaS Analytics is an end-to-end data analysis project focused on understanding customer behaviour, subscription performance, revenue trends, product usage, and customer churn for a fictional SaaS company.

The project uses Python for data cleaning and exploratory analysis, along with Power BI for interactive dashboard development.

## Project Objectives

- Analyse customer and subscription data.
- Understand Monthly Recurring Revenue (MRR) and Annual Recurring Revenue (ARR).
- Identify customer churn patterns and reasons.
- Analyse product feature usage and support ticket trends.
- Explore customer acquisition across different channels.
- Present key business insights through interactive dashboards.

## Tools & Technologies

- **Python** – Data analysis and data processing
- **Pandas** – Data manipulation and analysis
- **Matplotlib** – Data visualisation
- **Seaborn** – Statistical visualisation
- **Power BI** – Interactive dashboards and reporting
- **DAX** – Power BI calculations
- **VS Code** – Development environment

## Dataset Description

The project uses five datasets:

| Dataset | Description |
|---|---|
| ravenstack_accounts.csv | Customer account information |
| ravenstack_subscriptions.csv | Subscription and revenue details |
| ravenstack_feature_usage.csv | Product feature usage data |
| ravenstack_support_tickets.csv | Customer support information |
| ravenstack_churn_events.csv | Customer churn events |

## Analysis Performed

### 1. Data Quality Analysis
- Missing value identification
- Duplicate record checks
- Data type inspection
- Data quality reporting

### 2. Customer Analysis
- Customer distribution by industry and country
- Customer acquisition source analysis
- Customer segmentation

### 3. Subscription & Revenue Analysis
- Active subscriptions
- MRR and ARR analysis
- Revenue by subscription plan
- Billing frequency analysis

### 4. Churn Analysis
- Overall churn analysis
- Churn by subscription plan
- Churn reasons
- Reactivation and refund analysis

### 5. Product Usage Analysis
- Most-used product features
- Feature usage errors
- Average usage duration
- Engagement analysis

### 6. Support Ticket Analysis
- Ticket volume and priority
- Average resolution time
- Customer satisfaction
- Escalated tickets

## Power BI Dashboard

The interactive dashboard contains three pages:

1. **Executive Overview** – Key business metrics and overall SaaS performance.
2. **Revenue & Subscription Analysis** – Revenue trends, subscription performance, and plan analysis.
3. **Customer & Churn Analysis** – Customer behaviour, growth trends, and churn insights.

## Project Structure

```text
RavenStack-SaaS-Analytics/
│
├── data/
│   ├── raw/
│   └── processed/
│
├── outputs/
│   └── charts/
│
├── power_bi/
│   └── RavenStack_SaaS_Analytics.pbix
│
├── main.py
├── visualizations.py
├── requirements.txt
├── README.md
└── .gitignore
```

## How to Run the Project

1. Clone this repository.
2. Install the required Python libraries:

```bash
pip install -r requirements.txt
```

3. Run the main analysis:

```bash
python main.py
```

4. Generate visualisations:

```bash
python visualizations.py
```

5. Open the `.pbix` file in Power BI Desktop to explore the dashboard.

## Conclusion

This project demonstrates the use of Python and Power BI to analyse SaaS business data and generate insights into customer behaviour, revenue performance, subscription trends, product engagement, and churn.
## Dashboard Preview

### 1. Executive Overview
![Executive Overview](screenshots/executive_overview.png)

### 2. Revenue & Subscription Analysis
![Revenue & Subscription Analysis](screenshots/revenue_subscription_analysis.png)

### 3. Customer & Churn Analysis
![Customer & Churn Analysis](screenshots/customer_churn_analysis.png)