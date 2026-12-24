
import pandas as pd

from pathlib import Path


class LoanOutcomeGenerator:

    def generate_loan_outcomes(
        self,
        loan_applications,
        repayments
    ):

        outcomes = []

        repayment_df = pd.DataFrame(repayments)

        for loan in loan_applications:

            loan_id = loan["loan_id"]
            customer_id = loan["customer_id"]

            if loan["loan_status"] == "REJECTED":

                outcomes.append({
                    "loan_id": loan_id,
                    "customer_id": customer_id,
                    "loan_status": "REJECTED",
                    "total_instalments": 0,
                    "due_instalments": 0,
                    "paid_instalments": 0,
                    "delayed_instalments": 0,
                    "partial_instalments": 0,
                    "missed_instalments": 0,
                    "overdue_instalments": 0,
                    "total_due": 0.0,
                    "total_paid": 0.0,
                    "outstanding_amount": 0.0,
                    "loan_outcome": "NOT_APPLICABLE"
                })

                continue

            loan_repayments = repayment_df[
                repayment_df["loan_id"] == loan_id
            ].copy()

            total_instalments = len(loan_repayments)

            observed = loan_repayments[
                loan_repayments["repayment_status"] != "NOT_DUE"
            ]

            due_instalments = len(observed)

            paid_count = (
                observed["repayment_status"] == "PAID"
            ).sum()

            delayed_count = (
                observed["repayment_status"] == "DELAYED"
            ).sum()

            partial_count = (
                observed["repayment_status"] == "PARTIAL"
            ).sum()

            missed_count = (
                observed["repayment_status"] == "MISSED"
            ).sum()

            overdue_count = (
                observed["repayment_status"] == "OVERDUE"
            ).sum()

            total_due = observed["due_amount"].sum()

            total_paid = observed["paid_amount"].sum()

            outstanding = max(
                0.0,
                total_due - total_paid
            )

            if missed_count > 0:
                outcome = "MISSED_PAYMENT"

            elif overdue_count > 0:
                outcome = "OVERDUE"

            elif partial_count > 0:
                outcome = "PARTIAL_PAYMENT"

            elif delayed_count > 0:
                outcome = "DELAYED_PAYMENT"

            elif due_instalments > 0:
                outcome = "ON_TIME"

            else:
                outcome = "NO_PAYMENT_DUE"

            outcomes.append({

                "loan_id": loan_id,
                "customer_id": customer_id,
                "loan_status": "APPROVED",
                "total_instalments": total_instalments,
                "due_instalments": due_instalments,
                "paid_instalments": int(paid_count),
                "delayed_instalments": int(delayed_count),
                "partial_instalments": int(partial_count),
                "missed_instalments": int(missed_count),
                "overdue_instalments": int(overdue_count),
                "total_due": round(total_due, 2),
                "total_paid": round(total_paid, 2),
                "outstanding_amount": round(outstanding, 2),
                "loan_outcome": outcome

            })

        return outcomes

    def export_to_csv(
        self,
        outcomes,
        output_path="data/generated/loan_outcomes.csv"
    ):

        df = pd.DataFrame(outcomes)

        Path(output_path).parent.mkdir(
            parents=True,
            exist_ok=True
        )

        df.to_csv(output_path, index=False)

        print("\nLOAN OUTCOME GENERATION")
        print("=" * 45)

        print("Total Loans:", len(df))

        if not df.empty:

            print("\nOutcome Summary:")

            print(
                df["loan_outcome"].value_counts().to_string()
            )

            print(
                "\nTotal Outstanding Amount:",
                round(df["outstanding_amount"].sum(), 2)
            )

        print("\nSaved to:", output_path)
