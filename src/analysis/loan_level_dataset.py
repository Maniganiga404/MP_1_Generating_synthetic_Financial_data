
import os
import pandas as pd


def generate_loan_level_dataset():

    data_dir = "data/generated"

    # Load source datasets
    loans = pd.read_csv(
        os.path.join(data_dir, "loan_applications.csv")
    )

    customers = pd.read_csv(
        os.path.join(data_dir, "customer_level_dataset.csv")
    )

    outcomes = pd.read_csv(
        os.path.join(data_dir, "loan_outcomes.csv")
    )

    # Merge loan applications with customer information
    loan_data = loans.merge(
        customers,
        on="customer_id",
        how="left",
        validate="many_to_one"
    )

    # Merge loan outcomes
    loan_data = loan_data.merge(
        outcomes,
        on=["loan_id", "customer_id"],
        how="left",
        validate="one_to_one",
        suffixes=("", "_outcome")
    )

    # Validate loan IDs
    if loan_data["loan_id"].isna().any():
        raise ValueError("Missing loan IDs detected.")

    if loan_data["loan_id"].duplicated().any():
        raise ValueError("Duplicate loan records detected.")

    # Validate customer information
    if loan_data["annual_income"].isna().any():
        raise ValueError("Missing customer financial information.")

    # Validate outcome information
    if loan_data["loan_outcome"].isna().any():
        raise ValueError("Missing loan outcome information.")

    # Export dataset
    output_path = os.path.join(
        data_dir,
        "loan_level_dataset.csv"
    )

    loan_data.to_csv(output_path, index=False)

    print("\nLOAN-LEVEL DATASET GENERATED")
    print("=" * 55)

    print("Total loan applications:", len(loan_data))
    print("Total columns:", len(loan_data.columns))
    print("Unique loans:", loan_data["loan_id"].nunique())
    print("Unique customers:", loan_data["customer_id"].nunique())
    print("Missing values:", loan_data.isna().sum().sum())

    print("\nLoan status distribution:")
    print(loan_data["loan_status"].value_counts())

    print("\nLoan outcome distribution:")
    print(loan_data["loan_outcome"].value_counts())

    print("\nSample records:")
    print(
        loan_data[
            ["loan_id", "customer_id", "loan_type",
             "loan_amount", "loan_status", "loan_outcome"]
        ].head(5).to_string(index=False)
    )

    print("\nSaved to:", output_path)


if __name__ == "__main__":
    generate_loan_level_dataset()
