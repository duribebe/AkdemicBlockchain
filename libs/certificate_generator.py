from model.network import Network
from model.permittee_representations import PermitteeRepresentations
from cryptography.permittee_signer import PermitteeSigner
from network.platform import Platform
from datetime import datetime, timezone

class CertificateGenerator:
    def __init__(self, network_str):
        print("\n selected network:", network_str)
        self.network = self.select_network(network_str)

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
            emmission_time = datetime.fromtimestamp(certificate_metadata["emission_time"] / 1000, tz=timezone.utc),
            graduation_date = datetime.fromtimestamp(certificate_metadata["graduation_date"] / 1000, tz=timezone.utc),
            diploma_number = certificate_metadata["diploma_number"],
            academic_degree = certificate_metadata["academic_degree"],
            digital_diploma_hash = certificate_metadata["digital_diploma_hash"],
            rectors_signature = certificate_metadata["rectors_signature"],
            deans_signature = certificate_metadata["deans_signature"],
            general_secretary_signature = certificate_metadata["general_secretary_signature"]
        )
        signature = signer.sign(representations)
        platform = Platform(self.network, signer)
        certificate = platform.notarize(representations, signature)
        return certificate.to_url()