from abc import ABC, abstractmethod
from typing import Optional
from langchain_core.embeddings import  Embeddings
from langchain_community.chat_models.tongyi import ChatTongyi,BaseModel
from langchain_community.embeddings import DashScopeEmbeddings

from utils.config_handler import rag_config
class BaseModelFactory(ABC):
    @staticmethod
    @abstractmethod
    def generator()->Optional[Embeddings | BaseModel]:
        pass

class ChatModelFactory(BaseModelFactory):
    @staticmethod
    def generator()->Optional[Embeddings | BaseModel]:
        return ChatTongyi(
            model=rag_config["chat_model_name"]
        )

class EmbeddingModelFactory(BaseModelFactory):
    @staticmethod
    def generator()->Optional[Embeddings | BaseModel]:
        return DashScopeEmbeddings(
            model=rag_config["embedding_model_name"]
        )

chat_model=ChatModelFactory.generator()
embedding_model=EmbeddingModelFactory.generator()

