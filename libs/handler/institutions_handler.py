import cherrypy
from .base_handler import BaseHandler
from libs.service import institution_service, certificate_emitter_service
import json

class InstitutionsHandler(BaseHandler):
    def __init__(self):
        self.institution_service = institution_service.InstitutionService()
        self.certificate_emitter_service = certificate_emitter_service.CertificateEmitterService()
    
    @cherrypy.expose
    @cherrypy.config(**{"tools.CORS.on": True})
    @cherrypy.tools.allow(methods=["GET"])
    @cherrypy.tools.json_out()
    def get(self, filters = {}):
        try:
            if filters == {}:
                return self.institution_service.fetch()
            obj_filters = json.loads(filters)
            return self.institution_service.fetch(obj_filters)
        except Exception as e:
            return self.error_response(f"Error creating certificate: {str(e)}", 500)
        
    # NOTE: to create a new institution we need to create an encrypted password and a .cer file to encrypy the secret key


    @cherrypy.expose
    @cherrypy.config(**{"tools.CORS.on": True})
    @cherrypy.tools.allow(methods=["POST"])
    @cherrypy.tools.json_out()
    @cherrypy.tools.json_in()
    def create(self):
        # NOTE: Cada institucion debe de crear su propia wallet solo debemos de generarla, no se debe de pasar la wallet_address por ningun param
        try:
            body = self.get_request_body()
            permittee_address = body.get("permittee_address")
            permittee_added = self.certificate_emitter_service.add_permittee(permittee_address)
            print("permittee_added_event: ", permittee_added)
        except: raise
        # except Exception as e:
        #     return self.error_response(f"Error creating certificate: {str(e)}", 500)
        
        
