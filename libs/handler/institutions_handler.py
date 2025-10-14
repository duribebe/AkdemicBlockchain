import cherrypy
from .base_handler import BaseHandler
from libs.service import institution_service
import json

class InstitutionsHandler(BaseHandler):
    def __init__(self):
        self.institution_service = institution_service.InstitutionService()
    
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

        
