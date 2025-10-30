import cherrypy
from .base_handler import BaseHandler
from libs.service import permittee_service, certificate_emitter_service
from libs.utils import signature
from enchufate.auth import Auth

class PermitteeHandler(BaseHandler):
    def __init__(self):
        super().__init__()
        self.permittee_service = permittee_service.PermitteeService()
        self.signature = signature.Signature()
        self.certificate_emitter_service = certificate_emitter_service.CertificateEmitterService()

    @cherrypy.expose
    @cherrypy.config(**{"tools.CORS.on": True})
    @cherrypy.tools.allow(methods=["GET"])
    @cherrypy.tools.json_out()
    def get(self, institution_code):
        try:
            return self.permittee_service.fetch_one({"institution_code": str(institution_code)})
        except Exception as e:
            return self.error_response(f"Error fetching institutions: {str(e)}", 500)

    @cherrypy.expose
    @cherrypy.config(**{"tools.CORS.on": True})
    @cherrypy.tools.allow(methods=["POST"])
    @cherrypy.tools.json_out()
    @cherrypy.tools.json_in()
    @Auth.require_institution_token
    def create(self):
        try:
            body = self.get_request_body()
            permittee_signature = body.get("permittee_signature")
            message = body.get("message")
            if not permittee_signature or not message:
                return self.error_response("Missing permittee_signature or message", 400)
            permittee_address = self.signature.recover_signer(permittee_signature, message)
            institution_code = cherrypy.request.institution_code
            result = self.create_permittee(institution_code, permittee_address)
            return self.success_response(result, "Permittee created successfully")
        except Exception as e:
            return self.error_response(f"Error creating institution: {str(e)}", 500)

    def create_permittee(self, institution_code, permittee_address):
        new_permittee = {
            "institution_code": institution_code,
            "address": permittee_address
        }
        existing = self.permittee_service.exists(new_permittee)
        if existing:
            if existing.get("institution_code") == new_permittee["institution_code"]:
                raise ValueError("Institution already has a permittee")
            else:
                raise ValueError("Permittee already registered")
        transaction_result = self.certificate_emitter_service.add_permittee(permittee_address)
        new_permittee["tx_hash"] = transaction_result.transaction_hash_hex
        self.permittee_service.create(new_permittee)
        return new_permittee
    
    # each institution can change the permittee address
    @cherrypy.expose
    @cherrypy.config(**{"tools.CORS.on": True})
    @cherrypy.tools.allow(methods=["POST"])
    @cherrypy.tools.json_out()
    @cherrypy.tools.json_in()
    @Auth.require_admin_token
    def update_address(self):
        try:
            body = self.get_request_body()
            institution_code = self.not_empty(body.get("institution_code"))
            last_address = self.not_empty(body.get("last_permittee_address"))
            new_address = self.not_empty(body.get("new_permittee_address"))
            return self.update_permittee_address(
                institution_code,
                last_address,
                new_address
            )
        except Exception as e:
            return self.error_response(f"Error creating institution: {str(e)}", 500)
    
    def update_permittee_address(self, institution_code, last_address, new_address):
        already_in_use = self.permittee_service.fetch_one({"address": new_address})
        if already_in_use:
            raise ValueError("New address already in use")
        self.certificate_emitter_service.revoke_permittee(last_address)
        self.certificate_emitter_service.add_permittee(new_address)
        query_filter = {
            "institution_code": institution_code,
            "address": last_address
        }
        new_field = {"address": new_address}
        return self.permittee_service.update_one(query_filter, new_field)
    
    @cherrypy.expose
    @cherrypy.config(**{"tools.CORS.on": True})
    @cherrypy.tools.allow(methods=["GET"])
    @cherrypy.tools.json_out()
    @Auth.require_admin_token
    def get_all(self):
        try:
            return self.permittee_service.fetch()
        except Exception as e:
            return self.error_response(f"Error creating institution: {str(e)}", 500)