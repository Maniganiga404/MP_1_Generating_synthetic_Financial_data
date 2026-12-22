
import pandas as pd
import matplotlib.pyplot as plt

from pathlib import Path


# =====================================================
# LOAD DATA
# =====================================================

data_dir = Path("data/generated")

profiles = pd.read_csv(
    data_dir / "financial_profiles.csv"
)

customers = pd.read_csv(
    data_dir / "customers.csv"
)

transactions = pd.read_csv(
    data_dir / "transactions.csv"
)


# =====================================================
# PREPARE TRANSACTION DATA
# =====================================================

transactions = transactions.merge(
    customers[["customer_id", "archetype_id"]],
    on="customer_id",
    how="left"
)

posted = transactions[
    transactions["status"] == "POSTED"
].copy()

posted["credits"] = posted["amount"].where(
    posted["credit_debit"] == "CREDIT",
    0
)

posted["debits"] = posted["amount"].where(
    posted["credit_debit"] == "DEBIT",
    0
)


# =====================================================
# ARCHETYPE-WISE FINANCIAL STATISTICS
# =====================================================

financial_columns = [
    "monthly_income",
    "essential_expenses_total",
    "business_expenses",
    "work_related_expenses",
    "debt_burden",
    "discretionary_spending",
    "savings",
    "investment"
]

financial_summary = profiles.groupby(
    "archetype_id"
)[financial_columns].mean().round(2)


# =====================================================
# TRANSACTION STATISTICS
# =====================================================

transaction_summary = posted.groupby(
    "archetype_id"
).agg(
    transaction_count=("customer_id", "size"),
    total_credits=("credits", "sum"),
    total_debits=("debits", "sum"),
    average_transaction=("amount", "mean")
).round(2)


# =====================================================
# TRANSACTION CATEGORY DISTRIBUTION
# =====================================================

category_summary = pd.crosstab(
    transactions["archetype_id"],
    transactions["category"]
)


# =====================================================
# MONTHLY CASH FLOW
# =====================================================

posted["month"] = pd.to_datetime(
    posted["timestamp"]
).dt.to_period("M").astype(str)

monthly_cash_flow = posted.groupby(
    ["archetype_id", "month"]
)[["credits", "debits"]].sum().round(2)


# =====================================================
# OUTPUT DIRECTORY
# =====================================================

output_dir = Path(
    "docs/financial_analysis"
)

output_dir.mkdir(
    parents=True,
    exist_ok=True
)


# =====================================================
# SAVE CSV REPORTS
# =====================================================

financial_summary.to_csv(
    output_dir / "archetype_financial_summary.csv"
)

transaction_summary.to_csv(
    output_dir / "archetype_transaction_summary.csv"
)

category_summary.to_csv(
    output_dir / "archetype_category_distribution.csv"
)

monthly_cash_flow.to_csv(
    output_dir / "archetype_monthly_cash_flow.csv"
)


# =====================================================
# GENERATE FINANCIAL COMPARISON CHART
# =====================================================

financial_summary[
    ["monthly_income", "essential_expenses_total",
     "savings", "investment"]
].plot(
    kind="bar",
    figsize=(12, 6)
)

plt.title("Financial Comparison Across Archetypes")
plt.xlabel("Customer Archetype")
plt.ylabel("Average Amount (INR)")
plt.xticks(rotation=0)
plt.legend()
plt.tight_layout()

plt.savefig(
    output_dir / "archetype_financial_comparison.png",
    dpi=300
)

plt.close()


# =====================================================
# GENERATE TRANSACTION COMPARISON CHART
# =====================================================

transaction_summary[
    ["total_credits", "total_debits"]
].plot(
    kind="bar",
    figsize=(12, 6)
)

plt.title("Credits and Debits Across Archetypes")
plt.xlabel("Customer Archetype")
plt.ylabel("Amount (INR)")
plt.xticks(rotation=0)
plt.tight_layout()

plt.savefig(
    output_dir / "archetype_transaction_comparison.png",
    dpi=300
)

plt.close()


# =====================================================
# GENERATE MONTHLY CASH FLOW CHART
# =====================================================

monthly_cash_flow.unstack(
    level="archetype_id"
)["credits"].plot(
    figsize=(12, 6),
    marker="o"
)

plt.title("Monthly Credit Trends Across Archetypes")
plt.xlabel("Month")
plt.ylabel("Total Credits (INR)")
plt.xticks(rotation=45)
plt.tight_layout()

plt.savefig(
    output_dir / "archetype_monthly_credit_trends.png",
    dpi=300
)

plt.close()


# =====================================================
# GENERATE WRITTEN VALIDATION REPORT
# =====================================================

report_file = output_dir / "archetype_validation_report.txt"

with open(
    report_file,
    "w",
    encoding="utf-8"
) as file:

    file.write(
        "ARCHETYPE-WISE STATISTICAL VALIDATION REPORT\n"
    )

    file.write("=" * 65 + "\n\n")

    file.write("1. FINANCIAL PROFILE SUMMARY\n")
    file.write("-" * 65 + "\n")

    file.write(
        financial_summary.to_string()
    )

    file.write("\n\n2. TRANSACTION SUMMARY\n")
    file.write("-" * 65 + "\n")

    file.write(
        transaction_summary.to_string()
    )

    file.write("\n\n3. TRANSACTION CATEGORY DISTRIBUTION\n")
    file.write("-" * 65 + "\n")

    file.write(
        category_summary.to_string()
    )

    file.write("\n\n4. MONTHLY CASH FLOW\n")
    file.write("-" * 65 + "\n")

    file.write(
        monthly_cash_flow.to_string()
    )

    file.write("\n\n")
    file.write("END OF REPORT\n")


# =====================================================
# DISPLAY RESULTS
# =====================================================

print("\nARCHETYPE VALIDATION REPORT")
print("=" * 65)

print("\nFINANCIAL SUMMARY")
print(financial_summary)

print("\nTRANSACTION SUMMARY")
print(transaction_summary)

print("\nCATEGORY DISTRIBUTION")
print(category_summary)

print("\nMONTHLY CASH FLOW")
print(monthly_cash_flow)

print("\nAll reports and charts generated successfully.")

print("Output folder:", output_dir)
