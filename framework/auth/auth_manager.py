import time
from framework.config.config import TOKEN_TTL_SECONDS, TOKEN

class AuthManager:
    def __init__(self,token=None,token_ttl_seconds=None):
        self._token=token or TOKEN
        self._token_issued_at=time.time()
        self._token_ttl_seconds = token_ttl_seconds if token_ttl_seconds is not None else TOKEN_TTL_SECONDS

        if not self._token:
            raise ValueError("No auth token provided. Set GOREST_TOKEN env variable or pass token explicitly.")


    def get_headers(self):
        return {"Authorization":f"Bearer {self.get_valid_token()}"}

    def _is_token_expired(self):
        return time.time() - self._token_issued_at > self._token_ttl_seconds


    def _refresh_token(self):
        self._token_issued_at = time.time()
        return self._token

    def get_valid_token(self):
        if self._is_token_expired():
            return self._refresh_token()
        return self._token