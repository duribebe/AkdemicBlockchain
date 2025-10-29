import cherrypy
import json
from enchufate.auth import Auth


class BaseHandler:
    _cp_config = {
        "tools.sessions.on": True,
        "tools.response_headers.on": True,
        "tools.CORS.on": True,
    }
    
    def __init__(self, service=None):
        self.service = service
        self.enchufate_auth = Auth()

    
    @staticmethod
    def jsonify_error(status, message, traceback, version):
        return json.dumps({
            "status": "Failure",
            "status_details": {
                "message": status,
                "description": message
            }
        })
    
    @cherrypy.expose
    @cherrypy.config(**{"tools.CORS.on": True})
    def options(self, *args, **kwargs):
        print("\n\n options de base handler\n\n ")
        return ""
    
    def get_request_body(self):
        try:
            return cherrypy.request.json
        except Exception as e:
            raise cherrypy.HTTPError(400, f"Invalid JSON body: {str(e)}")
    
    def success_response(self, data, message="Success"):
        return {
            "status": "Success",
            "message": message,
            "data": data
        }
    
    def error_response(self, message, code=400):
        raise cherrypy.HTTPError(code, message)