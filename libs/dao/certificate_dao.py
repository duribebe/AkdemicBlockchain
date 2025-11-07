from libs.utils.database_adapter import DatabaseAdapter
from libs.utils.mongo_adapter import MongoAdapter
from pydantic import BaseModel
import os

class CertificateDAO:
    def __init__(self):
        adapter = MongoAdapter(
            url_db_connection=os.getenv("MONGO_DB_HOST"),
            database_name=os.getenv("DB_NAME"),
            collection_name="certificates"
        )
        self.adapter = adapter
    
    def data_to_schema(self, data):
        schema = CertificateSchema(**data)
        return schema.model_dump()
    
    def create(self, data):
        validated_data = self.data_to_schema(data)
        return self.adapter.create(validated_data)
    def create_many(self, data_list):
        validated_data_list = [self.data_to_schema(data) for data in data_list]
        return self.adapter.create_many(validated_data_list)
    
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


class CertificateSchema(BaseModel):
    cert_id: str
    institution_code: str
    representations: str
    permittee_emmisor: str
    permittee_signature: str
    platform_signature: str
    student_code: str
    id_document_hash: str
    degree_program: str
    emission_time: int
    graduation_date: int
    diploma_number: str
    academic_degree: str
    digital_diploma_hash: str
    rectors_signature: str
    deans_signature: str
    general_secretary_signature: str
    status: str
    url: str
    nonce:int
    tx_hash: str

    
    class Config:
        from_attributes = True