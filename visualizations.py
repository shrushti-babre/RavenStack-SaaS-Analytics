
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

# ==========================================
# 1. PROJECT SETUP
# ==========================================

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data" / "raw"
OUTPUT_DIR = BASE_DIR / "outputs" / "charts"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

sns.set_theme(style="whitegrid", palette="deep")

# ==========================================
# 2. LOAD DATASETS
# ==========================================

accounts = pd.read_csv(DATA_DIR / "ravenstack_accounts.csv")
subscriptions = pd.read_csv(DATA_DIR / "ravenstack_subscriptions.csv")
feature_usage = pd.read_csv(DATA_DIR / "ravenstack_feature_usage.csv")
support_tickets = pd.read_csv(DATA_DIR / "ravenstack_support_tickets.csv")
churn_events = pd.read_csv(DATA_DIR / "ravenstack_churn_events.csv")

# Convert date columns
accounts["signup_date"] = pd.to_datetime(
    accounts["signup_date"], dayfirst=True, errors="coerce"
)

subscriptions["start_date"] = pd.to_datetime(
    subscriptions["start_date"], dayfirst=True, errors="coerce"
)

subscriptions["end_date"] = pd.to_datetime(
    subscriptions["end_date"], dayfirst=True, errors="coerce"
)

support_tickets["submitted_at"] = pd.to_datetime(
    support_tickets["submitted_at"], dayfirst=True, errors="coerce"
)

# ==========================================
# 3. HELPER FUNCTION
# ==========================================

def save_chart(filename):
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / filename, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"Saved: {filename}")


def make_barplot(data, x, y, title, xlabel, ylabel,
                 filename, horizontal=False):

    plt.figure(figsize=(10, 6))

    if horizontal:
        sns.barplot(data=data, x=x, y=y)
    else:
        sns.barplot(data=data, x=x, y=y)

    plt.title(title, fontsize=16, fontweight="bold")
    plt.xlabel(xlabel)
    plt.ylabel(ylabel)
    plt.xticks(rotation=25, ha="right")

    save_chart(filename)


# ==========================================
# 4. CHART 1: CHURN BY PLAN
# ==========================================

plan_churn = subscriptions.groupby("plan_tier").agg(
    total_subscriptions=("subscription_id", "count"),
    churned=("churn_flag", "sum")
).reset_index()

plan_churn["churn_rate"] = (
    plan_churn["churned"] /
    plan_churn["total_subscriptions"] * 100
)

plt.figure(figsize=(9, 6))

sns.barplot(
    data=plan_churn,
    x="plan_tier",
    y="churn_rate"
)

plt.title("Subscription Churn Rate by Plan", fontsize=16)
plt.xlabel("Subscription Plan")
plt.ylabel("Churn Rate (%)")

save_chart("01_churn_by_plan.png")


# ==========================================
# 5. CHART 2: CHURN BY INDUSTRY
# ==========================================

industry_churn = accounts.groupby("industry").agg(
    total_accounts=("account_id", "count"),
    churned_accounts=("churn_flag", "sum")
).reset_index()

industry_churn["churn_rate"] = (
    industry_churn["churned_accounts"] /
    industry_churn["total_accounts"] * 100
)

plt.figure(figsize=(10, 6))

sns.barplot(
    data=industry_churn,
    x="industry",
    y="churn_rate"
)

plt.title("Customer Churn Rate by Industry", fontsize=16)
plt.xlabel("Industry")
plt.ylabel("Churn Rate (%)")
plt.xticks(rotation=25)

save_chart("02_churn_by_industry.png")


# ==========================================
# 6. CHART 3: CHURN REASONS
# ==========================================

reason_counts = (
    churn_events["reason_code"]
    .value_counts()
    .reset_index()
)

reason_counts.columns = ["reason", "count"]

plt.figure(figsize=(10, 6))

sns.barplot(
    data=reason_counts,
    x="count",
    y="reason"
)

plt.title("Reasons for Customer Churn", fontsize=16)
plt.xlabel("Number of Churn Events")
plt.ylabel("Churn Reason")

save_chart("03_churn_reasons.png")


# ==========================================
# 7. CHART 4: ACTIVE REVENUE BY PLAN
# ==========================================

