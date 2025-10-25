import cherrypy
from .base_handler import BaseHandler
from libs.service import institution_service, certificate_service, certificate_emitter_service, permittee_service
from libs.utils import signature
from enchufate.auth import Auth

from model.network import Network
from model.permittee_representations import PermitteeRepresentations
from model.notarized_certificate import NotarizedCertificate
from signer.permittee_signer import PermitteeSigner
from datetime import datetime, timezone
import os
class CertificatesHandler(BaseHandler):
    def __init__(self, selected_network):
        self.enchufate_auth = Auth()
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
    def get_meta_tx(self, permmittee_signature, message):
        try:
            permittee_address = self.signature.recover_signer(permmittee_signature, message)
            platform_signature, notarized_time = self.certificate_emitter_service.generate_platform_signature(
                permmittee_signature
            )
            nonce = self.certificate_emitter_service.get_last_nonce(permittee_address)
            return {
                "emmitter":os.getenv("EMITTER_SM_ADDRESS"),
                "platform_signature":"0x" + platform_signature.hex(),
                "notarized_time_ms": int(notarized_time.timestamp() * 1000),
                "nonce":nonce
            }
        except:raise
        # except Exception as e:
        #     return self.error_response(f"Error fetching institutions: {str(e)}", 500)


    @cherrypy.expose
    @cherrypy.config(**{"tools.CORS.on": True})
    @cherrypy.tools.allow(methods=["POST"])
    @cherrypy.tools.json_out()
    @cherrypy.tools.json_in()
    def create(self):
        # NOTE: To build the certificate it need to validate a .cert and a passworkt to decrypy the secret key
        try:
            body = self.get_request_body()
            print("\n body: ", body)
            permittee_signature = body["permittee_signature"]
            platform_signature = body["platform_signature"]
            serialized_representations = body["serialized_representations"]
            meta_tx_signature = body["meta_tx_signature"]
            ms = body["notarized_time_ms"]
            notarized_time = datetime.fromtimestamp(ms / 1000, tz=timezone.utc)
            representations_object = body["representations_object"]
            permittee_address = self.signature.recover_signer(permittee_signature, serialized_representations)
            cookie_header = cherrypy.request.headers.get("Cookie")
            institution_code = self.enchufate_auth.validate_session_or_fail(cookie_header)
            self.permittee_service.is_permittee_or_fail(institution_code, permittee_address)

            representations = PermitteeRepresentations.from_dict(
                representations_object,
                network=self.network
            )


            certificate_url = self.notarize_certificate(permittee_address, meta_tx_signature, permittee_signature, representations, platform_signature,notarized_time)

            return self.success_response({
                "certificate_link": certificate_url
            }, "Certificate created successfully")

        
        except:raise
        # except Exception as e:
        #     return self.error_response(f"Error creating certificate: {str(e)}", 500)
        

    
    def notarize_certificate(
        self,
        permittee_address,
        meta_tx_signature,
        permittee_signature,
        representations,
        platform_signature,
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
            permittee_representations=representations,
            permittee_signature=bytes.fromhex(permittee_signature[2:]) ,
            notarized_time=notarized_time,
            notarized_signature=bytes.fromhex(platform_signature[2:]),
            tx_hash=notarized_proof.transaction_hash,
        )
        self.certificate_service.create(certificate)
        return certificate.to_url()
    




    # @cherrypy.expose
    # @cherrypy.config(**{"tools.CORS.on": True})
    # @cherrypy.tools.allow(methods=["POST"])
    # @cherrypy.tools.json_out()
    # @cherrypy.tools.json_in()
    # def create(self):
    #     # NOTE: To build the certificate it need to validate a .cert and a passworkt to decrypy the secret key
    #     try:
    #         certificate_metadata = self.get_request_body()
    #         university_code = 41
    #         institution = self.institution_service.fetch_one({"code":str(university_code)})
    #         mnemonic = institution.get("mnemonic", None)
    #         certificate_url = self.generate(
    #             permittee_mnemonic=mnemonic,
    #             university_code=university_code,
    #             certificate_metadata=certificate_metadata
    #         )
    #         return self.success_response({
    #             "certificate_link": certificate_url
    #         }, "Certificate created successfully")
    #     except:raise
    #     # except Exception as e:
    #     #     return self.error_response(f"Error creating certificate: {str(e)}", 500)



    # def generate(
    #         self,
    #         permittee_mnemonic,
    #         university_code,
    #         certificate_metadata
    #     ):
        
    #     signer = PermitteeSigner(permittee_mnemonic, university_code)
    #     representations = PermitteeRepresentations(
    #         network = self.network,
    #         university_code=signer.permittee_id,
    #         student_code = certificate_metadata["student_code"],
    #         id_document_hash = certificate_metadata["id_document_hash"],
    #         degree_program = certificate_metadata["degree_program"],
    #         emission_time = datetime.fromtimestamp(certificate_metadata["emission_time"] / 1000, tz=timezone.utc),
    #         graduation_date = datetime.fromtimestamp(certificate_metadata["graduation_date"] / 1000, tz=timezone.utc),
    #         diploma_number = certificate_metadata["diploma_number"],
    #         academic_degree = certificate_metadata["academic_degree"],
    #         digital_diploma_hash = certificate_metadata["digital_diploma_hash"],
    #         rectors_signature = certificate_metadata["rectors_signature"],
    #         deans_signature = certificate_metadata["deans_signature"],
    #         general_secretary_signature = certificate_metadata["general_secretary_signature"]
    #     )
    #     signature = signer.sign(representations)
    #     certificate_url = self.notarize_certificate(signer, signature, representations)
    #     return certificate_url




    # def notarize_certificate(
    #     self,
    #     signer,
    #     signature,
    #     representations,
    # ):
    #     exist_certificate = self.certificate_service.fetch_one({"representations": representations.get_tight_serialization()})
    #     if exist_certificate:
    #         return exist_certificate.get("url")
    #     nonce = self.certificate_emitter_service.get_last_nonce(signer.account.address)
    #     platform_signature, notarized_time = self.certificate_emitter_service.generate_platform_signature(
    #         "0x" + signature.hex()
    #     )
    #     print("\n platform_signature", "0x" + signature.hex())

    #     meta_tx_signature = signer.sign_meta_transaction(
    #         os.getenv("EMITTER_SM_ADDRESS"),
    #         "0x" + platform_signature.hex(),
    #         nonce
    #     )

    #     print("meta_tx_signature", meta_tx_signature, "\n")
    #     notarized_proof = self.certificate_emitter_service.emit_proof_for(
    #         signer.account.address,
    #         "0x" + platform_signature.hex(), 
    #         meta_tx_signature
    #     )
    #     certificate = NotarizedCertificate(
    #         permittee_representations=representations,
    #         permittee_signature=signature,
    #         notarized_time=notarized_time,
    #         notarized_signature=platform_signature,
    #         tx_hash=notarized_proof.transaction_hash,
    #     )
    #     self.certificate_service.create(certificate)
    #     return certificate.to_url()
    

