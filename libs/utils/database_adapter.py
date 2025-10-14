from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional, Tuple, Union

class DatabaseAdapter(ABC):
    
    @abstractmethod
    def create(self, data: Dict[str, Any]) -> Any:
        pass

    @abstractmethod
    def create_many(self, data_list: List[Dict[str, Any]]) -> List[Any]:
        pass

    @abstractmethod
    def fetch(
        self,
        _filter: Dict[str, Any] = {},
        projection: Optional[List[str]] = None,
        exclude: bool = True,
        skip: int = 0,
        limit: int = 0,
        sort: List[Tuple[str, Union[int, str]]] = [],
        **kwargs
    ) -> List[Dict[str, Any]]:
        pass

    @abstractmethod
    def fetch_one(
        self,
        _filter: Dict[str, Any] = {},
        projection: Optional[List[str]] = None,
        exclude: bool = True,
        **kwargs
    ) -> Optional[Dict[str, Any]]:
        pass

    @abstractmethod
    def count(self, _filter: Dict[str, Any] = {}) -> int:
        pass

    @abstractmethod
    def update_one(self, query_filter: Dict[str, Any], _fields: Dict[str, Any] = {}) -> int:
        pass

    @abstractmethod
    def update_many(self, query_filter: Dict[str, Any], _fields: Dict[str, Any] = {}) -> int:
        pass

    @abstractmethod
    def delete_one(self, _query: Dict[str, Any] = {}) -> int:
        pass

    @abstractmethod
    def delete_many(self, _query: Dict[str, Any] = {}) -> int:
        pass

    @abstractmethod
    def exists(self, _filter: Dict[str, Any]) -> bool:
        pass

    @abstractmethod
    def close(self) -> None:
        pass