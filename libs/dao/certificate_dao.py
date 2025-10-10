from libs.utils.database_adapter import DatabaseAdapter
from libs.utils.mongo_adapter import MongoAdapter

class CertificateDAO:
    def __init__(self):
        adapter = MongoAdapter(
            url_db_connection="mongodb://localhost:27017",
            database_name="mydb",
            collection_name="certificates"
        )
        self.adapter = adapter
    
    def create(self, data):
        return self.adapter.create(data)
    
    def fetch(self, _filter={}, skip=0, limit=0):
        return self.adapter.fetch(_filter, skip=skip, limit=limit)
    
    def fetch_one(self, _filter={}):
        return self.adapter.fetch_one(_filter)
    
    def update_one(self, query_filter, _fields):
        return self.adapter.update_one(query_filter, _fields)
    
    def delete_one(self, _query):
        return self.adapter.delete_one(_query)
    
    def exists(self, _filter):
        return self.adapter.exists(_filter)