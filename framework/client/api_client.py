import requests
import logging
import time

class APIClient:

    def __init__(self,base_url,headers=None,timeout=10,auth_manager=None,session=None,max_retries=3):
        self.base_url=base_url
        self.timeout=timeout
        self.session=session or requests.Session()#for same Session across requests to avoid multiple TCP handshakes
        self.session.headers.update(headers or {})
        self.max_retries = max_retries  # 0 = no retries; handy for a test that WANTS to see the raw 429

        self.logger=logging.getLogger(__name__)

        if auth_manager:
            token=auth_manager.get_valid_token()
            self.session.headers.update({"Authorization":f"Bearer {token}"})

    def _request(self,method,path,params=None,json=None,timeout=None,headers=None,cookies=None,auth=None,path_params=None):
        if path_params:
            #path = "public/v2/users/{id}/posts/{post_id}"
            #path_params = {"id": 5, "post_id": 99}
            path = path.format(**path_params)#substitute {id} etc. in the path template before building the URL

        request_headers = dict(headers or {})#using dict() creates another copy as we dont want to mutate/change the existing headers. instead we want to create copy of that and add auth to it before sending request
        if auth:
            request_headers["Authorization"] = f"Bearer {auth}"#per-call override; requests merges this on top of session.headers, so it wins for this one call only

        self.logger.info(f"request being called for {method} with URL:{self.base_url + path}")

        #total 3 retries for each API Call -not per test worker
        for attempt in range(self.max_retries + 1):  # 1 original try + N retries
            response = self.session.request(
                method,
                self.base_url + path,
                params=params,
                json=json,
                timeout=timeout or self.timeout,
                headers=request_headers or None,
                cookies=cookies
            )
            # 429 = server REJECTED the request without processing it, so retrying is safe for every method, even POST
            if response.status_code != 429 or attempt == self.max_retries:
                break  # success/other error, or out of retries → stop
            wait = self._retry_wait(response, attempt)
            self.logger.warning(f"429 on {method} {path}, retry {attempt + 1}/{self.max_retries} in {wait}s")
            time.sleep(wait)

        modified_response_code=f'{str(response.status_code)[0]}XX'
        valid_status_codes = ['2XX','3XX']
        if modified_response_code in valid_status_codes:
            self.logger.info(f'expected response status code {response.status_code}')
        else:
            self.logger.warning(f'invalid response code we get, ideally they should be from the list : {valid_status_codes}')
        return response

    @staticmethod
    def _retry_wait(response, attempt, max_wait=30):
        #gets either None or string like "5"
        hint = response.headers.get("Retry-After") or response.headers.get("X-RateLimit-Reset")
        try:
            wait = int(hint)
            #int(None) throws TypeError, int("Wed, 21 Nov 2026 08:00:00 GMT")
        except (TypeError, ValueError):
            wait = 2 ** attempt
        return min(max(wait, 1), max_wait)
        # Wait time: use the server's Retry-After / X-RateLimit-Reset header if it's a number;
        # if the header is missing or not a number, fall back to exponential backoff (2 ** attempt → 1, 2, 4s).
        # Always clamped between 1s (no instant retry) and max_wait (30s, guards against timestamp headers).

    def get(self,path,params=None,timeout=None,headers=None,cookies=None,auth=None,path_params=None):
        return self._request("GET",path,params=params,timeout=timeout,headers=headers,cookies=cookies,auth=auth,path_params=path_params)

    def post(self,path,request_body,params=None,timeout=None,headers=None,cookies=None,auth=None,path_params=None):
        return self._request("POST",path,json=request_body,params=params,timeout=timeout,headers=headers,cookies=cookies,auth=auth,path_params=path_params)

    def put(self,path,request_body,params=None,timeout=None,headers=None,cookies=None,auth=None,path_params=None):
        return self._request("PUT",path,json=request_body,params=params,timeout=timeout,headers=headers,cookies=cookies,auth=auth,path_params=path_params)

    def patch(self,path,request_body,params=None,timeout=None,headers=None,cookies=None,auth=None,path_params=None):
        return self._request("PATCH",path,params=params,json=request_body,timeout=timeout,headers=headers,cookies=cookies,auth=auth,path_params=path_params)

    def delete(self,path,params=None,timeout=None,headers=None,cookies=None,auth=None,path_params=None):
        return self._request("DELETE",path,params=params,timeout=timeout,headers=headers,cookies=cookies,auth=auth,path_params=path_params)