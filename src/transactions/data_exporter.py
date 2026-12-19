
import csv
import json
from pathlib import Path


def flatten_dict(data, parent_key="", separator="_"):

    flattened = {}

    for key, value in data.items():

        new_key = (
            f"{parent_key}{separator}{key}"
            if parent_key else key
        )

        if isinstance(value, dict):
            flattened.update(
                flatten_dict(value, new_key, separator)
            )

        elif isinstance(value, list):
            flattened[new_key] = json.dumps(value)

        else:
            flattened[new_key] = value

    return flattened


def write_csv(file_path, rows):

    if not rows:
        return

    fieldnames = list(dict.fromkeys(
        key for row in rows for key in row
    ))

    with open(file_path, "w", newline="", encoding="utf-8") as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames,
            extrasaction="ignore"
        )

        writer.writeheader()
        writer.writerows(rows)


def export_financial_data(customers, profiles, accounts):

    output_dir = Path("data/generated")
    output_dir.mkdir(parents=True, exist_ok=True)

    # JSON EXPORT
    data = []

    for customer, profile, account in zip(
        customers, profiles, accounts
    ):
        data.append({
            "customer": customer,
            "financial_profile": profile,
            "account_data": account
        })

    json_file = output_dir / "synthetic_financial_data.json"

    with open(json_file, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, default=str)

    # CUSTOMER CSV
    customer_rows = [
        flatten_dict(customer) for customer in customers
    ]

    write_csv(
        output_dir / "customers.csv",
        customer_rows
    )

    # PROFILE CSV
    profile_rows = [
        {
            "customer_id": customer["customer_id"],
            **flatten_dict(profile)
        }
        for customer, profile in zip(customers, profiles)
    ]

    write_csv(
        output_dir / "financial_profiles.csv",
        profile_rows
    )

    # TRANSACTION CSV
    transaction_rows = []

    for account in accounts:

        for transaction in account["transactions"]:

            transaction_rows.append({
                "customer_id": account["customer_id"],
                "account_type": account["account_type"],
                "allow_overdraft": account["allow_overdraft"],
                "overdraft_limit": account["overdraft_limit"],
                **flatten_dict(transaction)
            })

    write_csv(
        output_dir / "transactions.csv",
        transaction_rows
    )

    # ACCOUNT SUMMARY CSV
    summary_rows = []

    for account in accounts:

        summary_rows.append({
            "customer_id": account["customer_id"],
            "account_type": account["account_type"],
            "allow_overdraft": account["allow_overdraft"],
            "overdraft_limit": account["overdraft_limit"],
            "opening_balance": account["opening_balance"],
            "closing_balance": account["closing_balance"]
        })

    write_csv(
        output_dir / "account_summary.csv",
        summary_rows
    )

    print("\nALL DATA EXPORTED SUCCESSFULLY")
    print("Total Customers:", len(customers))
    print("Total Profiles:", len(profiles))
    print("Total Accounts:", len(accounts))
    print("Output Folder:", output_dir)
