import cherrypy
from .base_handler import BaseHandler
from libs.service import institution_service, certificate_service, certificate_emitter_service, permittee_service
from libs.utils import signature
from model.network import Network
from model.permittee_representations import PermitteeRepresentations
from model.notarized_certificate import NotarizedCertificate
from datetime import datetime, timezone
import os
from enchufate.auth import Auth

class CertificatesHandler(BaseHandler):
    def __init__(self, selected_network):
        super().__init__()
        self.network = self.select_network(selected_network)
        self.certificate_service = certificate_service.CertificateService()
        self.institution_service = institution_service.InstitutionService()
        self.certificate_emitter_service = certificate_emitter_service.CertificateEmitterService()
        self.permittee_service = permittee_service.PermitteeService()
        self.signature = signature.Signature()

    def select_network (self, network_str):
        if network_str == "--local":
            return Network.LOCAL.value
        elif network_str == "--test":
            return Network.TEST.value
        elif network_str == "--production":
            return Network.PRODUCTION.value
        else:
            raise ValueError("You must specify --local, --test or --production network")

    @cherrypy.expose
    @cherrypy.config(**{"tools.CORS.on": True})
    @cherrypy.tools.allow(methods=["GET"])
    @cherrypy.tools.json_out()
    def get(self, tx_hash):
        try:
            return self.certificate_service.fetch_one({"tx_hash": tx_hash})
        except Exception as e:
            return self.error_response(f"Error fetching institutions: {str(e)}", 500)
        

    @cherrypy.expose
    @cherrypy.config(**{"tools.CORS.on": True})
    @cherrypy.tools.allow(methods=["GET"])
    @cherrypy.tools.json_out()
    @Auth.require_institution_token
    def get_all(self):
        try:
            institution_code = cherrypy.request.institution_code
            return self.certificate_service.fetch({"institution_code": institution_code})
        except Exception as e:
            return self.error_response(f"Error fetching institutions: {str(e)}", 500)
        
    @cherrypy.expose
    @cherrypy.config(**{"tools.CORS.on": True})
    @cherrypy.tools.allow(methods=["GET"])
    @cherrypy.tools.json_out()
    @Auth.require_institution_token
    def get_create_certificate_meta_tx(self, permittee_signature, message):
        try:
            permittee_address = self.signature.recover_signer(permittee_signature, message)
            is_permittee = self.permittee_service.is_permittee(
                cherrypy.request.institution_code,
                permittee_address
            )
            if not is_permittee:
                raise ValueError("Caller is not permittee")
            platform_signature, notarized_time = self.certificate_emitter_service.generate_platform_signature(
                permittee_signature
            )
            nonce = self.certificate_emitter_service.get_last_nonce(permittee_address)
            return {
                "emmitter":os.getenv("EMITTER_SM_ADDRESS"),
                "platform_signature":"0x" + platform_signature.hex(),
                "notarized_time_ms": int(notarized_time.timestamp() * 1000),
                "nonce":nonce
            }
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
            permittee_signature = body["permittee_signature"]
            platform_signature = body["platform_signature"]
            permittee_nonce = body["nonce"]
            serialized_representations = body["serialized_representations"]
            meta_tx_signature = body["meta_tx_signature"]
            ms = body["notarized_time_ms"]
            notarized_time = datetime.fromtimestamp(ms / 1000, tz=timezone.utc)
            representations_object = body["representations_object"]
            permittee_address = self.signature.recover_signer(permittee_signature, serialized_representations)
            institution_code = cherrypy.request.institution_code
            if institution_code != representations_object.get("university_code"):
                raise ValueError("Error institution code wrong")
            self.permittee_service.is_permittee_or_fail(institution_code, permittee_address)
            representations = PermitteeRepresentations.from_dict(
                representations_object,
                network=self.network
            )
            certificate_url = self.notarize_certificate(
                permittee_address,
                meta_tx_signature,
                permittee_signature,
                representations,
                platform_signature,
                permittee_nonce,
                notarized_time
            )
            return self.success_response({
                "certificate_link": certificate_url
            }, "Certificate created successfully")
        # except: raise
        except Exception as e:
            return self.error_response(f"Error creating certificate: {str(e)}", 500)
        
    def notarize_certificate(
        self,
        permittee_address,
        meta_tx_signature,
        permittee_signature,
        representations,
        platform_signature,
        nonce,
        notarized_time
    ):
        exist_certificate = self.certificate_service.fetch_one({"representations": representations.get_tight_serialization()})
        if exist_certificate:
            return exist_certificate.get("url")
        notarized_proof = self.certificate_emitter_service.emit_proof_for(
            permittee_address,
            platform_signature, 
            meta_tx_signature
        )
        certificate = NotarizedCertificate(
            cert_id=notarized_proof.events['id'],
            permittee_representations=representations,
            permittee_emisor=permittee_address,
            permittee_signature=bytes.fromhex(permittee_signature[2:]) ,
            notarized_time=notarized_time,
            notarized_signature=bytes.fromhex(platform_signature[2:]),
            nonce=nonce,
            tx_hash=notarized_proof.transaction_hash,
        )
        self.certificate_service.create(certificate)
        return certificate.to_url()


    # NOTE: We need to define who is going to revoke the certificate, institutions only, enchufate, or both
    @cherrypy.expose
    @cherrypy.config(**{"tools.CORS.on": True})
    @cherrypy.tools.allow(methods=["POST"])
    @cherrypy.tools.json_out()
    @cherrypy.tools.json_in()
    @Auth.require_institution_token
    def revoke(self):
        try:
            institution_code = cherrypy.request.institution_code
            body = self.get_request_body()
            
            self.permittee_service.is_permittee(
                institution_code,

            )
            cert_id = body["cert_id"]
            nonce = body["nonce"]
            metatx_signature = body["metatx_signature"]
            return self.revoke_certificate(
                permittee_address,
                cert_id,
                nonce,
                metatx_signature

            )
        except Exception as e:
            return self.error_response(f"Error creating certificate: {str(e)}", 500)
        


    def revoke_certificate(self, permittee_address, cert_id, nonce, signature):
        self.certificate_emitter_service.revoke(
            permittee_address,
            cert_id,
            nonce,
            signature
        )
        self.certificate_service.revoke_certificate(cert_id)
        return {"text":"success"}
