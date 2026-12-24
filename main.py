
from src.archetypes.archetype_engine import ArchetypeEngine
from src.archetypes.customer_generator import CustomerGenerator
from src.archetypes.financial_profile_generator import (
    FinancialProfileGenerator
)
from src.transactions.transaction_generator import (
    TransactionGenerator
)
from src.transactions.data_exporter import (
    export_financial_data,
    export_rebit_xml
)
from src.transactions.data_quality_report import (
    generate_data_quality_report
)


# =========================================================
# ARCHETYPE ENGINE
# =========================================================

engine = ArchetypeEngine(
    "config/archetypes.json"
)


# =========================================================
# CUSTOMER GENERATOR
# =========================================================

customer_generator = CustomerGenerator(
    archetype_engine=engine,
    seed=42
)


# =========================================================
# GENERATE CUSTOMERS FROM ALL ARCHETYPES
# =========================================================

customers = []

archetype_counts = {
    "A1": 84,
    "A2": 84,
    "A3": 83,
    "A4": 83,
    "A5": 83,
    "A6": 83
}

for archetype_id, count in archetype_counts.items():

    generated_customers = customer_generator.generate_customers(
        archetype_id=archetype_id,
        count=count
    )

    customers.extend(generated_customers)


print("\nTotal Customers Generated:", len(customers))


# =========================================================
# DISPLAY GENERATED CUSTOMERS
# =========================================================

for customer in customers:

    print(
        customer["customer_id"],
        customer["archetype_id"],
        customer["archetype_name"]
    )


# =========================================================
# FINANCIAL PROFILE GENERATOR
# =========================================================

financial_generator = FinancialProfileGenerator(
    parameter_path="config/archetype_parameters.json",
    seed=42
)


# =========================================================
# TRANSACTION GENERATOR
# =========================================================

transaction_generator = TransactionGenerator(
    seed=42,
    opening_balance=5000,
    use_hawkes=True,
    account_type="OVERDRAFT"
)


# =========================================================
# STORE ALL GENERATED DATA
# =========================================================

all_customers = []
all_profiles = []
all_account_data = []

# Store validation results for the final report
validation_results = []


# =========================================================
# GENERATE FINANCIAL DATA
# =========================================================

for customer in customers:

    # -----------------------------------------------------
    # GENERATE FINANCIAL PROFILE
    # -----------------------------------------------------

    profile = financial_generator.generate_profile(
        customer
    )

    # -----------------------------------------------------
    # GENERATE TRANSACTIONS
    # -----------------------------------------------------

    account_data = (
        transaction_generator.generate_transactions(
            customer=customer,
            financial_profile=profile,
            start_date="2026-01-01",
            months=6
        )
    )

    # -----------------------------------------------------
    # STORE GENERATED DATA
    # -----------------------------------------------------

    all_customers.append(customer)
    all_profiles.append(profile)
    all_account_data.append(account_data)

    # =====================================================
    # CUSTOMER
    # =====================================================

    print("\n" + "=" * 70)
    print("CUSTOMER")
    print("=" * 70)

    print(customer)

    # =====================================================
    # FINANCIAL PROFILE
    # =====================================================

    print("\n" + "=" * 70)
    print("FINANCIAL PROFILE")
    print("=" * 70)

    print(profile)

    # =====================================================
    # ACCOUNT DETAILS
    # =====================================================

    print("\n" + "=" * 70)
    print("ACCOUNT DETAILS")
    print("=" * 70)

    print("Account Type:", account_data["account_type"])
    print("Overdraft Allowed:", account_data["allow_overdraft"])
    print("Overdraft Limit:", account_data["overdraft_limit"])

    print(
        "Opening Balance:",
        f"{account_data['opening_balance']:.2f}"
    )

    # =====================================================
    # TRANSACTIONS
    # =====================================================

    print("\n" + "=" * 70)
    print("TRANSACTIONS")
    print("=" * 70)

    for transaction in account_data["transactions"]:
        print(transaction)

    # =====================================================
    # CLOSING BALANCE
    # =====================================================

    print("\nClosing Balance:", end=" ")

    print(
        f"{account_data['closing_balance']:.2f}"
    )

    # =====================================================
    # BALANCE VALIDATION
    # =====================================================

    balance_validation = (
        transaction_generator.validate_balance(
            account_data
        )
    )

    print("\nBALANCE VALIDATION")

    print(
        "Balance Validation:",
        balance_validation
    )

    # =====================================================
    # ACCOUNT POLICY VALIDATION
    # =====================================================

    account_validation = (
        transaction_generator.validate_account_policy(
            account_data
        )
    )

    print("\nACCOUNT POLICY VALIDATION")

    print("Account Type:", account_data["account_type"])

    print(
        "Policy Valid:",
        account_validation["is_valid"]
    )

    print(
        "Negative Balance Count:",
        account_validation["negative_transaction_count"]
    )

    print(
        "Overdraft Limit Exceeded:",
        account_validation["overdraft_exceeded_count"]
    )

    # =====================================================
    # DATA QUALITY VALIDATION
    # =====================================================

    amount_validation = (
        transaction_generator.validate_transaction_amounts(
            account_data
        )
    )

    duplicate_validation = (
        transaction_generator.validate_duplicate_transactions(
            account_data
        )
    )

    timestamp_validation = (
        transaction_generator.validate_timestamps(
            account_data
        )
    )

    field_validation = (
        transaction_generator.validate_transaction_fields(
            account_data
        )
    )

    print("\nDATA QUALITY VALIDATION")

    print(
        "Amount Validation:",
        amount_validation["is_valid"],
        "| Invalid:",
        amount_validation["invalid_count"]
    )

    print(
        "Duplicate Validation:",
        duplicate_validation["is_valid"],
        "| Duplicates:",
        duplicate_validation["duplicate_count"]
    )

    print(
        "Timestamp Validation:",
        timestamp_validation["is_valid"],
        "| Invalid:",
        timestamp_validation["invalid_timestamp_count"]
    )

    print(
        "Required Fields Validation:",
        field_validation["is_valid"],
        "| Invalid:",
        field_validation["invalid_transaction_count"]
    )

    # =====================================================
    # STORE VALIDATION RESULTS
    # =====================================================

    validation_results.append({
        "balance": balance_validation,
        "account_policy": account_validation,
        "amount": amount_validation,
        "duplicates": duplicate_validation,
        "timestamps": timestamp_validation,
        "required_fields": field_validation
    })


# =========================================================
# EXPORT ALL FINANCIAL DATA
# =========================================================

export_financial_data(
    all_customers,
    all_profiles,
    all_account_data
)

export_rebit_xml(all_account_data)


# =========================================================
# GENERATE DATA QUALITY REPORT
# =========================================================

generate_data_quality_report(
    all_account_data,
    validation_results
)


# =========================================================
# FINAL SUMMARY
# =========================================================

print("\n" + "=" * 70)
print("GENERATION SUMMARY")
print("=" * 70)

print("Total Customers:", len(all_customers))
print("Total Profiles:", len(all_profiles))
print("Total Accounts:", len(all_account_data))

print("\nSynthetic financial data generation completed!")
