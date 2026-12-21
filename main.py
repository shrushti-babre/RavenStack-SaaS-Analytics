
import pandas as pd
from pathlib import Path

# Define the folder containing our CSV files
data_path = Path("data/raw")

# Find all CSV files
csv_files = list(data_path.glob("*.csv"))

# Create a dictionary to store datasets
datasets = {}

# Load each CSV file
for file in csv_files:
    dataset_name = file.stem
    datasets[dataset_name] = pd.read_csv(file)

    print(f"\nDataset: {dataset_name}")
    print("Shape:", datasets[dataset_name].shape)
    print("Columns:", list(datasets[dataset_name].columns))

print("\nAll datasets loaded successfully!")

# STEP 2: Initial Data Quality Check

for name, df in datasets.items():

    print("\n" + "=" * 50)
    print("DATASET:", name)
    print("=" * 50)

    # 1. Check data types
    print("\nData Types:")
    print(df.dtypes)

    # 2. Check missing values
    print("\nMissing Values:")
    print(df.isnull().sum())

    # 3. Check duplicate rows
    print("\nDuplicate Rows:")
    print(df.duplicated().sum())

    # 4. Check dataset dimensions
    print("\nShape:")
    print(df.shape)

# Investigating missing values

subs = datasets["ravenstack_subscriptions"]

print("\n--- SUBSCRIPTION INVESTIGATION ---")

# Check whether missing end dates are related to churn
print("\nMissing end dates by churn status:")

print(
    subs.groupby("churn_flag")["end_date"]
    .apply(lambda x: x.isnull().sum())
)

# Check sample records with missing end dates
print("\nSample records with missing end dates:")

print(
    subs[subs["end_date"].isnull()][
        ["subscription_id", "account_id", "is_trial",
         "churn_flag", "mrr_amount"]
    ].head(10)
)


# Investigate missing satisfaction scores
tickets = datasets["ravenstack_support_tickets"]

print("\n--- SUPPORT TICKET INVESTIGATION ---")

print(
    tickets[tickets["satisfaction_score"].isnull()]
    [["ticket_id", "priority", "resolution_time_hours"]]
    .head(10)
)


# Investigate missing feedback
churn = datasets["ravenstack_churn_events"]

print("\n--- CHURN FEEDBACK INVESTIGATION ---")

print(
    churn[churn["feedback_text"].isnull()]
    [["account_id", "reason_code", "refund_amount_usd"]]
    .head(10)
)

# STEP 3: Data Quality Summary Report

quality_report = []

for name, df in datasets.items():

    for column in df.columns:

        missing_count = df[column].isnull().sum()

        missing_percentage = (
            missing_count / len(df)
        ) * 100

        quality_report.append({
            "Dataset": name,
            "Column": column,
            "Missing Values": missing_count,
            "Missing Percentage": round(missing_percentage, 2)
        })

# Convert list into DataFrame
quality_df = pd.DataFrame(quality_report)

# Display columns with missing values
print("\nDATA QUALITY REPORT")

print(
    quality_df[quality_df["Missing Values"] > 0]
    .to_string(index=False)
)

# Save report as CSV
quality_df.to_csv(
    "outputs/data_quality_report.csv",
    index=False
)

print("\nData quality report saved successfully!")

# STEP 4: DateTime Conversion

date_columns = {
    "ravenstack_accounts": ["signup_date"],
    "ravenstack_subscriptions": ["start_date", "end_date"],
    "ravenstack_feature_usage": ["usage_date"],
    "ravenstack_support_tickets": ["submitted_at", "closed_at"],
    "ravenstack_churn_events": ["churn_date"]
}

for dataset_name, columns in date_columns.items():

    df = datasets[dataset_name]

    for column in columns:

        df[column] = pd.to_datetime(
    df[column],
    format="mixed",
    dayfirst=True,
    errors="coerce"
)

    print(f"\n{dataset_name}")

    for column in columns:
        print(column, ":", df[column].dtype)

