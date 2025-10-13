from libs.dao.certificate_dao import CertificateDAO

class CertificateService:
    def __init__(self):
        self.certificate_dao = CertificateDAO()
    
    def create(self, data):
        if self.certificate_dao.exists({"url": data["url"]}):
            return False
        return self.certificate_dao.create(data)
    
    def get_active_certificates(self, user_id):
        return self.certificate_dao.fetch({"user_id": user_id, "status": "active"})
    
    def revoke_certificate(self, cert_id):
        return self.certificate_dao.update_one({"_id": cert_id}, {"status": "revoked"})
