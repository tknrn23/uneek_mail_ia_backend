from abc import ABC, abstractmethod
from typing import Iterable, Literal
from fastapi import APIRouter

HTTPMethod = Literal["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS", "HEAD"]


class AppController(ABC):
    def __init__(self, router_prefix: str, tags: str):
        self.router = APIRouter(prefix=router_prefix, tags=[tags])

    def register_router(
            self,
            path: str,
            endpoint,
            methods: Iterable[HTTPMethod],
    ):
        self.router.add_api_route(
            path=path,
            endpoint=endpoint,
            methods=list(methods)
        )

    @abstractmethod
    def register_all_routes(self):
        pass
