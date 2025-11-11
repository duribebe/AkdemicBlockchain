import cherrypy
from .base_handler import BaseHandler
from libs.service import institution_service, permittee_service
from enchufate.auth import Auth

class InstitutionsHandler(BaseHandler):
    def __init__(self):
        super().__init__()
        self.permittee_service = permittee_service.PermitteeService()
        self.institution_service = institution_service.InstitutionService()
    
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
            cookie_header = (
                f"DOCXAUTH={token}; "
                f"Domain=.duckdns.org; "
                f"Path=/; "
                f"Max-Age=31536000; "
                f"HttpOnly; "
                f"Secure; "
                f"SameSite=None"
            )
            cherrypy.response.headers.add("Set-Cookie", cookie_header)
            return {
                "status": "Success",
                "message": "DOCXAUTH cookie set",
                "value": token
            }
        except Exception as e:
            return self.error_response(f"Error setting DOCXAUTH: {str(e)}", 500)