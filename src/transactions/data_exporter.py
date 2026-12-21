
import csv
import json
from pathlib import Path
import xml.etree.ElementTree as ET
from datetime import datetime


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



def export_rebit_xml(accounts):
    output_dir = Path("data/generated")
    output_dir.mkdir(parents=True, exist_ok=True)

    # LOAD SYNTHETIC ACCOUNT METADATA
    metadata_path = Path("config/rebit_test_metadata.json")

    with open(metadata_path, "r", encoding="utf-8") as file:
        metadata = json.load(file)

    namespace = "http://api.rebit.org.in/FISchema/deposit"
    ET.register_namespace("aa", namespace)

    def tag(name):
        return f"{{{namespace}}}{name}"

    root = ET.Element("SyntheticFinancialDataset")
    root.set("format", "ReBIT Deposit FI v2.0-inspired")
    root.set("synthetic", "true")

    valid_modes = {
        "CASH", "UPI", "IMPS", "NEFT", "RTGS",
        "CARD", "ATM", "CHEQUE", "DEMAND_DRAFT",
        "AUTO_DEBIT", "INTEREST_CREDIT", "NACH",
        "ECS", "REMITTANCE", "OTHERS"
    }

    for account in accounts:
        customer_id = account["customer_id"]

        account_element = ET.SubElement(
            root, tag("Account")
        )

        account_element.set("type", "deposit")
        account_element.set("version", "2.0")
        account_element.set("linkedAccRef", customer_id)
        account_element.set(
            "maskedAccNumber",
            "SYNTHETIC-NO-REAL-ACCOUNT"
        )

        # SYNTHETIC ACCOUNT METADATA
        account_metadata = ET.SubElement(
            account_element, "SyntheticAccountMetadata"
        )

        metadata_fields = {
            "currency": "currency",
            "accountSubType": "account_subtype",
            "accountStatus": "account_status",
            "balanceTimestamp": "balance_timestamp",
            "openingDate": "opening_date",
            "branch": "branch",
            "holderType": "holder_type",
            "ckycRegistered": "ckyc_registered"
        }

        for xml_name, config_name in metadata_fields.items():
            if config_name in metadata:
                account_metadata.set(
                    xml_name, str(metadata[config_name])
                )

        # ACCOUNT SUMMARY
        summary = ET.SubElement(
            account_element, "SyntheticAccountSummary"
        )

        summary.set(
            "accountType", account["account_type"]
        )
        summary.set(
            "openingBalance", str(account["opening_balance"])
        )
        summary.set(
            "closingBalance", str(account["closing_balance"])
        )
        summary.set(
            "overdraftLimit", str(account["overdraft_limit"])
        )

        # POSTED TRANSACTIONS ONLY
        transactions = account["transactions"]

        posted_transactions = [
            txn for txn in transactions
            if txn.get("status") == "POSTED"
        ]

        if not posted_transactions:
            continue

        timestamps = [
            datetime.strptime(
                txn["timestamp"], "%Y-%m-%d %H:%M:%S"
            )
            for txn in posted_transactions
        ]

        transaction_element = ET.SubElement(
            account_element, tag("Transactions")
        )

        transaction_element.set(
            "startDate",
            min(timestamps).strftime("%Y-%m-%d")
        )
        transaction_element.set(
            "endDate",
            max(timestamps).strftime("%Y-%m-%d")
        )

        for index, txn in enumerate(
            posted_transactions, start=1
        ):
            item = ET.SubElement(
                transaction_element, tag("Transaction")
            )

            item.set(
                "txnId", f"{customer_id}-T{index:06d}"
            )

            item.set(
                "type",
                "CREDIT" if txn["credit_debit"] == "CREDIT"
                else "DEBIT"
            )

            mode = txn.get("payment_mode", "OTHERS")

            item.set(
                "mode",
                mode if mode in valid_modes else "OTHERS"
            )

            item.set("amount", str(txn["amount"]))
            item.set("narration", str(txn["narration"]))
            item.set(
                "transactionalBalance", str(txn["balance"])
            )
            item.set(
                "transactionTimestamp", txn["timestamp"]
            )
            item.set("valueDate", txn["timestamp"])

    tree = ET.ElementTree(root)
    ET.indent(tree, space="    ")

    xml_file = output_dir / "rebit_deposit_fi.xml"

    tree.write(
        xml_file,
        encoding="utf-8",
        xml_declaration=True
    )

    print("\nSYNTHETIC XML EXPORTED SUCCESSFULLY")
    print("Output:", xml_file)