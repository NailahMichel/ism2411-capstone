#ISM2411 Capstone - Marketing Analysis
#Author: [Nailah Michel]
#Date: [December 5, 2026]

#Business Questions:
# 1. Which campaign types generate the most revenue per conversion across different marketing channels?
# 2. Which marketing channel has the highest click-through rate (CTR), and does a higher CTR lead to more conversions?
# 3. Are there specific months when campaigns generate higher revenue despite similar spending levels?

#AI Disclosure:
# Explainer and Debugger
# - Used ChatGPT to explain Python concepts, troubleshoot errors, and assist with code syntax and visualization formatting.
# - Also used ChatGPT to discuss chart approaches.
# - I reviewed, tested, and examined the resulting outputs for my project.

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib.patches import Patch

# CONSISTENT COLORS FOR MARKETING CHANNELS
channel_colors = {
    "Display": "#98FFE2",       # Teal
    "Email": "#FF895E",         # Orange
    "Influencer": "#5A91FF",    # Blue
    "Paid Search": "#FF83D0",   # Pink
    "Social Media": "#C1F65F",  # Green
    "Television": "#FFDA37"     # Yellow
}


# ------- 1. LOAD DATA ------

DATA_FILE = "data/capstone_marketing.csv"
df = pd.read_csv(DATA_FILE)
print("Raw shape:", df.shape)

print("\nFirst five rows:")
print(df.head())

print("\nDataset information:")
df.info()

print("\nMissing values:")
print(df.isnull().sum())

print(df.describe())


# ------- 2. DATA CLEANING ------

#STANDARDIZE COLUMN NAMES
#reason: consistent column names make the data easier to reference and reduce errors when writing code.
df.columns = df.columns.str.lower().str.replace(" ", "_")
print(df.columns.tolist())


#CONVERT DATES INTO DATETIME FORMAT
#reason: dates must be in datetime format to analyze campaign performance over time
df["date"] = pd.to_datetime(
    df["date"],
    errors="coerce"
)
print("Missing or Invalid dates:", df["date"].isnull().sum())


#CLEAN ADVERTISING SPEND
#reason: advertising spend must be numeric to calculate campaign costs and compare marketing performance
df["spend"] = (
    df["spend"]
    .str.replace("$", "", regex=False)
    .str.replace(",", "", regex=False)
    .astype(float)
)


#CLEAN REVENUE
#reason: revenue must be numeric to calculate marketing performance and compare revenue with advertising spend
df["revenue"] = (
    df["revenue"]
    .str.replace("$", "", regex=False)
    .str.replace(",", "", regex=False)
    .astype(float)
)


#STANDARDIZE CHANNEL NAMES
#reason: extra spaces and inconsistent capitalization can cause issues when analyzing data
df["channel"] = df["channel"].str.strip().str.title()
print("\nChannel values before correcting misspellings:")
print(df["channel"].value_counts())


#CORRECT MISSPELLED CHANNEL NAMES
#reason: spelling differences should not cause campaigns from the same channel to be analyzed separately
df["channel"] = df["channel"].replace({
    "Paid Serch": "Paid Search",
    "Socail Media": "Social Media"
})


#IDENTIFY MISSING VALUES
#reason: missing conversion counts can't be treated as confirmed zero conversions when calculating performance
print("\nMissing conversions:", df["conversions"].isnull().sum())


#INVESTIGATE HIGH CONVERSIONS
#reason: extreme values can distort marketing metrics, so confirm whether they are valid changing them
print("\nConversion statistics:")
print(df["conversions"].describe())
print("\nRows with 9999 conversions:")
print(df[df["conversions"] == 9999])


#INVESTIGATE NEGATIVE REVENUE
#reason: negative revenue might represent refunds or adjustments, so its business meaning must be understood before deciding whether to exclude it
print("\nRows with negative revenue:")
print(df[df["revenue"] < 0])

#REMOVE EXACT DUPLICATE RECORDS
#reason: duplicate campaign records could cause the same spen, revenue, or conversions to be counted twice
df = df.drop_duplicates()
print("\nClean shape after removing duplicates:", df.shape)


