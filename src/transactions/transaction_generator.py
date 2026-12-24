import random
import json
from pathlib import Path
from datetime import datetime, timedelta

from src.temporal.hawkes_generator import HawkesGenerator

#Transactions Generator
class TransactionGenerator:

    def __init__(

        self,
        seed=42,
        opening_balance=5000,
        use_hawkes=True,
        account_type=None,
        account_settings_path="config/account_settings.json"
    ):
        self.random = random.Random(seed)
        self.opening_balance = opening_balance
        self.use_hawkes = use_hawkes

        # Load account settings
        settings_path = Path(account_settings_path)

        with open(settings_path, "r", encoding="utf-8") as file:
            self.account_settings = json.load(file)

        # Select account type
        if account_type is None:
            account_type = self.account_settings[
                "default_account_type"
            ]

        account_types = self.account_settings["account_types"]

        if account_type not in account_types:
            raise ValueError(
                f"Unsupported account type: {account_type}"
            )

        self.account_type = account_type

        selected_account = account_types[account_type]

        self.allow_overdraft = selected_account[
            "allow_overdraft"
        ]

        self.overdraft_limit = selected_account[
            "overdraft_limit"
        ]

    def generate_transactions(
        self,
        customer,
        financial_profile,
        start_date,
        months=1
    ):
        all_transactions = []

        start_date = datetime.strptime(
            start_date,
            "%Y-%m-%d"
        )

        monthly_income = financial_profile["monthly_income"]
        expenses = financial_profile["essential_expenses"]
        debt = financial_profile["debt_burden"]
        discretionary = financial_profile["discretionary_spending"]
        investment = financial_profile["investment"]

        #new added
        business_expenses = financial_profile.get(
            "business_expenses",
            0.0
        )

        work_related_expenses = financial_profile.get(
            "work_related_expenses",
            0.0
        )

        # Generate transactions month by month
        for month_index in range(months):

            month_start = self._add_months(
                start_date,
                month_index
            )

            monthly_transactions = self._generate_month(
                customer=customer,
                monthly_income=monthly_income,
                expenses=expenses,
                debt=debt,
                discretionary=discretionary,
                investment=investment,
                business_expenses=business_expenses,
                work_related_expenses=work_related_expenses,
                month_start=month_start
            )

            all_transactions.extend(
                monthly_transactions
            )

        # Sort all transactions chronologically
        all_transactions.sort(
            key=lambda x: x["timestamp"]
        )

        # Calculate running balance
        self._add_running_balance(
            all_transactions
        )

        # ---------------------------------------------------------
        # ACCOUNT-LEVEL OPENING AND CLOSING BALANCE
        # ---------------------------------------------------------

        # Balance before the first transaction
        opening_balance = self.opening_balance

        # Balance after the final transaction
        if all_transactions:
            closing_balance = all_transactions[-1]["balance"]
        else:
            closing_balance = opening_balance

        return {
            "customer_id": customer["customer_id"],
            "account_type": self.account_type,
            "allow_overdraft": self.allow_overdraft,
            "overdraft_limit": self.overdraft_limit,

            "opening_balance": round(
                opening_balance,
                2
            ),

            "transactions": all_transactions,

            "closing_balance": round(
                closing_balance,
                2
            )
        }

    # =========================================================
    # GENERATE ONE MONTH
    # =========================================================

    def _generate_month(
        self,
        customer,
        monthly_income,
        expenses,
        debt,
        discretionary,
        investment,
        business_expenses,
        work_related_expenses,
        month_start
    ):
        transactions = []


        # =====================================================
        # INCOME GENERATION
        # =====================================================

        income_type = customer["primary_income_type"]
        income_regularity = customer["income_regularity"]
        income_frequency = customer["income_frequency"]

        # -----------------------------------------------------
        # REGULAR MONTHLY SALARY (A1 and A2)
        # -----------------------------------------------------

        if (
            income_type == "SALARY"
            and income_regularity == "REGULAR"
            and income_frequency == "MONTHLY"
        ):

            salary_day = self.random.randint(1, 5)

            salary_date = (
                month_start
                + timedelta(days=salary_day - 1)
                + timedelta(
                    hours=self.random.randint(8, 11),
                    minutes=self.random.randint(0, 59)
                )
            )

            transactions.append(
                self._create_transaction(
                    customer=customer,
                    transaction_date=salary_date,
                    transaction_type="SALARY",
                    category="INCOME",
                    credit_debit="CREDIT",
                    amount=monthly_income,
                    description="Monthly salary"
                )
            )

        # -----------------------------------------------------
        # IRREGULAR BUSINESS RECEIPTS (A3)
        # -----------------------------------------------------

        elif (
            income_type == "BUSINESS_RECEIPT"
            and income_regularity == "VARIABLE"
            and income_frequency == "IRREGULAR"
        ):

            receipt_count = self.random.randint(4, 8)

            receipt_dates = sorted(
                self.random.sample(
                    range(1, 29),
                    receipt_count
                )
            )

            receipt_amounts = self._split_amount(
                monthly_income,
                receipt_count
            )

            for index in range(receipt_count):

                receipt_date = (
                    month_start
                    + timedelta(days=receipt_dates[index] - 1)
                    + timedelta(
                        hours=self.random.randint(9, 20),
                        minutes=self.random.randint(0, 59)
                    )
                )

                transactions.append(
                    self._create_transaction(
                        customer=customer,
                        transaction_date=receipt_date,
                        transaction_type="BUSINESS_RECEIPT",
                        category="BUSINESS_INCOME",
                        credit_debit="CREDIT",
                        amount=receipt_amounts[index],
                        description="Business payment received"
                    )
                )

        # -----------------------------------------------------
        # IRREGULAR GIG / FREELANCE INCOME (A6)
        # -----------------------------------------------------

        elif (
            income_type == "GIG_INCOME"
            and income_regularity == "VARIABLE"
            and income_frequency == "IRREGULAR"
        ):

            gig_count = self.random.randint(8, 15)

            gig_dates = sorted(
                self.random.sample(
                    range(1, 29),
                    gig_count
                )
            )

            gig_amounts = self._split_amount_exact(
                monthly_income,
                gig_count
            )

            for index in range(gig_count):

                gig_date = (
                    month_start
                    + timedelta(days=gig_dates[index] - 1)
                    + timedelta(
                        hours=self.random.randint(9, 21),
                        minutes=self.random.randint(0, 59)
                    )
                )

                transactions.append(
                    self._create_transaction(
                        customer=customer,
                        transaction_date=gig_date,
                        transaction_type="GIG_INCOME",
                        category="GIG_INCOME",
                        credit_debit="CREDIT",
                        amount=gig_amounts[index],
                        description="Gig or freelance payment received"
                    )
                )

        else:
            raise ValueError(
                f"Unsupported income configuration: "
                f"{income_type}, {income_regularity}, "
                f"{income_frequency}"
            )

        # =====================================================
        # RENT - RECURRING
        # =====================================================

        rent_day = self.random.randint(3, 7)

        rent_date = (
            month_start
            + timedelta(days=rent_day - 1)
            + timedelta(
                hours=self.random.randint(9, 20),
                minutes=self.random.randint(0, 59)
            )
        )

        transactions.append(
            self._create_transaction(
                customer=customer,
                transaction_date=rent_date,
                transaction_type="RENT",
                category="HOUSING",
                credit_debit="DEBIT",
                amount=expenses["housing"],
                description="Monthly rent"
            )
        )

        # =====================================================
        # UTILITIES - RECURRING
        # =====================================================

        utility_day = self.random.randint(7, 15)

        utility_date = (
            month_start
            + timedelta(days=utility_day - 1)
            + timedelta(
                hours=self.random.randint(9, 20),
                minutes=self.random.randint(0, 59)
            )
        )

        transactions.append(
            self._create_transaction(
                customer=customer,
                transaction_date=utility_date,
                transaction_type="UTILITIES",
                category="BILLS",
                credit_debit="DEBIT",
                amount=expenses["utilities"],
                description="Utility bill payment"
            )
        )

        # =====================================================
        # EMI - RECURRING
        # =====================================================

        if debt > 0:

            emi_day = self.random.randint(10, 20)

            emi_date = (
                month_start
                + timedelta(days=emi_day - 1)
                + timedelta(
                    hours=self.random.randint(9, 20),
                    minutes=self.random.randint(0, 59)
                )
            )

            transactions.append(
                self._create_transaction(
                    customer=customer,
                    transaction_date=emi_date,
                    transaction_type="EMI",
                    category="DEBT",
                    credit_debit="DEBIT",
                    amount=debt,
                    description="Loan EMI payment"
                )
            )

        # =====================================================
        # INVESTMENT - RECURRING
        # =====================================================

        if investment > 0:

            investment_day = self.random.randint(5, 15)

            investment_date = (
                month_start
                + timedelta(days=investment_day - 1)
                + timedelta(
                    hours=self.random.randint(9, 20),
                    minutes=self.random.randint(0, 59)
                )
            )

            transactions.append(
                self._create_transaction(
                    customer=customer,
                    transaction_date=investment_date,
                    transaction_type="INVESTMENT",
                    category="INVESTMENT",
                    credit_debit="DEBIT",
                    amount=investment,
                    description="Monthly investment"
                )
            )

        # =====================================================
        # VARIABLE EXPENSES
        # HAWKES CONTROLS THEIR TIMING
        # =====================================================

        variable_transactions = []

        # -----------------------------------------------------
        # GROCERIES
        # -----------------------------------------------------

        food_count = self.random.randint(8, 15)

        food_amounts = self._split_amount(
            expenses["food"],
            food_count
        )

        for amount in food_amounts:

            variable_transactions.append(
                self._create_template(
                    transaction_type="GROCERIES",
                    category="FOOD",
                    credit_debit="DEBIT",
                    amount=amount,
                    description="Grocery purchase"
                )
            )

        # -----------------------------------------------------
        # TRANSPORT
        # -----------------------------------------------------

        transport_count = self.random.randint(8, 20)

        transport_amounts = self._split_amount(
            expenses["transport"],
            transport_count
        )

        for amount in transport_amounts:

            variable_transactions.append(
                self._create_template(
                    transaction_type="TRANSPORT",
                    category="TRANSPORT",
                    credit_debit="DEBIT",
                    amount=amount,
                    description="Transport expense"
                )
            )

        # -----------------------------------------------------
        # SHOPPING / DISCRETIONARY
        # -----------------------------------------------------

        if discretionary > 0:

            shopping_count = self.random.randint(2, 6)

            shopping_amounts = self._split_amount_exact(
                discretionary,
                shopping_count
            )

            for amount in shopping_amounts:

                if amount > 0:

                    variable_transactions.append(
                        self._create_template(
                            transaction_type="SHOPPING",
                            category="DISCRETIONARY",
                            credit_debit="DEBIT",
                            amount=amount,
                            description="Discretionary purchase"
                        )
                    )

        # -----------------------------------------------------
        # BUSINESS EXPENSES (A3 - SELF-EMPLOYED)
        # -----------------------------------------------------

        if business_expenses > 0:

            business_expense_count = self.random.randint(
                4,
                8
            )

            business_expense_amounts = self._split_amount_exact(
                business_expenses,
                business_expense_count
            )

            business_expense_types = [
                (
                    "SUPPLIER_PAYMENT",
                    "Payment to business supplier"
                ),
                (
                    "INVENTORY_PURCHASE",
                    "Purchase of business inventory"
                ),
                (
                    "OPERATING_EXPENSE",
                    "Business operating expense"
                ),
                (
                    "EQUIPMENT_EXPENSE",
                    "Business equipment expense"
                )
            ]

            for amount in business_expense_amounts:

                expense_type, description = self.random.choice(
                    business_expense_types
                )

                variable_transactions.append(
                    self._create_template(
                        transaction_type=expense_type,
                        category="BUSINESS_EXPENSE",
                        credit_debit="DEBIT",
                        amount=amount,
                        description=description
                    )
                )

        # -----------------------------------------------------
        # WORK-RELATED EXPENSES (A6 - GIG / FREELANCE)
        # -----------------------------------------------------

        if work_related_expenses > 0:

            work_expense_count = self.random.randint(4, 8)

            work_expense_amounts = self._split_amount_exact(
                work_related_expenses,
                work_expense_count
            )

            work_expense_types = [
                (
                    "FUEL_EXPENSE",
                    "WORK_EXPENSE",
                    "Fuel expense for gig work"
                ),
                (
                    "MOBILE_INTERNET",
                    "WORK_EXPENSE",
                    "Mobile and internet expense"
                ),
                (
                    "VEHICLE_MAINTENANCE",
                    "WORK_EXPENSE",
                    "Vehicle maintenance for work"
                ),
                (
                    "PLATFORM_FEE",
                    "WORK_EXPENSE",
                    "Gig platform service fee"
                ),
                (
                    "WORK_EQUIPMENT",
                    "WORK_EXPENSE",
                    "Work equipment expense"
                )
            ]

            for amount in work_expense_amounts:

                expense_type, category, description = (
                    self.random.choice(work_expense_types)
                )

                variable_transactions.append(
                    self._create_template(
                        transaction_type=expense_type,
                        category=category,
                        credit_debit="DEBIT",
                        amount=amount,
                        description=description
                    )
                )

        # Shuffle variable transactions
        self.random.shuffle(
            variable_transactions
        )

        # Generate Hawkes timestamps
        timestamps = self._generate_hawkes_timestamps(
            month_start=month_start,
            number_of_transactions=len(
                variable_transactions
            )
        )

        # Assign timestamps to variable transactions
        for template, timestamp in zip(
            variable_transactions,
            timestamps
        ):

            transactions.append(
                self._create_transaction(
                    customer=customer,
                    transaction_date=timestamp,
                    transaction_type=template[
                        "transaction_type"
                    ],
                    category=template[
                        "category"
                    ],
                    credit_debit=template[
                        "credit_debit"
                    ],
                    amount=template[
                        "amount"
                    ],
                    description=template[
                        "description"
                    ]
                )
            )

        return transactions

    # =========================================================
    # TRANSACTION TEMPLATE
    # =========================================================

    def _create_template(
        self,
        transaction_type,
        category,
        credit_debit,
        amount,
        description
    ):
        return {
            "transaction_type": transaction_type,
            "category": category,
            "credit_debit": credit_debit,
            "amount": amount,
            "description": description
        }

    # =========================================================
    # HAWKES TIMESTAMPS
    # =========================================================

    def _generate_hawkes_timestamps(
        self,
        month_start,
        number_of_transactions
    ):
        if number_of_transactions == 0:
            return []

        if self.use_hawkes:

            hawkes = HawkesGenerator(
                baseline_rate=0.5,
                alpha=0.8,
                beta=1.5,
                seed=self.random.randint(
                    1,
                    1000000
                )
            )

            events = hawkes.generate_events(
                duration_days=30,
                max_events=100
            )

            # If Hawkes generates fewer events,
            # generate additional random timestamps.
            if len(events) < number_of_transactions:

                extra_events = (
                    self._generate_random_event_times(
                        number_of_transactions
                        - len(events)
                    )
                )

                events.extend(
                    extra_events
                )

        else:

            events = (
                self._generate_random_event_times(
                    number_of_transactions
                )
            )

        events = events[
            :number_of_transactions
        ]

        timestamps = []

        for event_time in events:

            timestamp = (
                month_start
                + timedelta(days=event_time)
            )

            timestamps.append(
                timestamp
            )

        timestamps.sort()

        return timestamps

    # =========================================================
    # RANDOM EVENT TIMES
    # =========================================================

    def _generate_random_event_times(
        self,
        count
    ):
        return [
            self.random.uniform(
                0,
                29
            )
            for _ in range(count)
        ]
    # =====================================================
    # GENERATE PAYMENT MODE
    # =====================================================

    def _get_payment_mode(self, transaction_type):

        payment_modes = {

            "SALARY": ["NEFT", "IMPS"],

            "BUSINESS_RECEIPT": [
                "UPI", "NEFT", "IMPS", "RTGS"
            ],

            "GIG_INCOME": [
                "UPI", "NEFT", "IMPS"
            ],

            "RENT": ["UPI", "NEFT", "NACH"],

            "UTILITIES": ["UPI", "NACH", "CARD"],

            "EMI": ["NACH", "UPI"],

            "INVESTMENT": ["UPI", "NACH"],

            "GROCERIES": ["UPI", "CARD", "CASH"],

            "TRANSPORT": ["UPI", "CASH"],

            "SHOPPING": ["UPI", "CARD"],

            "SUPPLIER_PAYMENT": [
                "UPI", "NEFT", "IMPS"
            ],

            "INVENTORY_PURCHASE": [
                "UPI", "NEFT", "IMPS"
            ],

            "OPERATING_EXPENSE": [
                "UPI", "CARD", "CASH"
            ],

            "EQUIPMENT_EXPENSE": [
                "NEFT", "UPI", "IMPS"
            ]
        }

        modes = payment_modes.get(
            transaction_type,
            ["UPI", "NEFT"]
        )

        return self.random.choice(modes)


    # =====================================================
    # GENERATE MERCHANT / COUNTERPARTY
    # =====================================================

    def _get_counterparty(self, transaction_type):

        counterparties = {

            "SALARY": [
                "ABC Technologies",
                "Infosys",
                "Tech Solutions Pvt Ltd"
            ],

            "BUSINESS_RECEIPT": [
                "Customer A",
                "Customer B",
                "Business Client C"
            ],

            "GIG_INCOME": [
                "Freelance Client",
                "Delivery Platform",
                "Online Service Platform",
                "Gig Work Client",
                "Digital Marketplace"
            ],

            "RENT": [
                "Residential Landlord",
                "Property Owner"
            ],

            "UTILITIES": [
                "Electricity Board",
                "Water Supply Department",
                "Internet Service Provider"
            ],

            "EMI": [
                "Bank Loan Department",
                "Finance Company"
            ],

            "INVESTMENT": [
                "Mutual Fund",
                "Investment Platform"
            ],

            "GROCERIES": [
                "Reliance Fresh",
                "DMart",
                "Local Grocery Store"
            ],

            "TRANSPORT": [
                "Uber",
                "Ola",
                "Local Transport"
            ],

            "SHOPPING": [
                "Amazon",
                "Flipkart",
                "Retail Store"
            ],

            "SUPPLIER_PAYMENT": [
                "Business Supplier A",
                "Wholesale Supplier B"
            ],

            "INVENTORY_PURCHASE": [
                "Inventory Supplier A",
                "Wholesale Market"
            ],

            "OPERATING_EXPENSE": [
                "Office Service Provider",
                "Maintenance Provider"
            ],

            "EQUIPMENT_EXPENSE": [
                "Equipment Supplier",
                "Electronics Store"
            ]
        }

        names = counterparties.get(
            transaction_type,
            ["Other Merchant"]
        )

        return self.random.choice(names)

    # =====================================================
    # GENERATE TRANSACTION NARRATION
    # =====================================================

    def _get_narration(
        self,
        transaction_type,
        counterparty
    ):

        narrations = {
            "SALARY": [
                "Monthly salary credited",
                "Salary payment received",
                "Monthly payroll credit"
            ],

            "BUSINESS_RECEIPT": [
                f"Business payment received from {counterparty}",
                f"Customer payment from {counterparty}",
                f"Business income credited by {counterparty}"
            ],

            "GIG_INCOME": [
                f"Gig payment received from {counterparty}",
                f"Freelance income credited by {counterparty}",
                f"Service payment received from {counterparty}",
                f"Platform earnings credited by {counterparty}"
            ],

            "RENT": [
                "Monthly house rent payment",
                "Residential rent paid",
                "House rental payment"
            ],

            "UTILITIES": [
                "Utility bill payment",
                "Monthly utility charges",
                "Electricity or water bill payment"
            ],

            "EMI": [
                "Monthly loan installment",
                "Loan EMI payment",
                "Scheduled installment payment"
            ],

            "INVESTMENT": [
                "Monthly investment contribution",
                "Investment payment",
                "Savings investment transfer"
            ],

            "GROCERIES": [
                f"Grocery purchase at {counterparty}",
                f"Household grocery payment at {counterparty}"
            ],

            "TRANSPORT": [
                f"Transport payment to {counterparty}",
                f"Travel expense via {counterparty}"
            ],

            "SHOPPING": [
                f"Shopping payment at {counterparty}",
                f"Retail purchase at {counterparty}"
            ],

            "SUPPLIER_PAYMENT": [
                f"Supplier payment to {counterparty}",
                f"Business supplier settlement to {counterparty}"
            ],

            "INVENTORY_PURCHASE": [
                f"Inventory purchase from {counterparty}",
                f"Stock purchase payment to {counterparty}"
            ],

            "OPERATING_EXPENSE": [
                f"Business operating expense paid to {counterparty}",
                f"Operational payment to {counterparty}"
            ],

            "EQUIPMENT_EXPENSE": [
                f"Equipment purchase from {counterparty}",
                f"Business equipment payment to {counterparty}"
            ]
        }

        options = narrations.get(
            transaction_type,
            ["General financial transaction"]
        )

        return self.random.choice(options)



    # =====================================================
    # CREATE TRANSACTION
    # =====================================================

    def _create_transaction(
        self,
        customer,
        transaction_date,
        transaction_type,
        category,
        credit_debit,
        amount,
        description
    ):

        payment_mode = self._get_payment_mode(
            transaction_type
        )

        counterparty = self._get_counterparty(
            transaction_type
        )

        narration = self._get_narration(
            transaction_type,
            counterparty
        )

        return {
            "customer_id": customer["customer_id"],

            "timestamp": transaction_date.strftime(
                "%Y-%m-%d %H:%M:%S"
            ),

            "transaction_type": transaction_type,
            "category": category,
            "credit_debit": credit_debit,

            "amount": round(amount, 2),

            "payment_mode": payment_mode,

            "counterparty": counterparty,

            "description": description,

            "narration": narration
        }

    # =========================================================
    # SPLIT TOTAL AMOUNT
    # =========================================================

    def _split_amount(
        self,
        total_amount,
        number_of_transactions
    ):
        weights = [
            self.random.uniform(
                0.5,
                1.5
            )
            for _ in range(
                number_of_transactions
            )
        ]

        weight_sum = sum(
            weights
        )

        amounts = [
            total_amount
            * weight
            / weight_sum
            for weight in weights
        ]

        return amounts

     # =========================================================
    # SPLIT AMOUNT WITHOUT ROUNDING DIFFERENCES
    # =========================================================

    def _split_amount_exact(
        self,
        total_amount,
        number_of_transactions
    ):
        if number_of_transactions <= 0:
            return []

        # Convert the total into paise
        total_paise = int(
            round(total_amount * 100)
        )

        # Generate random weights
        weights = [
            self.random.uniform(0.5, 1.5)
            for _ in range(number_of_transactions)
        ]

        weight_sum = sum(weights)

        # Calculate each transaction's exact share in paise
        raw_shares = [
            total_paise * weight / weight_sum
            for weight in weights
        ]

        # Initially assign the whole-paise portions
        amounts_paise = [
            int(share)
            for share in raw_shares
        ]

        # Calculate remaining paise
        remaining_paise = (
            total_paise - sum(amounts_paise)
        )

        # Distribute remaining paise according to largest fractions
        fractions = [
            share - int(share)
            for share in raw_shares
        ]

        order = sorted(
            range(number_of_transactions),
            key=lambda i: fractions[i],
            reverse=True
        )

        for index in order[:remaining_paise]:
            amounts_paise[index] += 1

        # Convert paise back to rupees
        return [
            amount / 100
            for amount in amounts_paise
        ]

    def _add_running_balance(self, transactions):

        balance = self.opening_balance

        for transaction in transactions:

            amount = transaction["amount"]

            # Credits are always posted
            if transaction["credit_debit"] == "CREDIT":

                transaction["status"] = "POSTED"
                balance += amount

            # Check debit transactions
            else:

                projected_balance = balance - amount

                # NORMAL account
                if not self.allow_overdraft:

                    if projected_balance >= 0:
                        transaction["status"] = "POSTED"
                        balance = projected_balance

                    else:
                        transaction["status"] = "DECLINED"

                # OVERDRAFT account
                else:

                    if projected_balance >= -self.overdraft_limit:
                        transaction["status"] = "POSTED"
                        balance = projected_balance

                    else:
                        transaction["status"] = "DECLINED"

            # Store balance after every transaction
            transaction["balance"] = round(balance, 2)




    # =========================================================
    # BALANCE VALIDATION
    # =========================================================

    def validate_balance(self, account_data):

        opening_balance = account_data["opening_balance"]
        transactions = account_data["transactions"]
        closing_balance = account_data["closing_balance"]

        total_credits = sum(
            transaction["amount"]
            for transaction in transactions
            if (
                transaction["credit_debit"] == "CREDIT"
                and transaction["status"] == "POSTED"
            )
        )

        total_debits = sum(
            transaction["amount"]
            for transaction in transactions
            if (
                transaction["credit_debit"] == "DEBIT"
                and transaction["status"] == "POSTED"
            )
        )

        calculated_closing_balance = (
            opening_balance + total_credits - total_debits
        )

        calculated_closing_balance = round(
            calculated_closing_balance, 2
        )

        return calculated_closing_balance == closing_balance


    # =========================================================
    # ACCOUNT POLICY VALIDATION
    # =========================================================

    def validate_account_policy(self, account_data):

        transactions = account_data["transactions"]

        negative_transactions = [
            transaction
            for transaction in transactions
            if transaction["balance"] < 0
        ]

        overdraft_exceeded_transactions = [
            transaction
            for transaction in transactions
            if transaction["balance"] < -self.overdraft_limit
        ]

        if self.allow_overdraft:
            is_valid = (
                len(overdraft_exceeded_transactions) == 0
            )
        else:
            is_valid = (
                len(negative_transactions) == 0
            )

        return {
            "is_valid": is_valid,
            "account_type": self.account_type,
            "negative_transaction_count": len(negative_transactions),
            "overdraft_exceeded_count": len(overdraft_exceeded_transactions)
        }


    # =========================================================
    # DATA QUALITY VALIDATION
    # =========================================================

    # 1. INVALID AMOUNT VALIDATION

    def validate_transaction_amounts(self, account_data):

        transactions = account_data["transactions"]

        invalid_transactions = [
            transaction
            for transaction in transactions
            if transaction["amount"] <= 0
        ]

        return {
            "is_valid": len(invalid_transactions) == 0,
            "invalid_count": len(invalid_transactions)
        }


    # 2. DUPLICATE TRANSACTION VALIDATION

    def validate_duplicate_transactions(self, account_data):

        transactions = account_data["transactions"]

        transaction_ids = [
            (
                transaction["customer_id"],
                transaction["timestamp"],
                transaction["transaction_type"],
                transaction["credit_debit"],
                transaction["amount"],
                transaction["counterparty"]
            )
            for transaction in transactions
        ]

        duplicate_count = (
            len(transaction_ids) - len(set(transaction_ids))
        )

        return {
            "is_valid": duplicate_count == 0,
            "duplicate_count": duplicate_count
        }



    # =========================================================
    # TIMESTAMP VALIDATION
    # =========================================================

    def validate_timestamps(
        self,
        account_data,
        start_date="2026-01-01",
        months=6
    ):

        from datetime import datetime
        from calendar import monthrange

        transactions = account_data["transactions"]

        start = datetime.strptime(
            start_date,
            "%Y-%m-%d"
        )

        end_month = start.month + months - 1

        end_year = start.year + (end_month - 1) // 12

        end_month = (end_month - 1) % 12 + 1

        last_day = monthrange(
            end_year,
            end_month
        )[1]

        end = datetime(
            end_year,
            end_month,
            last_day,
            23, 59, 59
        )

        invalid_count = 0

        for transaction in transactions:

            try:
                timestamp = datetime.strptime(
                    transaction["timestamp"],
                    "%Y-%m-%d %H:%M:%S"
                )

                if timestamp < start or timestamp > end:
                    invalid_count += 1

            except (ValueError, TypeError, KeyError):
                invalid_count += 1

        return {
            "is_valid": invalid_count == 0,
            "invalid_timestamp_count": invalid_count
        }



    # 4. REQUIRED FIELD VALIDATION

    def validate_transaction_fields(self, account_data):

        required_fields = [
            "customer_id",
            "timestamp",
            "transaction_type",
            "category",
            "credit_debit",
            "amount",
            "payment_mode",
            "counterparty",
            "description",
            "narration",
            "status",
            "balance"
        ]

        transactions = account_data["transactions"]

        invalid_count = 0

        for transaction in transactions:

            for field in required_fields:

                if (
                    field not in transaction
                    or transaction[field] is None
                    or transaction[field] == ""
                ):
                    invalid_count += 1
                    break

        return {
            "is_valid": invalid_count == 0,
            "invalid_transaction_count": invalid_count
        }



    # =========================================================
    # ADD MONTHS
    # =========================================================

    def _add_months(self, date, months):

        month = (
            date.month - 1 + months
        )

        year = (
            date.year + month // 12
        )

        month = (
            month % 12 + 1
        )

        return date.replace(
            year=year,
            month=month
        )


    # =========================================================
    # ACCOUNT POLICY VALIDATION
    # =========================================================

    def validate_account_policy(self, account_data):

        transactions = account_data["transactions"]

        negative_transactions = [
            transaction
            for transaction in transactions
            if transaction["balance"] < 0
        ]

        overdraft_exceeded_transactions = [
            transaction
            for transaction in transactions
            if transaction["balance"] < -self.overdraft_limit
        ]

        if self.allow_overdraft:
            is_valid = len(overdraft_exceeded_transactions) == 0
        else:
            is_valid = len(negative_transactions) == 0

        return {
            "is_valid": is_valid,
            "account_type": self.account_type,
            "negative_transaction_count": len(negative_transactions),
            "overdraft_exceeded_count": len(overdraft_exceeded_transactions)
        }

        # =========================================================
    # ADD MONTHS
    # =========================================================

    def _add_months(
        self,
        date,
        months
    ):
        month = (
            date.month
            - 1
            + months
        )

        year = (
            date.year
            + month // 12
        )

        month = (
            month % 12
            + 1
        )

        return date.replace(
            year=year,
            month=month
        )