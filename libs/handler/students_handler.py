import cherrypy
from .base_handler import BaseHandler
from libs.service import student_service
import json

class StudentsHandler(BaseHandler):
    def __init__(self):
        self.student_service = student_service.StudentService()
    
    @cherrypy.expose
    @cherrypy.config(**{"tools.CORS.on": True})
    @cherrypy.tools.allow(methods=["GET"])
    @cherrypy.tools.json_out()
    def get(self, filters = {}):
        try:
            if filters == {}:
                return self.student_service.fetch()
            obj_filters = json.loads(filters)
            return self.student_service.fetch(obj_filters)
        except Exception as e:
            return self.error_response(f"Error creating certificate: {str(e)}", 500)
        

        