# ------ 3. DERIVED COLUMNS ------

#CREATE MARKETING PERFORMANCE METRICS
#reason: these metrics help compare campaign performance using consistent measures.
df["ctr"] = (
    df["clicks"] / df["impressions"]
) * 100

#conversion rate: percentage of clicks that resulted in conversions
df["conversion_rate"] = (
    df["conversions"] / df["clicks"].replace(0, pd.NA)
) * 100

#return on advertising spend: revenue generated for each dollar spent on advertising
df["roas"] = (
    df["revenue"] / df["spend"].replace(0, pd.NA)
)


#EXTRACT MONTH AND QUATER FOR TIME-BASED ANALYSIS
#reason: these columns make it easier to group campaigns by month or quarter if an approved question requires it
df["month"] = df["date"].dt.month
df["quarter"] = df["date"].dt.quarter


# ------ 4. DESCRIPTIVE SUMMARY ------
print("\nDescriptive statistics:")
print(df.describe())
print("\nCampaigns by channel:")
print(df["channel"].value_counts())
print("\nSpend by channel:")
print(df.groupby("channel")["spend"].sum().sort_values(
    ascending=False
))
print("\nRevenue by channel:")
print(df.groupby("channel")["revenue"].sum().sort_values(
    ascending=False
))


# ------ 5. BUSINESS QUESTION 1 ------
# Question: Which campaign types generate the most revenue per conversion across different marketing channels?
# Finding: Product Launch campaigns through Television generated the highest revenue per conversion at $150.18.

#EXCLUDE ROWS WITHOUT CAMPAIGN TYPE OR CHANNEL LABELS
#reason: these rows would not contribute to the analysis of campaign performance
q1_data = df.dropna(subset=["campaign_type", "channel"]).copy()

#sum revenue and conversions within each campaign/channel group.
q1_summary = (
    q1_data.groupby(["campaign_type", "channel"], as_index=False)
    .agg(
        revenue=("revenue", "sum"),
        conversions=("conversions", "sum")
    )
)
#a group with zero conversions has no revenue-per-conversion value.
q1_summary["revenue_per_conversion"] = (
    q1_summary["revenue"] /
    q1_summary["conversions"].replace(0, pd.NA)
)
print("\nRevenue per conversion by campaign type and channel:")
print(q1_summary)

#CHART THE GROUP COMPARISONS
plt.figure(figsize=(12, 6))
sns.barplot(
    data=q1_summary,
    x="campaign_type",
    y="revenue_per_conversion",
    hue="channel",
    palette=channel_colors,
    edgecolor="#000000",
    linewidth=1
)
plt.title("Revenue per Conversion by Campaign Type and Channel")
plt.xlabel("Campaign Type")
plt.ylabel("Revenue per Conversion ($)")
plt.xticks(rotation=30, ha="right")
plt.tight_layout()
plt.savefig("charts/question_1.png", dpi=300, bbox_inches="tight")
plt.show()
plt.close()

# ------ 6. BUSINESS QUESTION 2 ------
# Question: Which marketing channel has the highest click-through rate (CTR), and does a higher CTR lead to more conversions?
# Finding: Paid Search had the highest click-through rate at 4.01%, generating 130,925 conversions.
# Finding: The correlation between channel CTR and total conversions was 0.87.
# Finding: This indicates a positive relationship between CTR and conversions.

#USE ROWS WITH RECORDED CONVERSIONS
#reason: These rows will allow channel comparisons to use the same record for clicks, impressions, and conversions
q2_data = df.dropna(subset=["channel","conversions"]).copy()

#SUM CLICKS, IMPRESSIONS, AND CONVERSIONS BY CHANNEL
q2_summary = (
    q2_data.groupby("channel", as_index=False)
    .agg(
        clicks=("clicks", "sum"),
        impressions=("impressions", "sum"),
        conversions=("conversions", "sum")
    )
)
#CALCULATE CTR FOR EACH CHANNEL AS CLICKS DIVIDED BY IMPRESSIONS
q2_summary["ctr"] = (
    q2_summary["clicks"] / 
    q2_summary["impressions"].replace(0, pd.NA)
) * 100
print("\nCTR and conversions by channel:")
print(q2_summary.sort_values("ctr", ascending=False))