print("\nDate conversion completed!")
# Verify date conversion

for name, columns in date_columns.items():

    df = datasets[name]

    print(f"\n{name}")

    for column in columns:
        print(
            column,
            " | Data type:", df[column].dtype,
            " | Missing:", df[column].isnull().sum()
        )

# STEP 5: Check Duplicate IDs

id_columns = {
    "ravenstack_accounts": "account_id",
    "ravenstack_subscriptions": "subscription_id",
    "ravenstack_feature_usage": "usage_id",
    "ravenstack_support_tickets": "ticket_id",
    "ravenstack_churn_events": "churn_event_id"
}

for dataset_name, id_column in id_columns.items():

    df = datasets[dataset_name]

    duplicate_count = df[id_column].duplicated().sum()

    print("\nDataset:", dataset_name)
    print("ID Column:", id_column)
    print("Duplicate IDs:", duplicate_count)

    if duplicate_count > 0:
        print("Duplicate records:")
        print(
            df[df[id_column].duplicated(keep=False)]
        )

# STEP 6: Investigate Duplicate Usage IDs

usage = datasets["ravenstack_feature_usage"]

# Find duplicate IDs
duplicate_usage = usage[
    usage["usage_id"].duplicated(keep=False)
]

# Count occurrences of each duplicate ID
print("\nDuplicate ID Frequency:")

print(
    duplicate_usage["usage_id"]
    .value_counts()
)

# Display complete duplicate records
print("\nComplete Duplicate Records:")

print(
    duplicate_usage.sort_values("usage_id")
    .to_string(index=False)
)

# Check whether duplicate IDs have identical records
print("\nExact Duplicate Rows Among These Records:")

print(duplicate_usage.duplicated().sum())

# STEP 7: Save Duplicate ID Investigation Report

usage = datasets["ravenstack_feature_usage"]

# Identify all records with repeated usage IDs
duplicate_report = usage[
    usage["usage_id"].duplicated(keep=False)
].copy()

# Sort records by usage ID
duplicate_report = duplicate_report.sort_values("usage_id")

# Save the report
duplicate_report.to_csv(
    "outputs/duplicate_usage_ids.csv",
    index=False
)

print("\nDuplicate ID Investigation Report")
print("Total affected records:", len(duplicate_report))
print(
    "Number of repeated IDs:",
    duplicate_report["usage_id"].nunique()
)

print("\nReport saved successfully!")

# STEP 8: CUSTOMER ACQUISITION ANALYSIS

accounts = datasets["ravenstack_accounts"]

# 1. Total number of customers
print("\n--- TOTAL CUSTOMERS ---")

print("Total Customers:", accounts["account_id"].nunique())


# 2. Customers by industry
print("\n--- CUSTOMERS BY INDUSTRY ---")

industry_analysis = (
    accounts["industry"]
    .value_counts()
)

print(industry_analysis)


# 3. Customers by country
print("\n--- CUSTOMERS BY COUNTRY ---")

country_analysis = (
    accounts["country"]
    .value_counts()
)

print(country_analysis)


# 4. Customers by referral source
print("\n--- CUSTOMERS BY REFERRAL SOURCE ---")

referral_analysis = (
    accounts["referral_source"]
    .value_counts()
)

print(referral_analysis)


# 5. Customers by subscription plan
print("\n--- CUSTOMERS BY PLAN TIER ---")

plan_analysis = (
    accounts["plan_tier"]
    .value_counts()
)

print(plan_analysis)


print("\nCustomer acquisition analysis completed!")

# STEP 9: CUSTOMER DISTRIBUTION PERCENTAGES

# Industry percentage
industry_percentage = (
    accounts["industry"]
    .value_counts(normalize=True) * 100
)

print("\n--- INDUSTRY PERCENTAGE ---")
print(industry_percentage.round(2))


# Country percentage
country_percentage = (
    accounts["country"]
    .value_counts(normalize=True) * 100
)

