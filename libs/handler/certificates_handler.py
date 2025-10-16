import cherrypy
from .base_handler import BaseHandler
from libs.service import institution_service, certificate_service, certificate_emitter_service

from model.network import Network
from model.permittee_representations import PermitteeRepresentations
from model.notarized_certificate import NotarizedCertificate
from cryptography.permittee_signer import PermitteeSigner
from network.platform import Platform
from datetime import datetime, timezone
import os
class CertificatesHandler(BaseHandler):
    def __init__(self, selected_network):
        self.network = self.select_network(selected_network)
        self.certificate_service = certificate_service.CertificateService()
        self.institution_service = institution_service.InstitutionService()
        self.certificate_emitter_service = certificate_emitter_service.CertificateEmitterService()

    
    @cherrypy.expose
    @cherrypy.config(**{"tools.CORS.on": True})
    @cherrypy.tools.allow(methods=["POST"])
    @cherrypy.tools.json_out()
    @cherrypy.tools.json_in()
    def create(self):
        # NOTE: To build the certificate it need to validate a .cert and a passworkt to decrypy the secret key
        try:
            certificate_metadata = self.get_request_body()
            university_code = 41
            institution = self.institution_service.fetch_one({"code":str(university_code)})
            mnemonic = institution.get("mnemonic", None)
            certificate_url = self.generate(
                permittee_mnemonic=mnemonic,
                university_code=university_code,
                certificate_metadata=certificate_metadata
            )
            # certificate_metadata["url"] = certificate_url 
            # self.certificate_service.create(certificate_metadata)
            # return self.success_response({
            #     "certificate_link": certificate_url
            # }, "Certificate created successfully")
        except:raise
        # except Exception as e:
        #     return self.error_response(f"Error creating certificate: {str(e)}", 500)
        
    def select_network (self, network_str):
        if network_str == "--local":
            return Network.LOCAL.value
        elif network_str == "--test":
            return Network.TEST.value
        elif network_str == "--production":
            return Network.PRODUCTION.value
        else:
            raise ValueError("You must specify --local, --test or --production network")
        
    def generate(
            self,
            permittee_mnemonic,
            university_code,
            certificate_metadata
        ):
        
        signer = PermitteeSigner(permittee_mnemonic, university_code)
        representations = PermitteeRepresentations(
            network = self.network,
            university_code=signer.permittee_id,
            student_code = certificate_metadata["student_code"],
            id_document_hash = certificate_metadata["id_document_hash"],
            degree_program = certificate_metadata["degree_program"],
            emission_time = datetime.fromtimestamp(certificate_metadata["emission_time"] / 1000, tz=timezone.utc),
            graduation_date = datetime.fromtimestamp(certificate_metadata["graduation_date"] / 1000, tz=timezone.utc),
            diploma_number = certificate_metadata["diploma_number"],
            academic_degree = certificate_metadata["academic_degree"],
            digital_diploma_hash = certificate_metadata["digital_diploma_hash"],
            rectors_signature = certificate_metadata["rectors_signature"],
            deans_signature = certificate_metadata["deans_signature"],
            general_secretary_signature = certificate_metadata["general_secretary_signature"]
        )
        signature = signer.sign(representations)

        certificate_url = self.notarize_certificate(signer, signature, representations)
        print(certificate_url)
       
        # platform = Platform(self.network, signer)
        # certificate = platform.notarize(representations, signature)
        # print(certificate.to_url())


        # return certificate.to_url()



    def notarize_certificate(
        self,
        signer,
        signature,
        representations
    ):
        nonce = self.certificate_emitter_service.get_last_nonce(signer.account.address)
        meta_tx_signature = signer.sign_meta_transaction(
            os.getenv("EMITTER_SM_ADDRESS"),
            representations.get_full_serialization(), 
            nonce
        )
        notarized_proof = self.certificate_emitter_service.emit_proof_for(
            signer.account.address,
            representations.get_full_serialization(),
            meta_tx_signature
        )
        notarized_time = datetime.now(timezone.utc)
        platform_signature = self.certificate_emitter_service.generate_platform_signature(
            signature,
            notarized_time,
        )
        certificate = NotarizedCertificate(
            permittee_representations=representations,
            permittee_signature=signature,
            notarized_time=notarized_time,
            notarized_signature=platform_signature,
            tx_hash=notarized_proof.transaction_hash,
        )

        return certificate.to_url()