#each point represents one channel
#compare its CTR with its total conversions
q2_chart = q2_summary.sort_values("ctr", ascending=True).copy()

plt.figure(figsize=(10, 6))

colors = [channel_colors.get(channel) for channel in q2_chart["channel"]]
bars = plt.barh(
    q2_chart["channel"],
    q2_chart["ctr"],
    color=colors,
    edgecolor="#333333",
    linewidth=0.8
)
plt.title("Click-Through Rate by Marketing Channel")
plt.xlabel("Click-Through Rate (%)")
plt.ylabel("Marketing Channel")

# Label each bar with its CTR and total conversions.
for bar, (_, row) in zip(bars, q2_chart.iterrows()):
    plt.text(
        bar.get_width(),
        bar.get_y() + bar.get_height() / 2,
        f'  {row["ctr"]:.2f}% CTR | {row["conversions"]:,.0f} conversions',
        va="center",
        fontsize=9
    )
plt.grid(axis="x", linestyle="--", alpha=0.25)
plt.gca().set_axisbelow(True)

#ADD EXTRA SPACE ON THE RIGHT FOR LABELS
plt.xlim(0, q2_chart["ctr"].max() * 1.40)
plt.tight_layout()
plt.savefig("charts/question_2.png", dpi=300, bbox_inches="tight")
plt.show()
plt.close()

# ------ 7. BUSINESS QUESTION 3 ------
# Question: Are there specific months when campaigns generate higher revenue despite similar spending levels?
# Finding: November generated the highest total revenue at $5,113,838.04, with marketing spending of $3,260,970.48.
# Finding: September had the highest return on advertising spend (ROAS) at 1.64

#REMOVE ROWS WITHOUT DATES
#reason: these rows can't be assigned to a month
q3_data = df.dropna(subset=["date", "spend", "revenue"]).copy()

#GROUP CAMPAIGN SPENDING AND REVENUE BY MONTH
#reason: monthly totals allow comparison of marketing performance over time
q3_summary = (
    q3_data.groupby(q3_data["date"].dt.month)
    .agg(
        spend=("spend", "sum"),
        revenue=("revenue", "sum")
    )
    .reset_index()
)
#RENAME THE DATE COLUMN TO MONTH
q3_summary = q3_summary.rename(columns={"date": "month"})

#CONVERT MONTH NUMBERS INTO MONTH NAMES
month_names = {
    1: "January", 2: "February", 3: "March",
    4: "April", 5: "May", 6: "June",
    7: "July", 8: "August", 9: "September",
    10: "October", 11: "November", 12: "December"
}
q3_summary["month"] = q3_summary["month"].map(month_names)

#RESHAPE DATA FOR GROUPER BAR CHART
q3_chart = q3_summary.melt(
    id_vars="month",
    value_vars=["spend", "revenue"],
    var_name="Metric",
    value_name="Amount"
)

#CHART MONTHLY SPENDING VS. REVENUE
# Convert spending and revenue to millions of dollars for easier comparison
q3_chart["Amount"] = q3_chart["Amount"] / 1_000_000
plt.figure(figsize=(13, 6))
sns.barplot(
    data=q3_chart,
    x="month",
    y="Amount",
    hue="Metric",
    hue_order=["spend", "revenue"],
    palette=["#CE25AF", "#52E7E9"],
    edgecolor="#333333",
    linewidth=0.8
)

plt.title("Monthly Marketing Spend vs. Revenue Generated", fontsize=15)
plt.xlabel("Month")
plt.ylabel("Amount (Millions of $)")
plt.xticks(rotation=30, ha="right")
plt.legend(
    handles=[
        Patch(facecolor="#CE25AF", edgecolor="#000000", label="Marketing Spend"),
        Patch(facecolor="#52E7E9", edgecolor="#000000", label="Revenue Generated")
    ],
    title="Monthly Financial Metrics",
    loc="upper left"
)
plt.grid(axis="y", linestyle="--", alpha=0.25)
plt.gca().set_axisbelow(True)
plt.tight_layout()
plt.savefig("charts/question_3.png", dpi=300, bbox_inches="tight")
plt.show()
plt.close()


