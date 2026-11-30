from data.base_factory import BaseFactory


class UserFactory:
    @staticmethod
    def default_user(**overrides) -> dict:
        payload = {
            "name": BaseFactory.realistic_name(),
            "email": BaseFactory.unique_email(),
            "gender": "male",
            "status": "active"
        }
        payload.update(overrides)
        return payload