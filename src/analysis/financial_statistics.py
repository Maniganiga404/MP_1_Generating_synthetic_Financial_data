
import pandas as pd
from pathlib import Path


# =====================================================
# LOAD DATA
# =====================================================

data_dir = Path("data/generated")

profiles = pd.read_csv(data_dir / "financial_profiles.csv")
transactions = pd.read_csv(data_dir / "transactions.csv")


# =====================================================
# CALCULATE FINANCIAL STATISTICS
# =====================================================

posted = transactions[
    transactions["status"] == "POSTED"
]

declined = transactions[
    transactions["status"] == "DECLINED"
]

credits = posted[
    posted["credit_debit"] == "CREDIT"
]

debits = posted[
    posted["credit_debit"] == "DEBIT"
]


statistics = {
    "Total Customers": len(profiles),

    "Average Monthly Income (INR)":
        profiles["monthly_income"].mean(),

    "Average Essential Expenses (INR)":
        profiles["essential_expenses_total"].mean(),

    "Average Savings (INR)":
        profiles["savings"].mean(),

    "Average Investment (INR)":
        profiles["investment"].mean(),

    "Total Posted Credits (INR)":
        credits["amount"].sum(),

    "Total Posted Debits (INR)":
        debits["amount"].sum(),

    "Total Posted Transactions":
        len(posted),

    "Total Declined Transactions":
        len(declined),

    "Average Posted Transaction Amount (INR)":
        posted["amount"].mean()
}


# =====================================================
# SAVE STATISTICS
# =====================================================

output_dir = Path("docs/financial_analysis")
output_dir.mkdir(parents=True, exist_ok=True)

output_file = output_dir / "financial_statistics.txt"


with open(output_file, "w", encoding="utf-8") as file:

    file.write("SYNTHETIC FINANCIAL DATA - STATISTICS\n")
    file.write("=" * 50 + "\n\n")

    for metric, value in statistics.items():

        if isinstance(value, float):
            formatted_value = f"{value:,.2f}"
        else:
            formatted_value = str(value)

        file.write(f"{metric}: {formatted_value}\n")


# =====================================================
# DISPLAY RESULTS
# =====================================================

print("\nFINANCIAL STATISTICS")
print("=" * 50)

for metric, value in statistics.items():

    if isinstance(value, float):
        print(f"{metric}: {value:,.2f}")
    else:
        print(f"{metric}: {value}")

print("\nStatistics saved to:", output_file)
