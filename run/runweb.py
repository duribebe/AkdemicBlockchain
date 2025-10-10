
import json
import cherrypy
import os
from dotenv import load_dotenv
from libs.service import certificate_service
from libs import certificate_generator

class ApiServer(object):
    def __init__(self):
        self.certificate_generator = certificate_generator.CertificateGenerator(os.getenv("NETWORK"))
        self.certificate_service = certificate_service.CertificateService()

    def jsonify_error(status, message, traceback, version):
        return json.dumps(
            {
                "status": "Failure",
                "status_details": {"message": status, "description": message},
            }
        )

    _cp_config = {"error_page.default": jsonify_error}
    
    # In production change this to real origin allowed
    def cors():
        cherrypy.response.headers["Access-Control-Allow-Origin"] = "*"
        if cherrypy.request.method == "OPTIONS":
            cherrypy.response.headers["Access-Control-Allow-Methods"] = (
                "GET, POST, PATCH, PUT, DELETE, OPTIONS"
            )
            cherrypy.response.headers["Access-Control-Allow-Headers"] = "Content-type"
            cherrypy.response.status = 200
            return ""
        else:
            return None
        
    cherrypy.tools.CORS = cherrypy.Tool("before_finalize", cors)
    
    @cherrypy.expose
    @cherrypy.config(**{"tools.CORS.on": True})
    def options(self, *args, **kwargs):
        print("\n\n this is an options main site")
        return 200
    
    @cherrypy.expose
    @cherrypy.config(**{"tools.CORS.on": True})
    def index(self):
        return "Enchufate x Genobank.io API"
    
    @cherrypy.expose
    @cherrypy.config(**{"tools.CORS.on": True})
    @cherrypy.tools.allow(methods=["POST"])
    @cherrypy.tools.json_out()
    @cherrypy.tools.json_in()
    def create_certificate(self):
        try:
            body = cherrypy.request.json
            mnemonic = 'wrong outside clever wagon father insane boy junk punch duck drift cupboard'
            university_code = 41
            certificate_url = self.certificate_generator.generate(
                permittee_mnemonic=mnemonic,
                university_code=university_code,
                certificate_metadata=body
            )
            return {"certificate_link": certificate_url}
        except:
            raise


class AppServerManager(object):
    def start(self, port):
        server = ApiServer()
        CONF = {
            "/": {
                "tools.sessions.on": True,
                "tools.response_headers.on": True,
                'tools.response_headers.headers': [('Content-Type', 'text/plain')],
                "tools.CORS.on": True,
                "tools.sessions.timeout": 60 * 60 * 24 * 365,
            },
        }
        cherrypy.server.socket_host = "0.0.0.0"
        cherrypy.server.socket_port = port
        cherrypy.server.socket_timeout = 60 * 60 * 24 * 365
        cherrypy.server.max_request_body_size = 0
        cherrypy.quickstart(server, "/", CONF)