print("\n--- COUNTRY PERCENTAGE ---")
print(country_percentage.round(2))


# Referral source percentage
referral_percentage = (
    accounts["referral_source"]
    .value_counts(normalize=True) * 100
)

print("\n--- REFERRAL SOURCE PERCENTAGE ---")
print(referral_percentage.round(2))


# Plan percentage
plan_percentage = (
    accounts["plan_tier"]
    .value_counts(normalize=True) * 100
)

print("\n--- PLAN PERCENTAGE ---")
print(plan_percentage.round(2))

# STEP 10: REVENUE AND SUBSCRIPTION ANALYSIS

subscriptions = datasets["ravenstack_subscriptions"]

# 1. Total subscription records
print("\n--- SUBSCRIPTION OVERVIEW ---")

print("Total Subscriptions:", len(subscriptions))

# 2. Churn status
print("\n--- CHURN STATUS ---")

print(subscriptions["churn_flag"].value_counts())

# 3. Missing end dates
print("\n--- SUBSCRIPTION END DATES ---")

print(subscriptions["end_date"].isnull().sum())

# 4. Check active and churned subscription records
print("\n--- END DATE VS CHURN STATUS ---")

print(
    pd.crosstab(
        subscriptions["end_date"].isnull(),
        subscriptions["churn_flag"]
    )
)

# 5. Trial subscription count
print("\n--- TRIAL SUBSCRIPTIONS ---")

print(subscriptions["is_trial"].value_counts())

# 6. Zero revenue subscriptions
print("\n--- ZERO MRR SUBSCRIPTIONS ---")

print(
    (subscriptions["mrr_amount"] == 0).sum()
)

print("\nSubscription investigation completed!")

# STEP 11: REVENUE INVESTIGATION

subscriptions = datasets["ravenstack_subscriptions"]

# 1. Compare trial status with zero MRR

print("\n--- TRIAL VS ZERO MRR ---")

print(
    pd.crosstab(
        subscriptions["is_trial"],
        subscriptions["mrr_amount"] == 0
    )
)

# 2. Revenue by plan tier

print("\n--- REVENUE BY PLAN ---")

revenue_by_plan = (
    subscriptions
    .groupby("plan_tier")
    .agg(
        total_subscriptions=("subscription_id", "count"),
        total_mrr=("mrr_amount", "sum"),
        average_mrr=("mrr_amount", "mean"),
        total_arr=("arr_amount", "sum")
    )
)

print(revenue_by_plan.round(2))

# 3. Revenue from non-churned, non-trial subscriptions

active_paid = subscriptions[
    (subscriptions["churn_flag"] == False) &
    (subscriptions["is_trial"] == False)
]

print("\n--- ACTIVE PAID SUBSCRIPTIONS ---")

print("Active paid subscriptions:", len(active_paid))

print("Active MRR:", active_paid["mrr_amount"].sum())

print("Active ARR:", active_paid["arr_amount"].sum())

print("\nRevenue investigation completed!")

# STEP 12: ACTIVE REVENUE BY PLAN

# Group active paid subscriptions by plan
active_revenue = (
    active_paid
    .groupby("plan_tier")
    .agg(
        active_subscriptions=("subscription_id", "count"),
        active_mrr=("mrr_amount", "sum"),
        average_mrr=("mrr_amount", "mean"),
        active_arr=("arr_amount", "sum")
    )
)

print("\n--- ACTIVE REVENUE BY PLAN ---")

print(active_revenue.round(2))


# Calculate revenue contribution percentage

active_revenue["revenue_percentage"] = (
    active_revenue["active_mrr"] /
    active_revenue["active_mrr"].sum()
) * 100

print("\n--- REVENUE CONTRIBUTION ---")

print(
    active_revenue[
        ["active_mrr", "revenue_percentage"]
    ].round(2)
)


# Compare churn and trial status

