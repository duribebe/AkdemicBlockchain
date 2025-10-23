class Auth:
    def validate_session_or_fail(self, cookie_header):
        if not cookie_header:
            raise ValueError("No authentication cookie provided")
        
        cookies = {}
        for cookie in cookie_header.split(";"):
            cookie = cookie.strip()
            if "=" in cookie:
                key, value = cookie.split("=", 1)
                cookies[key] = value
        
        session_token = cookies.get("INTXAUTH")
        if not session_token:
            raise ValueError("INTXAUTH cookie not found")
        
        institution_id = self.validate_token_with_enchufate(session_token)
        if not institution_id:
            raise ValueError("Invalid or expired session")
        
        return institution_id
    
    def validate_token_with_enchufate(self, token):
        # NOTE: ENCHUFATE must implement token validation logic here. This function should query their authentication system and return the institution_id. If the token is invalid or expired, it should fail.
        return "institution_code_sample_002"