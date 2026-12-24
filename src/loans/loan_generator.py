
import json
import random
import pandas as pd

from pathlib import Path
from datetime import datetime, timedelta


class LoanGenerator:

    def __init__(
        self,
        config_path="config/loan_parameters.json",
        seed=42
    ):
        self.random = random.Random(seed)

        with open(config_path, "r") as file:
            self.config = json.load(file)

        self.application_settings = self.config[
            "application_settings"
        ]

        self.loan_types = self.config["loan_types"]

        self.loan_counter = 1

    def generate_loan_applications(self, customers):

        loan_applications = []

        for customer in customers:

            customer_id = customer["customer_id"]

            min_apps = self.application_settings[
                "min_applications_per_customer"
            ]

            max_apps = self.application_settings[
                "max_applications_per_customer"
            ]

            application_count = self.random.randint(
                min_apps,
                max_apps
            )

            for _ in range(application_count):

                loan_type = self.random.choice(
                    list(self.loan_types.keys())
                )

                loan_parameters = self.loan_types[loan_type]

                loan_amount = round(
                    self.random.uniform(
                        loan_parameters["min_amount"],
                        loan_parameters["max_amount"]
                    ),
                    2
                )

                tenure = self.random.randint(
                    loan_parameters["min_tenure_months"],
                    loan_parameters["max_tenure_months"]
                )

                interest_rate = round(
                    self.random.uniform(
                        loan_parameters["min_interest_rate"],
                        loan_parameters["max_interest_rate"]
                    ),
                    2
                )

                approval_probability = self.application_settings[
                    "approval_probability"
                ]

                approved = (
                    self.random.random() < approval_probability
                )

                application_date = datetime(2026, 1, 1) + timedelta(
                    days=self.random.randint(0, 180)
                )

                disbursement_date = None

                if approved:
                    disbursement_date = application_date + timedelta(
                    days=self.random.randint(1, 10)
                    )

                loan_id = f"L{self.loan_counter:06d}"

                self.loan_counter += 1

                loan_applications.append({

                    "loan_id": loan_id,
                    "customer_id": customer_id,
                    "application_date": application_date.strftime(
                        "%Y-%m-%d"
                    ),
                    "disbursement_date": (
                        disbursement_date.strftime("%Y-%m-%d")
                        if disbursement_date else None
                    ),
                    "loan_type": loan_type,
                    "loan_amount": loan_amount,
                    "interest_rate": interest_rate,
                    "loan_tenure_months": tenure,
                    "loan_approved": approved,
                    "loan_status": (
                        "APPROVED" if approved else "REJECTED"
                    )

                })

        return loan_applications

    def export_to_csv(
        self,
        loan_applications,
        output_path="data/generated/loan_applications.csv"
    ):

        df = pd.DataFrame(loan_applications)

        Path(output_path).parent.mkdir(
            parents=True,
            exist_ok=True
        )

        df.to_csv(output_path, index=False)

        print("\nLOAN APPLICATION GENERATION")
        print("=" * 45)

        print("Total Applications:", len(df))

        if not df.empty:
            print(
                "Approved:",
                (df["loan_status"] == "APPROVED").sum()
            )

            print(
                "Rejected:",
                (df["loan_status"] == "REJECTED").sum()
            )

            print(
                "Unique Customers:",
                df["customer_id"].nunique()
            )

        print("\nSaved to:", output_path)