print("\n--- CHURN VS TRIAL STATUS ---")

print(
    pd.crosstab(
        subscriptions["is_trial"],
        subscriptions["churn_flag"]
    )
)

print("\nActive revenue analysis completed!")

# STEP 13: CUSTOMER CHURN ANALYSIS

subscriptions = datasets["ravenstack_subscriptions"]

# 1. Overall subscription churn rate

total_subscriptions = len(subscriptions)

churned_subscriptions = subscriptions["churn_flag"].sum()

churn_rate = (
    churned_subscriptions / total_subscriptions
) * 100

print("\n--- OVERALL CHURN RATE ---")

print("Total Subscriptions:", total_subscriptions)
print("Churned Subscriptions:", churned_subscriptions)
print("Churn Rate:", round(churn_rate, 2), "%")


# 2. Churn by subscription plan

print("\n--- CHURN BY PLAN ---")

churn_by_plan = (
    subscriptions
    .groupby("plan_tier")
    .agg(
        total_subscriptions=("subscription_id", "count"),
        churned=("churn_flag", "sum"),
        churn_rate=("churn_flag", "mean")
    )
)

churn_by_plan["churn_rate"] *= 100

print(churn_by_plan.round(2))


# 3. Churn by billing frequency

print("\n--- CHURN BY BILLING FREQUENCY ---")

churn_by_billing = (
    subscriptions
    .groupby("billing_frequency")
    .agg(
        total_subscriptions=("subscription_id", "count"),
        churned=("churn_flag", "sum"),
        churn_rate=("churn_flag", "mean")
    )
)

churn_by_billing["churn_rate"] *= 100

print(churn_by_billing.round(2))


# 4. Churn by trial status

print("\n--- CHURN BY TRIAL STATUS ---")

churn_by_trial = (
    subscriptions
    .groupby("is_trial")
    .agg(
        total_subscriptions=("subscription_id", "count"),
        churned=("churn_flag", "sum"),
        churn_rate=("churn_flag", "mean")
    )
)

churn_by_trial["churn_rate"] *= 100

print(churn_by_trial.round(2))


print("\nChurn analysis completed!")

# STEP 14: CHURN REASON ANALYSIS

churn_events = datasets["ravenstack_churn_events"]

# 1. Churn by reason

print("\n--- CHURN REASONS ---")

reason_count = churn_events["reason_code"].value_counts()

print(reason_count)


# 2. Churn reason percentage

print("\n--- CHURN REASON PERCENTAGE ---")

reason_percentage = (
    churn_events["reason_code"]
    .value_counts(normalize=True) * 100
)

print(reason_percentage.round(2))


# 3. Average refund by churn reason

print("\n--- REFUND BY CHURN REASON ---")

refund_analysis = (
    churn_events
    .groupby("reason_code")
    .agg(
        churn_events=("churn_event_id", "count"),
        total_refund=("refund_amount_usd", "sum"),
        average_refund=("refund_amount_usd", "mean")
    )
)

print(refund_analysis.round(2))


# 4. Upgrade and downgrade before churn

print("\n--- UPGRADE BEFORE CHURN ---")

print(churn_events["preceding_upgrade_flag"].value_counts())

print("\n--- DOWNGRADE BEFORE CHURN ---")

print(churn_events["preceding_downgrade_flag"].value_counts())


# 5. Reactivated customers

print("\n--- REACTIVATION STATUS ---")

print(churn_events["is_reactivation"].value_counts())


print("\nChurn reason analysis completed!")

# STEP 15: FEATURE USAGE ANALYSIS

usage = datasets["ravenstack_feature_usage"]

# 1. Most popular features

print("\n--- TOP 10 MOST USED FEATURES ---")

feature_usage = (
    usage.groupby("feature_name")
    .agg(
        total_usage=("usage_count", "sum"),
        total_duration=("usage_duration_secs", "sum"),
        total_errors=("error_count", "sum")
    )
    .sort_values("total_usage", ascending=False)
)

