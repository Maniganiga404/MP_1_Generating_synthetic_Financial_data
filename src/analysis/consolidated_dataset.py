
import os
import pandas as pd


def generate_customer_dataset():
    """
    Generate one consolidated customer-level dataset.

    Combines:
    1. Customer information
    2. Financial profile
    3. Account summary

    One row represents one customer.
    """

    data_dir = "data/generated"

    customers = pd.read_csv(
        os.path.join(data_dir, "customers.csv")
    )

    financial_profiles = pd.read_csv(
        os.path.join(data_dir, "financial_profiles.csv")
    )

    account_summary = pd.read_csv(
        os.path.join(data_dir, "account_summary.csv")
    )

    # Merge customer information with financial profiles
    customer_data = customers.merge(
        financial_profiles,
        on=["customer_id", "archetype_id"],
        how="left",
        validate="one_to_one"
    )

    # Merge account information
    customer_data = customer_data.merge(
        account_summary,
        on="customer_id",
        how="left",
        validate="one_to_one"
    )

    # Customers without business income have zero net business income
    customer_data["net_business_income"] = (
        customer_data["net_business_income"].fillna(0.0)
    )
    
    # Check for missing customer IDs
    if customer_data["customer_id"].isna().any():
        raise ValueError("Missing customer IDs detected.")

    # Check customer uniqueness
    if customer_data["customer_id"].duplicated().any():
        raise ValueError("Duplicate customers detected.")

    # Export consolidated dataset
    output_path = os.path.join(
        data_dir,
        "customer_level_dataset.csv"
    )

    customer_data.to_csv(output_path, index=False)

    print("\nCUSTOMER-LEVEL DATASET GENERATED")
    print("=" * 55)

    print("Total customers:", len(customer_data))
    print("Total columns:", len(customer_data.columns))
    print("Duplicate customers:", customer_data["customer_id"].duplicated().sum())
    print("Missing values:", customer_data.isna().sum().sum())

    print("\nColumns:")
    print(list(customer_data.columns))

    print("\nSample records:")
    print(customer_data.head(3).to_string(index=False))

    print("\nSaved to:", output_path)


if __name__ == "__main__":
    generate_customer_dataset()
