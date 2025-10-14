from libs.utils.database_adapter import DatabaseAdapter
from libs.utils.mongo_adapter import MongoAdapter
from pydantic import BaseModel, EmailStr, HttpUrl
from typing import Optional
from datetime import date
import os

class StudentDAO:
    def __init__(self):
        adapter = MongoAdapter(
            url_db_connection=os.getenv("MONGO_DB_HOST"),
            database_name=os.getenv("DB_NAME"),
            collection_name="students"
        )
        self.adapter = adapter
    
    def data_to_schema(self, data):
        schema = StudentSchema(**data)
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


class StudentSchema(BaseModel):
    id: Optional[int] = None               
    code: str
    names: str
    lastnames: str
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    birth_date: Optional[date] = None
    gender: Optional[str] = None
    institution_code: Optional[str] = None
    score: Optional[float] = None
    img_thumb: Optional[HttpUrl] = None
    created_at: Optional[date] = None
    updated_at: Optional[date] = None
    
    class Config:
        from_attributes = True