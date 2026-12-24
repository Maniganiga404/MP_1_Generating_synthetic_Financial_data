
import json
import random
import pandas as pd

from pathlib import Path
from datetime import datetime, timedelta
import calendar


class RepaymentGenerator:

    def __init__(
        self,
        config_path="config/loan_parameters.json",
        seed=42
    ):
        self.random = random.Random(seed)

        with open(config_path, "r") as file:
            self.config = json.load(file)

        self.repayment_settings = self.config["repayment_settings"]
        self.payment_behavior = self.config["payment_behavior"]

        self.observation_end = datetime.strptime(
            self.repayment_settings["observation_end_date"],
            "%Y-%m-%d"
        )

    # Add months while handling month-end dates
    def add_months(self, date, months):

        month_index = date.month - 1 + months

        year = date.year + month_index // 12
        month = month_index % 12 + 1

        day = min(
            date.day,
            calendar.monthrange(year, month)[1]
        )

        return date.replace(
            year=year,
            month=month,
            day=day
        )

    # Calculate monthly EMI
    def calculate_emi(
        self,
        principal,
        annual_interest_rate,
        tenure
    ):

        monthly_rate = annual_interest_rate / 12 / 100

        if monthly_rate == 0:
            emi = principal / tenure
        else:
            factor = (1 + monthly_rate) ** tenure

            emi = (
                principal * monthly_rate * factor
                / (factor - 1)
            )

        return round(emi, 2)

    # Select a simulated repayment behaviour
    def choose_payment_behavior(self):

        probabilities = [
            self.payment_behavior["on_time_probability"],
            self.payment_behavior["delayed_probability"],
            self.payment_behavior["partial_probability"],
            self.payment_behavior["missed_probability"]
        ]

        return self.random.choices(
            ["PAID", "DELAYED", "PARTIAL", "MISSED"],
            weights=probabilities,
            k=1
        )[0]

    def generate_repayments(self, loan_applications):

        repayments = []

        approved_loans = [
            loan for loan in loan_applications
            if loan["loan_status"] == "APPROVED"
        ]

        for loan in approved_loans:

            loan_id = loan["loan_id"]
            customer_id = loan["customer_id"]

            principal = float(loan["loan_amount"])
            interest_rate = float(loan["interest_rate"])
            tenure = int(loan["loan_tenure_months"])

            disbursement_date = datetime.strptime(
                loan["disbursement_date"],
                "%Y-%m-%d"
            )

            emi = self.calculate_emi(
                principal,
                interest_rate,
                tenure
            )

            first_due_date = disbursement_date + timedelta(
                days=self.repayment_settings[
                    "first_instalment_days_after_disbursement"
                ]
            )

            for instalment_number in range(1, tenure + 1):

                due_date = self.add_months(
                    first_due_date,
                    instalment_number - 1
                )

                paid_amount = 0.0
                payment_date = None
                days_past_due = None

                # Future instalments are not yet due
                if due_date > self.observation_end:

                    status = "NOT_DUE"

                else:

                    behavior = self.choose_payment_behavior()

                    if behavior == "PAID":

                        paid_amount = emi
                        payment_date = due_date
                        days_past_due = 0
                        status = "PAID"

                    elif behavior == "DELAYED":

                        delay = self.random.randint(
                            1,
                            self.payment_behavior["max_delay_days"]
                        )

                        simulated_payment_date = (
                            due_date + timedelta(days=delay)
                        )

                        if simulated_payment_date <= self.observation_end:

                            paid_amount = emi
                            payment_date = simulated_payment_date
                            days_past_due = delay
                            status = "DELAYED"

                        else:
                            status = "OVERDUE"
                            days_past_due = (
                                self.observation_end - due_date
                            ).days

                    elif behavior == "PARTIAL":

                        ratio = self.random.uniform(
                            self.payment_behavior[
                                "partial_payment_min_ratio"
                            ],
                            self.payment_behavior[
                                "partial_payment_max_ratio"
                            ]
                        )

                        delay = self.random.randint(
                            0,
                            self.payment_behavior["max_delay_days"]
                        )

                        simulated_payment_date = (
                            due_date + timedelta(days=delay)
                        )

                        if simulated_payment_date <= self.observation_end:

                            paid_amount = round(emi * ratio, 2)
                            payment_date = simulated_payment_date
                            days_past_due = delay
                            status = "PARTIAL"

                        else:
                            status = "OVERDUE"
                            days_past_due = (
                                self.observation_end - due_date
                            ).days

                    else:

                        grace_days = self.repayment_settings[
                            "missed_payment_grace_days"
                        ]

                        if (
                            due_date + timedelta(days=grace_days)
                            <= self.observation_end
                        ):
                            status = "MISSED"
                        else:
                            status = "OVERDUE"

                        days_past_due = (
                            self.observation_end - due_date
                        ).days

                repayments.append({

                    "loan_id": loan_id,
                    "customer_id": customer_id,
                    "instalment_number": instalment_number,
                    "due_date": due_date.strftime("%Y-%m-%d"),
                    "due_amount": emi,
                    "paid_amount": round(paid_amount, 2),
                    "payment_date": (
                        payment_date.strftime("%Y-%m-%d")
                        if payment_date else None
                    ),
                    "days_past_due": days_past_due,
                    "repayment_status": status

                })

        return repayments

    def export_to_csv(
        self,
        repayments,
        output_path="data/generated/repayment_history.csv"
    ):

        df = pd.DataFrame(repayments)

        Path(output_path).parent.mkdir(
            parents=True,
            exist_ok=True
        )

        df.to_csv(output_path, index=False)

        print("\nREPAYMENT GENERATION")
        print("=" * 45)

        print("Total Instalments:", len(df))

        if not df.empty:

            print("\nRepayment Status Summary:")

            print(
                df["repayment_status"].value_counts().to_string()
            )

            print(
                "\nUnique Loans:",
                df["loan_id"].nunique()
            )

        print("\nSaved to:", output_path)