print(feature_usage.head(10))


# 2. Features with highest errors

print("\n--- TOP 10 FEATURES BY ERRORS ---")

feature_errors = (
    usage.groupby("feature_name")["error_count"]
    .sum()
    .sort_values(ascending=False)
)

print(feature_errors.head(10))


# 3. Average usage duration

print("\n--- AVERAGE USAGE DURATION ---")

print(
    usage.groupby("feature_name")["usage_duration_secs"]
    .mean()
    .sort_values(ascending=False)
    .head(10)
)


# 4. Beta feature adoption

print("\n--- BETA FEATURE USAGE ---")

print(usage["is_beta_feature"].value_counts())


# 5. Overall feature usage

print("\n--- OVERALL FEATURE METRICS ---")

print("Total Usage:", usage["usage_count"].sum())

print("Total Errors:", usage["error_count"].sum())

print(
    "Average Usage Duration:",
    round(usage["usage_duration_secs"].mean(), 2)
)

print("\nFeature usage analysis completed!")

# STEP 16: CUSTOMER ENGAGEMENT VS CHURN

usage = datasets["ravenstack_feature_usage"]
subscriptions = datasets["ravenstack_subscriptions"]

# 1. Calculate engagement for each subscription

engagement = (
    usage.groupby("subscription_id")
    .agg(
        total_usage=("usage_count", "sum"),
        total_duration=("usage_duration_secs", "sum"),
        total_errors=("error_count", "sum"),
        features_used=("feature_name", "nunique")
    )
    .reset_index()
)

# 2. Connect engagement with subscription data

engagement_analysis = subscriptions[
    ["subscription_id", "churn_flag", "plan_tier"]
].merge(
    engagement,
    on="subscription_id",
    how="left",
    validate="one_to_one"
)

# 3. Fill missing usage values with zero

metrics = [
    "total_usage",
    "total_duration",
    "total_errors",
    "features_used"
]

engagement_analysis[metrics] = (
    engagement_analysis[metrics].fillna(0)
)

# 4. Compare engagement by churn status

print("\n--- ENGAGEMENT VS CHURN ---")

engagement_comparison = (
    engagement_analysis
    .groupby("churn_flag")
    .agg(
        subscriptions=("subscription_id", "count"),
        average_usage=("total_usage", "mean"),
        average_duration=("total_duration", "mean"),
        average_errors=("total_errors", "mean"),
        average_features_used=("features_used", "mean")
    )
)

print(engagement_comparison.round(2))


# 5. Compare churn by plan and engagement

print("\n--- CHURN BY PLAN ---")

plan_engagement = (
    engagement_analysis
    .groupby(["plan_tier", "churn_flag"])
    ["total_usage"]
    .mean()
    .unstack()
)

print(plan_engagement.round(2))


print("\nEngagement vs churn analysis completed!")


# =====================================================
# STEP 17-20: COMPLETE SAAS BUSINESS ANALYSIS
# =====================================================

import os
import pandas as pd

# Load datasets from existing dictionary

accounts = datasets["ravenstack_accounts"]
subscriptions = datasets["ravenstack_subscriptions"]
usage = datasets["ravenstack_feature_usage"]
tickets = datasets["ravenstack_support_tickets"]
churn_events = datasets["ravenstack_churn_events"]


# =====================================================
# STEP 17: SUPPORT TICKET ANALYSIS
# =====================================================

print("\n========== STEP 17: SUPPORT ANALYSIS ==========")

# 1. Overall support metrics

print("\n--- OVERALL SUPPORT METRICS ---")

print("Total Tickets:", len(tickets))

print("Average Resolution Hours:",
      round(tickets["resolution_time_hours"].mean(), 2))

print("Average First Response Minutes:",
      round(tickets["first_response_time_minutes"].mean(), 2))

print("Average Satisfaction:",
      round(tickets["satisfaction_score"].mean(), 2))

