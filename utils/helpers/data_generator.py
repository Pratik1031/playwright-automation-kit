"""
DataGenerator — generates realistic fake test data using Faker.

Keeps test data out of feature files and makes tests repeatable
while avoiding hardcoded values that break across environments.
"""
import random
import string
from faker import Faker

fake = Faker()


class DataGenerator:
    """
    Centralised test data factory.

    Usage:
        gen = DataGenerator()
        user = gen.user()
        email = gen.email()
        amount = gen.amount(min=100, max=9999)
    """

    # ── User data ─────────────────────────────────────────────────────────────

    @staticmethod
    def user() -> dict:
        return {
            "first_name": fake.first_name(),
            "last_name": fake.last_name(),
            "email": fake.email(),
            "phone": fake.phone_number(),
            "username": fake.user_name(),
            "password": fake.password(length=12, special_chars=True),
        }

    @staticmethod
    def email() -> str:
        return fake.email()

    @staticmethod
    def username() -> str:
        return fake.user_name()

    @staticmethod
    def password(length: int = 12) -> str:
        return fake.password(length=length, special_chars=True)

    # ── Financial data ────────────────────────────────────────────────────────

    @staticmethod
    def amount(min_val: float = 1.0, max_val: float = 10000.0) -> float:
        return round(random.uniform(min_val, max_val), 2)

    @staticmethod
    def account_number() -> str:
        return fake.bban()

    @staticmethod
    def iban() -> str:
        return fake.iban()

    @staticmethod
    def currency_code() -> str:
        return random.choice(["USD", "EUR", "GBP", "CHF", "JPY"])

    # ── Address & location ────────────────────────────────────────────────────

    @staticmethod
    def address() -> dict:
        return {
            "street": fake.street_address(),
            "city": fake.city(),
            "state": fake.state(),
            "country": fake.country(),
            "zip": fake.postcode(),
        }

    # ── General ───────────────────────────────────────────────────────────────

    @staticmethod
    def random_string(length: int = 8) -> str:
        return "".join(random.choices(string.ascii_lowercase, k=length))

    @staticmethod
    def random_int(min_val: int = 1, max_val: int = 9999) -> int:
        return random.randint(min_val, max_val)

    @staticmethod
    def timestamp() -> str:
        return fake.date_time_this_year().strftime("%Y%m%d_%H%M%S")

    @staticmethod
    def unique_id(prefix: str = "TEST") -> str:
        return f"{prefix}_{DataGenerator.timestamp()}_{DataGenerator.random_string(4).upper()}"

    @staticmethod
    def company_name() -> str:
        return fake.company()

    @staticmethod
    def date(fmt: str = "%Y-%m-%d") -> str:
        return fake.date_this_year().strftime(fmt)

    @staticmethod
    def past_date(fmt: str = "%Y-%m-%d") -> str:
        return fake.date_this_decade().strftime(fmt)
