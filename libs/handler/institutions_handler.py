import cherrypy
from .base_handler import BaseHandler
from libs.service import institution_service, permittee_service
from enchufate.auth import Auth
import os

class InstitutionsHandler(BaseHandler):
    def __init__(self):
        super().__init__()
        self.permittee_service = permittee_service.PermitteeService()
        self.institution_service = institution_service.InstitutionService()
        self.is_local = os.getenv('NETWORK', '') == '--local'
    
    @cherrypy.expose
    @cherrypy.config(**{"tools.CORS.on": True})
    @cherrypy.tools.allow(methods=["GET"])
    @cherrypy.tools.json_out()
    def profile(self, code):
        try:
            return self.institution_service.fetch_one({"code":str(code)})
        except Exception as e:
            return self.error_response(f"Error fetching institutions: {str(e)}", 500)

    @cherrypy.expose
    @cherrypy.config(**{"tools.CORS.on": True})
    @cherrypy.tools.allow(methods=["POST"])
    @cherrypy.tools.json_out()
    @cherrypy.tools.json_in()
    @Auth.require_admin_token
    def create(self):
        try:
            body = self.get_request_body()
            new_institution={
                "code": body.get("code"),
                "name": body.get("name"),
                "legal_representative": body.get("legal_representative"),
                "logo": body.get("logo"),
            }
            self.institution_service.create(new_institution)
        except Exception as e:
            return self.error_response(f"Error fetching institutions: {str(e)}", 500)  
        
    @cherrypy.expose
    @cherrypy.config(**{"tools.CORS.on": True})
    @cherrypy.tools.allow(methods=["GET"])
    @cherrypy.tools.json_out()
    def setdocxauth(self):
        try:
            token = "institution_code_sample_008"
            cookie_attrs = f"DOCXAUTH={token}; Path=/; Max-Age=31536000; SameSite={'Lax' if self.is_local else 'None'}"
            if not self.is_local:
                cookie_attrs += "; HttpOnly; Secure"
            cherrypy.response.headers['Set-Cookie'] = cookie_attrs
            return {"status": "Success", "message": "DOCXAUTH cookie set", "value": token, "environment": "local" if self.is_local else "production"}
        except Exception as e:
            return self.error_response(f"Error setting DOCXAUTH: {str(e)}", 500)