from framework.utils.string_utils import generate_random_string, generate_random_email

class RequestBuilder:
    def __init__(self):
        self._payload={}
        self.headers={}
        self.param= {}
        self.path_param={}
        self.body=None
        self.cookies= {}
        self.auth=None
        self.timeout=30

    def with_name(self,name=None):
        self._payload["name"]=name or generate_random_string(8)
        return self

    def with_email(self,email=None):
        self._payload["email"]=email or generate_random_email()
        return self

    def with_gender(self,gender):
        self._payload["gender"]=gender
        return self

    def with_status(self,status):
        self._payload["status"]=status
        return self

    def with_header(self,key,value):
        self.headers[key]=value
        return self

    def with_param(self,key,value):
        self.param[key]=value
        return self

    def with_path_param(self,key,value):
        self.path_param[key]=value
        return self

    def with_body(self,data):
        self.body=data
        return self

    def with_cookie(self,key,value):
        self.cookies[key]=value
        return self

    def with_auth(self,token):
        self.auth=token
        return self

    def with_timeout(self,seconds):
        self.timeout=seconds if seconds and seconds>0 else self.timeout
        return self

    def get_payload(self):
        return self.body if self.body is not None else self._payload

    def build(self):
        return {
            "headers": self.headers,
            "params": self.param,
            "path_params": self.path_param,
            "cookies": self.cookies,
            "auth": self.auth,
            "timeout": self.timeout,
        }