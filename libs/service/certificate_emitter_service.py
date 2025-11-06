from libs.dao.certificate_emitter_dao import CertificateEmitterDAO

class CertificateEmitterService:
    def __init__(self):
        self.certificate_emitter_dao = CertificateEmitterDAO()

    def add_permittee(self, permittee_address):
        return self.certificate_emitter_dao.add_permittee(permittee_address)
    
    def revoke_permittee(self, permittee_address):
        return self.certificate_emitter_dao.revoke_permittee(permittee_address)
    

    def revoke(self, permittee_address, cert_id, nonce, signature):
        return self.certificate_emitter_dao.revoke(permittee_address, cert_id, nonce, signature)
    
    def emit_proof_for(self, address_permittee, proof, signature):
        return self.certificate_emitter_dao.emit_proof_for(
            address_permittee,
            proof,
            signature
        )
    
    def emit_proof_for_batch(self, address_permittee, proof_list, signature_message, signature):
        return self.certificate_emitter_dao.emit_proof_for_batch(
            address_permittee,
            proof_list,
            signature_message,
            signature
        )
    
    def get_last_nonce(self, permittee_address):
        return self.certificate_emitter_dao.get_last_nonce(permittee_address)
    
    def generate_platform_signature(self, permittee_signature):
        return self.certificate_emitter_dao.generate_platform_signature(permittee_signature)
    
    def hex_to_bytes(self, value):
        return self.certificate_emitter_dao.hex_to_bytes(value)