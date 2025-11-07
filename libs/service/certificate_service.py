from libs.dao.certificate_dao import CertificateDAO
from model.notarized_certificate import NotarizedCertificate


class CertificateService:
    def __init__(self):
        self.certificate_dao = CertificateDAO()
    
    def create(self, certificate: NotarizedCertificate):
        certificate_model = self.notarized_certificate_to_model(certificate)
        return self.certificate_dao.create(certificate_model)
    
    def create_many(self, certificates: list[NotarizedCertificate]):
        certificates_model = [self.notarized_certificate_to_model(cert) for cert in certificates]
        return self.certificate_dao.create_many(certificates_model)
    
    def fetch_one(self, _filter={}):
        return self.certificate_dao.fetch_one(_filter)
    
    def fetch(self, _filter={}, skip=0, limit=0):
        return self.certificate_dao.fetch(_filter, skip=skip, limit=limit)
    
    def get_active_certificates(self, user_id):
        return self.certificate_dao.fetch({"user_id": user_id, "status": "active"})
    
    def revoke_certificate(self, cert_id):
        return self.certificate_dao.update_one({"cert_id": cert_id}, {"status": "REVOKED"})


    def notarized_certificate_to_model(self, certificate: NotarizedCertificate):
        return {
            "cert_id":"0x"+certificate.cert_id.hex(),
            "representations": certificate.permittee_representations.get_tight_serialization(),
            "permittee_emmisor":certificate.permittee_emisor,
            "permittee_signature":certificate.permittee_signature.hex(),
            "platform_signature":certificate.notarized_signature.hex(),
            "student_code": certificate.permittee_representations.student_code,
            "institution_code": certificate.permittee_representations.university_code,
            "id_document_hash": certificate.permittee_representations.id_document_hash,
            "degree_program": certificate.permittee_representations.degree_program,
            "emission_time": int(certificate.permittee_representations.emission_time.timestamp() * 1000),
            "graduation_date": int(certificate.permittee_representations.graduation_date.timestamp() * 1000),
            "diploma_number": certificate.permittee_representations.diploma_number,
            "academic_degree": certificate.permittee_representations.academic_degree,
            "digital_diploma_hash": certificate.permittee_representations.digital_diploma_hash,
            "rectors_signature": certificate.permittee_representations.rectors_signature,
            "deans_signature": certificate.permittee_representations.deans_signature,
            "general_secretary_signature": certificate.permittee_representations.general_secretary_signature,
            "url": certificate.to_url(),
            "status":"ACTIVE",
            "nonce": certificate.nonce,
            "tx_hash":"0x"+certificate.tx_hash.hex()
        }