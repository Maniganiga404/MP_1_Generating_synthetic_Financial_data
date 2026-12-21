
import csv
from pathlib import Path


def generate_data_quality_report(accounts, validation_results):

    total_transactions = 0
    posted_transactions = 0
    declined_transactions = 0

    # COUNT TRANSACTIONS
    for account in accounts:

        transactions = account["transactions"]

        total_transactions += len(transactions)

        for transaction in transactions:

            if transaction.get("status") == "POSTED":
                posted_transactions += 1

            elif transaction.get("status") == "DECLINED":
                declined_transactions += 1

    # INITIALIZE REPORT
    report = {
        "total_customers": len(accounts),
        "total_transactions": total_transactions,
        "posted_transactions": posted_transactions,
        "declined_transactions": declined_transactions,
        "balance_validation_failures": 0,
        "account_policy_failures": 0,
        "amount_validation_failures": 0,
        "duplicate_validation_failures": 0,
        "timestamp_validation_failures": 0,
        "required_fields_failures": 0
    }

    # CHECK VALIDATION RESULTS
    for result in validation_results:

        # Balance validation returns True or False
        if not result["balance"]:
            report["balance_validation_failures"] += 1

        if not result["account_policy"]["is_valid"]:
            report["account_policy_failures"] += 1

        if not result["amount"]["is_valid"]:
            report["amount_validation_failures"] += 1

        if not result["duplicates"]["is_valid"]:
            report["duplicate_validation_failures"] += 1

        if not result["timestamps"]["is_valid"]:
            report["timestamp_validation_failures"] += 1

        if not result["required_fields"]["is_valid"]:
            report["required_fields_failures"] += 1

    # EXPORT REPORT
    output_dir = Path("data/generated")
    output_dir.mkdir(parents=True, exist_ok=True)

    report_file = output_dir / "data_quality_report.csv"

    with open(
        report_file,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.writer(file)

        writer.writerow(["Metric", "Value"])

        for metric, value in report.items():
            writer.writerow([metric, value])

    # DISPLAY REPORT
    print("\nDATA QUALITY REPORT")
    print("=" * 45)

    for metric, value in report.items():
        print(f"{metric}: {value}")

    print("\nReport saved to:", report_file)
