from libs.utils.database_adapter import DatabaseAdapter
from libs.utils.mongo_adapter import MongoAdapter
from pydantic import BaseModel
import os

class PermitteeDAO:
    def __init__(self):
        adapter = MongoAdapter(
            url_db_connection=os.getenv("MONGO_DB_HOST"),
            database_name=os.getenv("DB_NAME"),
            collection_name="permittees"
        )
        self.adapter = adapter
    
    def data_to_schema(self, data):
        schema = PermitteeSchema(**data)
        return schema.model_dump()
    
    def create(self, data):
        validated_data = self.data_to_schema(data)
        return self.adapter.create(validated_data)
    
    def fetch(self, _filter={}, skip=0, limit=0):
        return self.adapter.fetch(_filter, skip=skip, limit=limit)
    
    def fetch_one(self, _filter={}):
        return self.adapter.fetch_one(_filter)
    
    def update_one(self, query_filter, _fields):
        validated_data = self.data_to_schema(_fields)
        return self.adapter.update_one(query_filter, validated_data)
    
    def delete_one(self, _query):
        return self.adapter.delete_one(_query)
    
    def exists(self, _filter):
        return self.adapter.exists(_filter)
    
    def exists_any(self, filters):
        result = self.adapter.fetch_one({"$or": filters})
        return result
    

class PermitteeSchema(BaseModel):
    institution_code: str
    address: str
    tx_hash:str
    class Config:
        from_attributes = True