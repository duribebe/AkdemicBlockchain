from libs.dao.institution_dao import InstitutionDAO

class InstitutionService:
    def __init__(self):
        self.institution_dao = InstitutionDAO()
    
    def create(self, data):
        return self.institution_dao.create(data)
    
    def fetch(self, _filter={}, skip=0, limit=0):
        return self.institution_dao.fetch(_filter, skip, limit)
    
    def fetch_one(self, _filter={}):
        return self.institution_dao.fetch_one(_filter)

