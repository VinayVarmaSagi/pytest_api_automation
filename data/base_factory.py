import uuid
from framework.utils.string_utils import generate_random_email,generate_random_string
from faker import Faker

fake=Faker()


class BaseFactory:
    @staticmethod
    def unique_suffix():
        return uuid.uuid4().hex[:8]

    @staticmethod
    def unique_email():
        base_email = generate_random_email()          # "abc123xyz9@company.com"
        userid, domain = base_email.split('@')
        return f"{userid}_{BaseFactory.unique_suffix()}@{domain}"

    @staticmethod
    def realistic_name():
        return fake.name()