from pymongo import MongoClient
from pymongo.errors import PyMongoError
import datetime
import json
from typing import Any, Dict, List, Optional, Tuple

class MongoAdapter:
    def __init__(
            self,
            url_db_connection: str,
            database_name: str,
            collection_name: str,
        ):
        self.client = MongoClient(url_db_connection)
        self.db = self.client[database_name]
        self.collection = self.db[collection_name]

    def create(self, data: Dict[str, Any]) -> Any:
        data["createdAt"] = datetime.datetime.now()
        data["updatedAt"] = datetime.datetime.now()
        result = self.collection.insert_one(data)
        return result.inserted_id

    def create_many(self, data_list: List[Dict[str, Any]]) -> List[Any]:
        now = datetime.datetime.now()
        for data in data_list:
            data["createdAt"] = now
            data["updatedAt"] = now
        result = self.collection.insert_many(data_list)
        return result.inserted_ids

    def fetch(
        self,
        _filter: Dict[str, Any] = {},
        projection: Optional[List[str]] = None,
        exclude: bool = True,
        skip: int = 0,
        limit: int = 0,
        sort: List[Tuple[str, int]] = [("createdAt", -1)],
        **kwargs
    ) -> List[Dict[str, Any]]:
        if projection:
            projection = {field: 0 if exclude else 1 for field in projection}
        cur = self.collection.find(_filter, projection=projection, skip=skip, limit=limit, sort=sort, **kwargs)
        return self.serialize_cur(cur)

    def fetch_one(
        self,
        _filter: Dict[str, Any] = {},
        projection: Optional[List[str]] = None,
        exclude: bool = True,
        **kwargs
    ) -> Optional[Dict[str, Any]]:
        if projection:
            projection = {field: 0 if exclude else 1 for field in projection}
        doc = self.collection.find_one(_filter, projection=projection, **kwargs)
        return self.serialize_doc(doc) if doc else None

    def count(self, _filter: Dict[str, Any] = {}) -> int:
        return self.collection.count_documents(_filter)

    def update_one(self, query_filter: Dict[str, Any], _fields: Dict[str, Any] = {}) -> int:
        if not query_filter:
            raise ValueError("Query filter not set")
        _fields["updatedAt"] = datetime.datetime.now()
        update = {"$set": _fields}
        result = self.collection.update_one(query_filter, update)
        return result.modified_count

    def update_many(self, query_filter: Dict[str, Any], _fields: Dict[str, Any] = {}) -> int:
        if not query_filter:
            raise ValueError("Query filter not set")
        _fields["updatedAt"] = datetime.datetime.now()
        update = {"$set": _fields}
        result = self.collection.update_many(query_filter, update)
        return result.modified_count

    def replace_one(self, query_filter: Dict[str, Any], document: Dict[str, Any]) -> int:
        if not query_filter:
            raise ValueError("Query filter not set")
        document["updatedAt"] = datetime.datetime.now()
        result = self.collection.replace_one(query_filter, document)
        return result.modified_count

    def delete_one(self, _query: Dict[str, Any] = {}) -> int:
        if not _query:
            raise ValueError("Query filter not set")
        result = self.collection.delete_one(_query)
        return result.deleted_count

    def delete_many(self, _query: Dict[str, Any] = {}) -> int:
        if not _query:
            raise ValueError("Query filter not set")
        result = self.collection.delete_many(_query)
        return result.deleted_count

    def aggregate(self, pipeline: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        cur = self.collection.aggregate(pipeline)
        return self.serialize_cur(cur)

    def exists(self, _filter: Dict[str, Any]) -> bool:
        return self.collection.count_documents(_filter, limit=1) > 0

    def create_index(self, keys: List[Tuple[str, int]], unique: bool = False) -> str:
        return self.collection.create_index(keys, unique=unique)

    def drop_collection(self) -> None:
        self.collection.drop()

    def bulk_write(self, operations: List[Any]) -> Any:
        return self.collection.bulk_write(operations)

    def default_serializer(self, obj: Any) -> Any:
        if isinstance(obj, datetime.datetime):
            return obj.isoformat()
        elif hasattr(obj, "__dict__"):
            return obj.__dict__
        else:
            return str(obj)

    def serialize_cur(self, cur: Any) -> List[Dict[str, Any]]:
        return [self.serialize_doc(doc) for doc in cur]

    def serialize_doc(self, doc: Dict[str, Any]) -> Dict[str, Any]:
        return json.loads(json.dumps(doc, default=self.default_serializer))

    def close(self) -> None:
        self.client.close()