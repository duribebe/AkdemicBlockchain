from libs.dao.permittee_dao import PermitteeDAO

class PermitteeService:
    def __init__(self):
        self.permittee_dao = PermitteeDAO()
    
    def create(self, data):
        return self.permittee_dao.create(data)
    
    def fetch(self, _filter={}, skip=0, limit=0):
        return self.permittee_dao.fetch(_filter, skip, limit)
    
    def fetch_one(self, _filter={}):
        return self.permittee_dao.fetch_one(_filter)