# ------  NUMERICAL BUSINESS FINDINGS ------

# QUESTION 1: Revenue per conversion
q1_results = q1_summary.dropna(
    subset=["revenue_per_conversion"]
).sort_values(
    "revenue_per_conversion",
    ascending=False
)
best_q1 = q1_results.iloc[0]
print("\n========== QUESTION 1 FINDING ==========")
print(
    f"{best_q1['campaign_type']} campaigns through "
    f"{best_q1['channel']} generated the highest "
    f"revenue per conversion at "
    f"${best_q1['revenue_per_conversion']:,.2f}."
)
print("\nTop 5 campaign/channel combinations:")
print(q1_results.head(5).to_string(index=False))


# QUESTION 2: Click-through rate and conversions
q2_results = q2_summary.sort_values(
    "ctr",
    ascending=False
)
best_q2 = q2_results.iloc[0]

correlation = q2_summary["ctr"].corr(
    q2_summary["conversions"]
)
print("\n========== QUESTION 2 FINDING ==========")
print(
    f"{best_q2['channel']} had the highest click-through "
    f"rate at {best_q2['ctr']:.2f}%, generating "
    f"{best_q2['conversions']:,.0f} conversions."
)
print(
    f"The correlation between channel CTR and total "
    f"conversions was {correlation:.2f}."
)
if correlation > 0:
    print("This indicates a positive relationship between CTR and conversions.")
elif correlation < 0:
    print("This indicates a negative relationship between CTR and conversions.")
else:
    print("There was no linear relationship between CTR and conversions.")
print("\nCTR and conversions by channel:")
print(q2_results.to_string(index=False))


# QUESTION 3: Monthly spending and revenue
q3_summary["roas"] = (
    q3_summary["revenue"] / q3_summary["spend"]
)
best_revenue_month = q3_summary.loc[
    q3_summary["revenue"].idxmax()
]
best_roas_month = q3_summary.loc[
    q3_summary["roas"].idxmax()
]
print("\n========== QUESTION 3 FINDING ==========")
print(
    f"{best_revenue_month['month']} generated the highest "
    f"total revenue at "
    f"${best_revenue_month['revenue']:,.2f}, "
    f"with marketing spending of "
    f"${best_revenue_month['spend']:,.2f}."
)
print(
    f"{best_roas_month['month']} had the highest return "
    f"on advertising spend (ROAS) at "
    f"{best_roas_month['roas']:.2f}."
)
# Compare months with spending levels within 10%
print("\nMonths with similar spending (within 10%):")
import itertools
similar_months_found = False
for month_a, month_b in itertools.combinations(
    q3_summary.to_dict("records"), 2
):
    spend_difference = abs(
        month_a["spend"] - month_b["spend"]
    )
    relative_difference = (
        spend_difference /
        max(abs(month_a["spend"]), abs(month_b["spend"]))
    )
    if relative_difference <= 0.10:
        similar_months_found = True
        higher = (
            month_a if month_a["revenue"] > month_b["revenue"]
            else month_b
        )
        lower = (
            month_b if higher is month_a
            else month_a
        )
        print(
            f"{month_a['month']} vs. {month_b['month']}: "
            f"Spending ${month_a['spend']:,.2f} vs. "
            f"${month_b['spend']:,.2f}; "
            f"{higher['month']} generated "
            f"${higher['revenue'] - lower['revenue']:,.2f} "
            f"more revenue."
        )
if not similar_months_found:
    print("No months had spending levels within 10% of each other.")
print("\nComplete monthly performance:")
print(
    q3_summary.sort_values("month").to_string(index=False)
)

# ------ 8. SAVE CLEAN DATA ------
df.to_csv("data/clean_data.csv", index=False)
print("\nCapstone complete. Clean data saved to data/clean_data.csv")