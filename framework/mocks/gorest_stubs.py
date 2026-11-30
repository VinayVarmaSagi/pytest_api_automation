BASE_URL = "https://gorest.co.in/public/v2"
USERS_URL = f"{BASE_URL}/users"
FAKE_TOKEN = "fake-test-token"


def user(user_id: int = 1001, **overrides) -> dict:
    data = {
        "id": user_id,
        "name": "Mock User",
        "email": f"mock.user{user_id}@example.com",
        "gender": "female",
        "status": "active",
    }
    data.update(overrides)
    return data

def user_list(count: int = 3) -> list:
    return [user(1000 + i) for i in range(count)]

def pagination_headers(total: int, pages: int, page: int = 1, limit: int = 10) -> dict:
    return {
        "x-pagination-total": str(total),
        "x-pagination-pages": str(pages),
        "x-pagination-page": str(page),
        "x-pagination-limit": str(limit),
    }

AUTH_FAILED = {"message": "Authentication failed"}               # 401
NOT_FOUND = {"message": "Resource not found"}                    # 404
EMAIL_TAKEN = [{"field": "email", "message": "has already been taken"}]  # 422 is a LIST