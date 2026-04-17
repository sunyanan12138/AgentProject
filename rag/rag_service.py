"""
总结服务类：用户提问，搜索参考资料，将提问和参考资料提交给模型，让模型总结和回复
"""
from langchain_core.output_parsers import StrOutputParser
from rag.vector_store import VectorStoreService
from utils.prompt_loader import load_rag_prompt
from langchain_core.prompts import PromptTemplate
from model.factory import   chat_model
from langchain_core.documents import Document

class SummarizeService:
    def __init__(self):
        self.vector_store = VectorStoreService()
        self.retriever = self.vector_store.get_retriever()
        self.prompt_text =load_rag_prompt()
        self.prompt_template =PromptTemplate.from_template(self.prompt_text)
        self.model =chat_model
        self.chain=self._init_chain()
    def _init_chain(self):
        chain=self.prompt_template|self.model|StrOutputParser ()
        return chain
    #检索文档
    def retriever_docs(self,question:str)->list[Document]:
        return self.retriever.invoke(question)

    def summarize(self,question:str)->str:
        docs=self.retriever_docs(question)
        context=""
        counter=0
        for doc in docs:
            counter+=1
            context+=f"【参考资料{counter}】：参考资料内容： {doc.page_content}| 参考元数据 ：{doc.metadata}\n"
            # print(question)
        res= self.chain.invoke(
            {
                "input":question,
                "context":context
            }
        )
        # print(res)
        return res


if __name__ == '__main__':
    ss=SummarizeService()
    print(ss.summarize("小户型适合哪些扫地机器人"))