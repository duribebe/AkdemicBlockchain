import json
import cherrypy
import os
from dotenv import load_dotenv
from libs.handler.certificates_handler import CertificatesHandler
from libs.handler.institutions_handler import InstitutionsHandler
from libs.handler.students_handler import StudentsHandler
from libs.handler.permittee_handler import PermitteeHandler
load_dotenv()

class ApiServer(object):
    def __init__(self):
        self.certificates = CertificatesHandler(os.getenv("NETWORK"))
        self.institutions = InstitutionsHandler()
        self.students = StudentsHandler()
        self.permittees = PermitteeHandler()
        origins_str = os.getenv("ALLOWED_ORIGINS", "")
        self.allowed_origins = [origin.strip() for origin in origins_str.split(",") if origin.strip()]

    def jsonify_error(status, message, traceback, version):
        return json.dumps(
            {
                "status": "Failure",
                "status_details": {"message": status, "description": message},
            }
        )

    _cp_config = {"error_page.default": jsonify_error}
    
    def cors():
        request_origin = cherrypy.request.headers.get("Origin", "")
        server = cherrypy.request.app.root
        if request_origin in server.allowed_origins:
            cherrypy.response.headers["Access-Control-Allow-Origin"] = request_origin
            cherrypy.response.headers["Access-Control-Allow-Credentials"] = "true"
            cherrypy.response.headers["Vary"] = "Origin"
        
        if cherrypy.request.method == "OPTIONS":
            if request_origin in server.allowed_origins:
                cherrypy.response.headers["Access-Control-Allow-Origin"] = request_origin
                cherrypy.response.headers["Access-Control-Allow-Credentials"] = "true"
            cherrypy.response.headers["Access-Control-Allow-Methods"] = (
                "GET, POST, PATCH, PUT, DELETE, OPTIONS"
            )
            cherrypy.response.headers["Access-Control-Allow-Headers"] = "Content-Type, Authorization, Cookie"
            cherrypy.response.headers["Access-Control-Max-Age"] = "86400"
            cherrypy.response.status = 200
            return ""
        else:
            return None
        
    cherrypy.tools.CORS = cherrypy.Tool("before_finalize", cors)
    
    @cherrypy.expose
    @cherrypy.config(**{"tools.CORS.on": True})
    def options(self, *args, **kwargs):
        return ""
    
    @cherrypy.expose
    @cherrypy.config(**{"tools.CORS.on": True})
    def index(self):
        return json.dumps({
            "api": "Enchufate x Genobank.io API",
            "version": "2.0",
            "endpoints": {
                "certificates": "/certificates/[create|delete|get|list]",
                "institutions": "/institutions/[create|delete|update|list]",
                "students": "/students/[create|delete|update|get|list]"
            }
        })


class AppServerManager(object):
    def start(self, port):
        server = ApiServer()
        CONF = {
            "/": {
                "tools.sessions.on": True,
                "tools.response_headers.on": True,
                'tools.response_headers.headers': [('Content-Type', 'application/json')],
                "tools.CORS.on": True,
                "tools.sessions.timeout": 60 * 60 * 24 * 365,
            },
        }
        cherrypy.server.socket_host = "0.0.0.0"
        cherrypy.server.socket_port = port
        cherrypy.server.socket_timeout = 60 * 60 * 24 * 365
        cherrypy.server.max_request_body_size = 0
        cherrypy.quickstart(server, "/", CONF)