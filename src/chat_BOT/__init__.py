from dataclasses import dataclass
import pymongo
from qdrant_client import QdrantClient
import yaml
from dacite import from_dict


@dataclass
class Gemini:
    api_key: str


@dataclass
class Mongo:
    uri: str

    def get_connections(self):
        return pymongo.MongoClient(self.uri)


# for vector store
@dataclass
class Qdrantdb:
    host: str
    port: int

    def get_connections(self):
        return QdrantClient(host=self.host, port=self.port)


@dataclass
class Fastapi:
    host: str
    port: int
    workers: int


@dataclass
class Configurations:
    gemini: Gemini
    mongo: Mongo
    fastapi: Fastapi
    qdrant: Qdrantdb


_config = None


def load_config() -> Configurations:
    global _config
    if _config is not None:
        return _config

    with open("config.yaml", "r") as f:
        config = yaml.safe_load(f)
        _config = from_dict(data_class=Configurations, data=config)
        return _config
