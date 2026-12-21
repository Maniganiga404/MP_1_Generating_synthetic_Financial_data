
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path


# =====================================================
# LOAD DATA
# =====================================================

data_dir = Path("data/generated")

customers = pd.read_csv(data_dir / "customers.csv")
profiles = pd.read_csv(data_dir / "financial_profiles.csv")
transactions = pd.read_csv(data_dir / "transactions.csv")


# =====================================================
# OUTPUT DIRECTORY
# =====================================================

output_dir = Path("docs/financial_analysis")
output_dir.mkdir(parents=True, exist_ok=True)


# =====================================================
# 1. CUSTOMER DISTRIBUTION
# =====================================================

customer_counts = customers["archetype_name"].value_counts()

customer_counts.plot(
    kind="bar",
    figsize=(8, 5),
    edgecolor="black"
)

plt.title("Customer Distribution by Archetype")
plt.xlabel("Customer Archetype")
plt.ylabel("Number of Customers")
plt.xticks(rotation=20)
plt.tight_layout()

plt.savefig(output_dir / "customer_distribution.png", dpi=300)
plt.close()


# =====================================================
# 2. MONTHLY INCOME DISTRIBUTION
# =====================================================

plt.figure(figsize=(8, 5))

plt.hist(
    profiles["monthly_income"],
    bins=10,
    edgecolor="black"
)

plt.title("Monthly Income Distribution")
plt.xlabel("Monthly Income (INR)")
plt.ylabel("Number of Customers")
plt.tight_layout()

plt.savefig(output_dir / "income_distribution.png", dpi=300)
plt.close()


# =====================================================
# 3. ESSENTIAL EXPENSES BREAKDOWN
# =====================================================

expense_columns = [
    "essential_expenses_housing",
    "essential_expenses_food",
    "essential_expenses_utilities",
    "essential_expenses_transport"
]

expense_totals = profiles[expense_columns].sum()

expense_totals.plot(
    kind="bar",
    figsize=(8, 5),
    edgecolor="black"
)

plt.title("Essential Expenses Breakdown")
plt.xlabel("Expense Category")
plt.ylabel("Total Amount (INR)")
plt.xticks(rotation=20)
plt.tight_layout()

plt.savefig(output_dir / "expense_breakdown.png", dpi=300)
plt.close()


# =====================================================
# 4. TRANSACTION TYPE DISTRIBUTION
# =====================================================

transaction_counts = transactions["transaction_type"].value_counts()

transaction_counts.plot(
    kind="bar",
    figsize=(10, 5),
    edgecolor="black"
)

plt.title("Transaction Type Distribution")
plt.xlabel("Transaction Type")
plt.ylabel("Number of Transactions")
plt.xticks(rotation=45, ha="right")
plt.tight_layout()

plt.savefig(output_dir / "transaction_distribution.png", dpi=300)
plt.close()


# =====================================================
# 5. MONTHLY CREDIT VS DEBIT
# =====================================================

transactions["timestamp"] = pd.to_datetime(
    transactions["timestamp"]
)

transactions["month"] = (
    transactions["timestamp"].dt.to_period("M")
)

posted = transactions[
    transactions["status"] == "POSTED"
]

monthly_flow = posted.pivot_table(
    index="month",
    columns="credit_debit",
    values="amount",
    aggfunc="sum",
    fill_value=0
)

monthly_flow.plot(
    kind="bar",
    figsize=(10, 5)
)

plt.title("Monthly Credit vs Debit")
plt.xlabel("Month")
plt.ylabel("Transaction Amount (INR)")
plt.xticks(rotation=30)
plt.tight_layout()

plt.savefig(output_dir / "monthly_cash_flow.png", dpi=300)
plt.close()


print("\nFINANCIAL ANALYSIS COMPLETED")
print("Graphs saved in:", output_dir)
