from libs.dao.permittee_dao import PermitteeDAO

class PermitteeService:
    def __init__(self):
        self.permittee_dao = PermitteeDAO()
    
    def create(self, data):
        return self.permittee_dao.create(data)
    
    # def create_if_not_exist(self, data):
    #     existing = self.exists(data)
    #     if existing:
    #         if existing.get("institution_code") == data["institution_code"]:
    #             raise ValueError("Institution already has a permittee")
    #         else:
    #             raise ValueError("Permittee already registered")
    #     return self.create(data)
    

    def exists(self, data):
        return self.permittee_dao.exists_any([
            {"institution_code": data["institution_code"]},
            {"address": data["address"]}
        ])
    
    def is_permittee(self, institution_code, address):
        if not institution_code or not address:
            return False
        permittee = self.permittee_dao.fetch_one({
            "institution_code": institution_code,
            "address": address
        })
        return bool(permittee)
    
    def is_permittee_or_fail(self, institution_code, address):
        if not self.is_permittee(institution_code, address):
            raise ValueError(f"Permittee not found for institution '{institution_code}' and address '{address}'")

    
    def fetch(self, _filter={}, skip=0, limit=0):
        return self.permittee_dao.fetch(_filter, skip, limit)
    
    def fetch_one(self, _filter={}):
        return self.permittee_dao.fetch_one(_filter)

    def update_one(self, query_filter, _fields):
        return self.permittee_dao.update_one(query_filter, _fields)