active_paid = subscriptions[
    (subscriptions["is_trial"] == False) &
    (subscriptions["churn_flag"] == False) &
    (subscriptions["end_date"].isna())
].copy()

revenue_by_plan = active_paid.groupby("plan_tier").agg(
    active_subscriptions=("subscription_id", "count"),
    active_mrr=("mrr_amount", "sum")
).reset_index()

plt.figure(figsize=(9, 6))

sns.barplot(
    data=revenue_by_plan,
    x="plan_tier",
    y="active_mrr"
)

plt.title("Active Monthly Recurring Revenue by Plan", fontsize=16)
plt.xlabel("Plan Tier")
plt.ylabel("Active MRR (USD)")

save_chart("04_revenue_by_plan.png")


# ==========================================
# 8. CHART 5: MONTHLY NEW MRR TREND
# ==========================================

paid_subscriptions = subscriptions[
    subscriptions["is_trial"] == False
].copy()

paid_subscriptions["month"] = (
    paid_subscriptions["start_date"].dt.to_period("M")
)

monthly_mrr = paid_subscriptions.groupby("month")[
    "mrr_amount"
].sum().reset_index()

monthly_mrr["month"] = monthly_mrr["month"].astype(str)

plt.figure(figsize=(13, 6))

sns.lineplot(
    data=monthly_mrr,
    x="month",
    y="mrr_amount",
    marker="o"
)

plt.title("Monthly New Subscription MRR", fontsize=16)
plt.xlabel("Subscription Start Month")
plt.ylabel("New MRR (USD)")
plt.xticks(rotation=45)

save_chart("05_monthly_new_mrr.png")


# ==========================================
# 9. CHART 6: TOP 10 FEATURES BY ERRORS
# ==========================================

feature_errors = (
    feature_usage.groupby("feature_name")["error_count"]
    .sum()
    .sort_values(ascending=False)
    .head(10)
    .reset_index()
)

plt.figure(figsize=(11, 7))

sns.barplot(
    data=feature_errors,
    x="error_count",
    y="feature_name"
)

plt.title("Top 10 Features by Error Count", fontsize=16)
plt.xlabel("Total Errors")
plt.ylabel("Feature")

save_chart("06_top_features_by_errors.png")


# ==========================================
# 10. CHART 7: CUSTOMER SATISFACTION
# ==========================================

satisfaction = support_tickets.groupby("priority")[
    "satisfaction_score"
].mean().reset_index()

plt.figure(figsize=(9, 6))

sns.barplot(
    data=satisfaction,
    x="priority",
    y="satisfaction_score"
)

plt.title("Average Customer Satisfaction by Priority", fontsize=16)
plt.xlabel("Ticket Priority")
plt.ylabel("Average Satisfaction Score")

save_chart("07_customer_satisfaction.png")


# ==========================================
# 11. CHART 8: CUSTOMER ACQUISITION
# ==========================================

referral_counts = (
    accounts["referral_source"]
    .value_counts()
    .reset_index()
)

referral_counts.columns = ["referral_source", "customers"]

plt.figure(figsize=(10, 6))

sns.barplot(
    data=referral_counts,
    x="referral_source",
    y="customers"
)

plt.title("Customer Acquisition by Referral Source", fontsize=16)
plt.xlabel("Referral Source")
plt.ylabel("Number of Customers")
plt.xticks(rotation=25)

save_chart("08_customer_acquisition.png")


# ==========================================
# 12. EXPORT SUMMARY TABLES
# ==========================================

industry_churn.to_csv(
    OUTPUT_DIR / "industry_churn_summary.csv", index=False
)

plan_churn.to_csv(
    OUTPUT_DIR / "plan_churn_summary.csv", index=False
)

revenue_by_plan.to_csv(
    OUTPUT_DIR / "revenue_by_plan_summary.csv", index=False
)

monthly_mrr.to_csv(
    OUTPUT_DIR / "monthly_new_mrr_summary.csv", index=False
)

print("\n===================================")
print("ALL VISUALIZATIONS GENERATED!")
print("===================================")
print(f"Charts saved in: {OUTPUT_DIR}")