print("Escalated Tickets:",
      tickets["escalation_flag"].sum())


# 2. Tickets by priority

print("\n--- TICKETS BY PRIORITY ---")

priority_analysis = (
    tickets.groupby("priority")
    .agg(
        total_tickets=("ticket_id", "count"),
        average_resolution=("resolution_time_hours", "mean"),
        average_response=("first_response_time_minutes", "mean"),
        average_satisfaction=("satisfaction_score", "mean"),
        escalations=("escalation_flag", "sum")
    )
)

print(priority_analysis.round(2))


# 3. Satisfaction by priority

print("\n--- CUSTOMER SATISFACTION BY PRIORITY ---")

print(
    tickets.groupby("priority")["satisfaction_score"]
    .mean()
    .round(2)
)


# 4. Account-level support metrics

account_support = (
    tickets.groupby("account_id")
    .agg(
        total_tickets=("ticket_id", "count"),
        avg_resolution=("resolution_time_hours", "mean"),
        avg_response=("first_response_time_minutes", "mean"),
        avg_satisfaction=("satisfaction_score", "mean"),
        total_escalations=("escalation_flag", "sum")
    )
    .reset_index()
)


# =====================================================
# STEP 18: CUSTOMER CHURN BY INDUSTRY AND COUNTRY
# =====================================================

print("\n========== STEP 18: CUSTOMER SEGMENTATION ==========")

# Calculate account-level churn status.
# An account is classified as churned if any of its
# subscriptions has churned.

account_churn = (
    subscriptions.groupby("account_id")
    .agg(
        has_churned_subscription=("churn_flag", "max"),
        total_subscriptions=("subscription_id", "count")
    )
    .reset_index()
)

customer_analysis = accounts.merge(
    account_churn,
    on="account_id",
    how="left",
    validate="one_to_one"
)

customer_analysis["has_churned_subscription"] = (
    customer_analysis["has_churned_subscription"].fillna(False)
)


# 1. Churn by industry

print("\n--- CHURN BY INDUSTRY ---")

industry_churn = (
    customer_analysis.groupby("industry")
    .agg(
        total_accounts=("account_id", "count"),
        churned_accounts=("has_churned_subscription", "sum"),
        churn_rate=("has_churned_subscription", "mean")
    )
)

industry_churn["churn_rate"] *= 100

print(industry_churn.round(2))


# 2. Churn by country

print("\n--- CHURN BY COUNTRY ---")

country_churn = (
    customer_analysis.groupby("country")
    .agg(
        total_accounts=("account_id", "count"),
        churned_accounts=("has_churned_subscription", "sum"),
        churn_rate=("has_churned_subscription", "mean")
    )
)

country_churn["churn_rate"] *= 100

print(country_churn.round(2))


# 3. Churn by referral source

print("\n--- CHURN BY REFERRAL SOURCE ---")

referral_churn = (
    customer_analysis.groupby("referral_source")
    .agg(
        total_accounts=("account_id", "count"),
        churned_accounts=("has_churned_subscription", "sum"),
        churn_rate=("has_churned_subscription", "mean")
    )
)

referral_churn["churn_rate"] *= 100

print(referral_churn.round(2))


# =====================================================
# STEP 19: DEEPER ENGAGEMENT ANALYSIS
# =====================================================

print("\n========== STEP 19: ENGAGEMENT ANALYSIS ==========")

# 1. Calculate feature error rate

feature_performance = (
    usage.groupby("feature_name")
    .agg(
        total_usage=("usage_count", "sum"),
        total_errors=("error_count", "sum"),
        average_duration=("usage_duration_secs", "mean")
    )
)

feature_performance["error_rate"] = (
    feature_performance["total_errors"] /
    feature_performance["total_usage"].where(
        feature_performance["total_usage"] != 0
    )
) * 100

print("\n--- FEATURE ERROR RATE ---")

