from libs.dao.student_dao import StudentDAO

class StudentService:
    def __init__(self):
        self.institution_dao = StudentDAO()
    
    def create(self, data):
        return self.institution_dao.create(data)
    
    def fetch(self, _filter={}, skip=0, limit=0):
        return self.institution_dao.fetch(_filter, skip, limit)
    
    def fetch_one(self, _filter={}):
        return self.institution_dao.fetch_one(_filter)

