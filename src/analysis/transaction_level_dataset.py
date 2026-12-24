
import os
import pandas as pd


def generate_transaction_level_dataset():
    data_dir = "data/generated"

    transactions = pd.read_csv(
        os.path.join(data_dir, "transactions.csv")
    )

    customers = pd.read_csv(
        os.path.join(data_dir, "customer_level_dataset.csv")
    )

    # Add customer-level information to every transaction.
    transaction_data = transactions.merge(
        customers,
        on="customer_id",
        how="left",
        validate="many_to_one"
    )

    # Validate customer relationships.
    if transaction_data["customer_id"].isna().any():
        raise ValueError("Missing customer IDs detected.")

    if transaction_data["annual_income"].isna().any():
        raise ValueError("Customer information missing for transactions.")

    if len(transaction_data) != len(transactions):
        raise ValueError("Transaction count changed after merging.")

    if transaction_data.duplicated(
        subset=["customer_id", "timestamp", "transaction_type",
                "amount", "category"]
    ).any():
        print("Warning: Potential duplicate transactions detected.")

    # Export the consolidated dataset.
    output_path = os.path.join(
        data_dir, "transaction_level_dataset.csv"
    )

    transaction_data.to_csv(output_path, index=False)

    print("\nTRANSACTION-LEVEL DATASET GENERATED")
    print("=" * 55)
    print("Total transactions:", len(transaction_data))
    print("Total columns:", len(transaction_data.columns))
    print("Unique customers:", transaction_data["customer_id"].nunique())
    print("Missing values:", transaction_data.isna().sum().sum())
    print("Duplicate transaction rows:",
          transaction_data.duplicated().sum())

    print("\nTransaction status distribution:")
    print(transaction_data["status"].value_counts())

    print("\nSample records:")
    print(
        transaction_data[
            ["customer_id", "timestamp", "transaction_type",
             "category", "amount", "status", "annual_income"]
        ].head(5).to_string(index=False)
    )

    print("\nSaved to:", output_path)


if __name__ == "__main__":
    generate_transaction_level_dataset()
