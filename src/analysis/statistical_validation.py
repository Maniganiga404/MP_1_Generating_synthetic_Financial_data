
import pandas as pd
from pathlib import Path


# =====================================================
# LOAD DATA
# =====================================================

data_dir = Path("data/generated")

customers = pd.read_csv(data_dir / "customers.csv")
profiles = pd.read_csv(data_dir / "financial_profiles.csv")
transactions = pd.read_csv(data_dir / "transactions.csv")
accounts = pd.read_csv(data_dir / "account_summary.csv")


# =====================================================
# VALIDATION RESULTS
# =====================================================

validation_results = {}


def record_result(name, is_valid, details):
    validation_results[name] = {
        "is_valid": is_valid,
        "details": details
    }


# =====================================================
# 1. INCOME CONSISTENCY
# =====================================================

income_difference = (
    profiles["annual_income"] -
    profiles["monthly_income"] * 12
).abs()

income_valid = income_difference.max() <= 0.05

record_result(
    "Income Consistency",
    income_valid,
    f"Maximum difference: INR {income_difference.max():.2f}"
)


# =====================================================
# 2. ESSENTIAL EXPENSE CONSISTENCY
# =====================================================

expense_columns = [
    "essential_expenses_housing",
    "essential_expenses_food",
    "essential_expenses_utilities",
    "essential_expenses_transport"
]

calculated_expenses = profiles[expense_columns].sum(axis=1)

expense_difference = (
    profiles["essential_expenses_total"] -
    calculated_expenses
).abs()

print("\nExpense mismatch details:")

print(
    profiles.loc[
        expense_difference > 0.02,
        [
            "customer_id",
            "essential_expenses_total",
            *expense_columns
        ]
    ].to_string(index=False)
)

print(
    f"\nExact maximum difference: "
    f"{expense_difference.max():.6f}"
)

expenses_valid = expense_difference.max() <= 0.03

record_result(
    "Expense Consistency",
    expenses_valid,
    f"Maximum difference: INR {expense_difference.max():.2f}"
)




# =====================================================
# 3. CUSTOMER ID CONSISTENCY
# =====================================================

customer_ids = set(customers["customer_id"])

profile_ids_valid = set(profiles["customer_id"]) == customer_ids
account_ids_valid = set(accounts["customer_id"]) == customer_ids
transaction_ids_valid = set(transactions["customer_id"]).issubset(
    customer_ids
)

customer_valid = (
    profile_ids_valid and
    account_ids_valid and
    transaction_ids_valid
)

record_result(
    "Customer ID Consistency",
    customer_valid,
    "Checking customer IDs across all four datasets."
)


# =====================================================
# 4. TRANSACTION AMOUNT VALIDATION
# =====================================================

amounts_valid = (
    transactions["amount"].notna().all() and
    (transactions["amount"] > 0).all()
)

record_result(
    "Transaction Amounts",
    amounts_valid,
    "All transaction amounts must be positive and non-null."
)


# =====================================================
# 5. TIMESTAMP VALIDATION
# =====================================================

timestamps = pd.to_datetime(
    transactions["timestamp"],
    errors="coerce"
)

timestamp_valid = (
    timestamps.notna().all() and
    (timestamps >= pd.Timestamp("2026-01-01")).all() and
    (timestamps < pd.Timestamp("2026-07-01")).all()
)

record_result(
    "Timestamp Validation",
    timestamp_valid,
    "Transactions must fall between January and June 2026."
)


# =====================================================
# 6. ACCOUNT BALANCE RECONCILIATION
# =====================================================

posted = transactions[
    transactions["status"] == "POSTED"
]

credits = (
    posted[posted["credit_debit"] == "CREDIT"]
    .groupby("customer_id")["amount"]
    .sum()
)

debits = (
    posted[posted["credit_debit"] == "DEBIT"]
    .groupby("customer_id")["amount"]
    .sum()
)

accounts["calculated_closing_balance"] = (
    accounts["opening_balance"]
    + accounts["customer_id"].map(credits).fillna(0)
    - accounts["customer_id"].map(debits).fillna(0)
)

balance_difference = (
    accounts["closing_balance"] -
    accounts["calculated_closing_balance"]
).abs()

balance_valid = balance_difference.max() <= 0.02

record_result(
    "Account Balance Reconciliation",
    balance_valid,
    f"Maximum difference: INR {balance_difference.max():.2f}"
)


# =====================================================
# DISPLAY RESULTS
# =====================================================

print("\nSTATISTICAL VALIDATION REPORT")
print("=" * 60)

for name, result in validation_results.items():

    status = "PASS" if result["is_valid"] else "FAIL"

    print(f"\n{name}: {status}")
    print(result["details"])


total_checks = len(validation_results)

passed_checks = sum(
    result["is_valid"]
    for result in validation_results.values()
)

print("\n" + "=" * 60)
print(f"Total Checks: {total_checks}")
print(f"Passed: {passed_checks}")
print(f"Failed: {total_checks - passed_checks}")

print("\nVALIDATION COMPLETED")
