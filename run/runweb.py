import json
import cherrypy
import os
from dotenv import load_dotenv
from libs.handler.certificates_handler import CertificatesHandler
from libs.handler.institutions_handler import InstitutionsHandler
from libs.handler.students_handler import StudentsHandler
from libs.handler.permittee_handler import PermitteeHandler

class ApiServer(object):
    def __init__(self):
        self.certificates = CertificatesHandler(os.getenv("NETWORK"))
        self.institutions = InstitutionsHandler()
        self.students = StudentsHandler()
        self.permittees = PermitteeHandler()

    def jsonify_error(status, message, traceback, version):
        return json.dumps(
            {
                "status": "Failure",
                "status_details": {"message": status, "description": message},
            }
        )

    _cp_config = {"error_page.default": jsonify_error}
    
    def cors():
        cherrypy.response.headers["Access-Control-Allow-Origin"] = "http://localhost:5500"
        cherrypy.response.headers["Access-Control-Allow-Credentials"] = "true"
        
        if cherrypy.request.method == "OPTIONS":
            cherrypy.response.headers["Access-Control-Allow-Methods"] = (
                "GET, POST, PATCH, PUT, DELETE, OPTIONS"
            )
            cherrypy.response.headers["Access-Control-Allow-Headers"] = "Content-Type, Authorization, Cookie"
            cherrypy.response.status = 200
            return ""
        else:
            return None
        
    cherrypy.tools.CORS = cherrypy.Tool("before_finalize", cors)
    
    @cherrypy.expose
    @cherrypy.config(**{"tools.CORS.on": True})
    def options(self, *args, **kwargs):
        # Este maneja OPTIONS en la raíz "/"
        print("\n\n options de base runweb\n\n ")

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