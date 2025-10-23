import cherrypy
from .base_handler import BaseHandler
from libs.service import institution_service, certificate_emitter_service, permittee_service
from libs.cryptography import wallet
import json
from enchufate.auth import Auth
from libs.utils import signature

class InstitutionsHandler(BaseHandler):
    def __init__(self):
        self.enchufate_auth = Auth()
        self.permittee_service = permittee_service.PermitteeService()
        self.institution_service = institution_service.InstitutionService()
        self.certificate_emitter_service = certificate_emitter_service.CertificateEmitterService()
        self.wallet_generator = wallet.Wallet()
        self.signature = signature.Signature()
    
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

    @cherrypy.expose
    @cherrypy.config(**{"tools.CORS.on": True})
    @cherrypy.tools.allow(methods=["POST"])
    @cherrypy.tools.json_out()
    @cherrypy.tools.json_in()
    def create(self):
        try:
            body = self.get_request_body()
            permittee_signature = body["permittee_signature"]
            message = body["message"]
            permittee_address = self.signature.recover_signer(permittee_signature, message)
            cookie_header = cherrypy.request.headers.get("Cookie")
            institution_code = self.enchufate_auth.validate_session_or_fail(cookie_header)
            new_permittee = {
                "institution_code": institution_code,
                "address":permittee_address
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
        except: raise
        # except Exception as e:
        #     return self.error_response(f"Error creating certificate: {str(e)}", 500)


    def create_permittee(self, institution_id, permittee_address):
        wallet_obj = self.wallet_generator.create_wallet()
        wallet_encrypted = self.wallet_generator.encrypt_wallet(wallet_obj)
        print(wallet_encrypted)

        # permittee_added = self.certificate_emitter_service.add_permittee(permittee_address)