print(
    feature_performance.sort_values(
        "error_rate", ascending=False
    ).round(2).head(10)
)


# 2. Beta feature adoption percentage

print("\n--- BETA FEATURE ADOPTION ---")

print(
    usage.groupby("is_beta_feature")
    .agg(
        usage_records=("usage_id", "count"),
        total_usage=("usage_count", "sum"),
        average_errors=("error_count", "mean")
    ).round(2)
)


# 3. Rebuild subscription engagement

subscription_engagement = (
    usage.groupby("subscription_id")
    .agg(
        total_usage=("usage_count", "sum"),
        total_duration=("usage_duration_secs", "sum"),
        total_errors=("error_count", "sum"),
        features_used=("feature_name", "nunique")
    )
    .reset_index()
)

engagement_churn = subscriptions[
    ["subscription_id", "churn_flag", "plan_tier"]
].merge(
    subscription_engagement,
    on="subscription_id",
    how="left",
    validate="one_to_one"
)

engagement_columns = [
    "total_usage",
    "total_duration",
    "total_errors",
    "features_used"
]

engagement_churn[engagement_columns] = (
    engagement_churn[engagement_columns].fillna(0)
)


# 4. Engagement by churn status

print("\n--- ENGAGEMENT BY CHURN STATUS ---")

engagement_summary = (
    engagement_churn.groupby("churn_flag")
    .agg(
        subscriptions=("subscription_id", "count"),
        avg_usage=("total_usage", "mean"),
        avg_duration=("total_duration", "mean"),
        avg_errors=("total_errors", "mean"),
        avg_features=("features_used", "mean")
    )
)

print(engagement_summary.round(2))


# =====================================================
# STEP 20: FINAL BUSINESS METRICS
# =====================================================

print("\n========== STEP 20: FINAL BUSINESS METRICS ==========")

# 1. Overall revenue

paid_subscriptions = subscriptions[
    (subscriptions["is_trial"] == False) &
    (subscriptions["churn_flag"] == False)
]

total_mrr = paid_subscriptions["mrr_amount"].sum()
total_arr = paid_subscriptions["arr_amount"].sum()

print("\n--- REVENUE ---")

print("Active Paid Subscriptions:", len(paid_subscriptions))
print("Active MRR:", total_mrr)
print("Active ARR:", total_arr)


# 2. Overall customer metrics

print("\n--- CUSTOMER METRICS ---")

print("Total Accounts:", len(accounts))

print("Total Subscriptions:", len(subscriptions))

print("Total Churned Subscriptions:",
      subscriptions["churn_flag"].sum())

print("Subscription Churn Rate:",
      round(subscriptions["churn_flag"].mean() * 100, 2), "%")


# 3. Churn reason summary

print("\n--- TOP CHURN REASONS ---")

print(churn_events["reason_code"].value_counts().head(5))


# 4. Support summary

print("\n--- SUPPORT SUMMARY ---")

print("Total Tickets:", len(tickets))

print("Total Escalations:", tickets["escalation_flag"].sum())

print("Average Satisfaction:",
      round(tickets["satisfaction_score"].mean(), 2))


# =====================================================
# STEP 21: EXPORT ANALYSIS RESULTS
# =====================================================

print("\n========== EXPORTING ANALYSIS RESULTS ==========")

output_folder = "data/processed"

os.makedirs(output_folder, exist_ok=True)

reports = {
    "industry_churn": industry_churn,
    "country_churn": country_churn,
    "referral_churn": referral_churn,
    "priority_analysis": priority_analysis,
    "feature_performance": feature_performance,
    "engagement_summary": engagement_summary,
    "account_support": account_support,
    "customer_analysis": customer_analysis,
    "engagement_churn": engagement_churn
}

for report_name, report_data in reports.items():

    report_data.to_csv(
        os.path.join(output_folder, report_name + ".csv")
    )

    print(report_name, "saved successfully!")


print("\nALL BUSINESS ANALYSIS COMPLETED!")
