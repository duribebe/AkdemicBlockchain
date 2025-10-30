import cherrypy
from functools import wraps

class Auth:
    
    def get_session_token(self, cookie_header, token_name):
        if not cookie_header:
            raise cherrypy.HTTPError(401, f"Authentication cookie not provided. Token required: {token_name}")
        cookies = {}
        for cookie in cookie_header.split(";"):
            cookie = cookie.strip()
            if "=" in cookie:
                key, value = cookie.split("=", 1)
                cookies[key] = value
        
        session_token = cookies.get(token_name)
        if not session_token:
            raise cherrypy.HTTPError(401, f"Cookie '{token_name}' not found.")
        
        return session_token
    
    # NOTE: Enchufate must add the correct validations here
    def validate_admin_token(self, token):
        # error if wrong token
        return token 
    
    # NOTE: Enchufate must add the correct validations here
    def validate_institution_token(self, token):
        # error if wrong token, but if success, returns institution_unique_code_id
        valid_token = bool(token) #< ---- validate an verify if is valid
        if not valid_token:
            raise ValueError("Not a valid token")
        # here we must to connecto to the database, and get the correct institution_unique_code_id
        institution_code = token  #<-- here we need to get the institution unique code (this is a required value)
        return institution_code
    
    # NOTE: Enchufate must add the correct validations here
    def validate_user_token(self, token):
        # error if wront token
        return token

    @staticmethod
    def require_admin_token(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            handler_instance = args[0] 
            cookie_header = cherrypy.request.headers.get("Cookie")
            try:
                session_token = handler_instance.enchufate_auth.get_session_token(
                    cookie_header, 
                    token_name="ADMINAUTH" 
                )
                handler_instance.enchufate_auth.validate_admin_token(session_token)
            except cherrypy.HTTPError:
                raise
            return func(*args, **kwargs)
        return wrapper

    @staticmethod
    def require_institution_token(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            handler_instance = args[0] 
            cookie_header = cherrypy.request.headers.get("Cookie")
            try:
                session_token = handler_instance.enchufate_auth.get_session_token(
                    cookie_header, 
                    token_name="DOCXAUTH" 
                )
                institution_code = handler_instance.enchufate_auth.validate_institution_token(session_token)
                cherrypy.request.institution_code = institution_code
            except cherrypy.HTTPError:
                raise
            return func(*args, **kwargs)
        return wrapper

    @staticmethod
    def require_user_token(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            handler_instance = args[0]
            cookie_header = cherrypy.request.headers.get("Cookie")
            try:
                session_token = handler_instance.user_auth.get_session_token(
                    cookie_header, 
                    token_name="INTXAUTH"
                )
                handler_instance.enchufate_auth.validate_user_token(session_token)                
            except cherrypy.HTTPError:
                raise
            
            return func(*args, **kwargs)
        return wrapper