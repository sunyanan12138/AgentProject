import os
from langchain_chroma import Chroma
from utils.path_tool import get_absolute_path
from utils.config_handler import chroma_config
from model.factory import embedding_model
from utils.logger_handler import logger
from utils.file_handler import txt_loader, pdf_loader, listdir_with_allowed_type,get_file_md5_hex
from langchain_text_splitters import RecursiveCharacterTextSplitter
from  langchain_core.documents import Document
class VectorStoreService:
    def __init__(self):
        self.vector_store = Chroma(
            collection_name=chroma_config["collection_name"],
            persist_directory=get_absolute_path(chroma_config["persist_directory"]),
            embedding_function=embedding_model,

        )
        self.spliter=RecursiveCharacterTextSplitter(
            chunk_size=chroma_config["chunk_size"],
            chunk_overlap=chroma_config["chunk_overlap"],
            separators=chroma_config["separators"],
            length_function=len
        )

    def get_retriever(self):
        return self.vector_store.as_retriever(search_kwargs={"k":chroma_config["k"]})

    def load_documents(self):


        def check_md5_hex(md5_for_check:str):
            if not os.path.exists(get_absolute_path(chroma_config["md5_hex_store"])):
                open(get_absolute_path(chroma_config["md5_hex_store"]),"w",encoding="utf-8").close()
                return False
            with open(get_absolute_path(chroma_config["md5_hex_store"]),"r",encoding="utf-8") as f:
                for line in f.readlines():
                    line = line.strip()
                    if line == md5_for_check:
                        return True
                return  False

        def save_md5_hex(md5_for_save:str):
           with open(get_absolute_path(chroma_config["md5_hex_store"]),"a",encoding="utf-8") as f:
               f.write(md5_for_save)
               f.write("\n")

        def get_file_documents(file_path:str):
           if file_path.endswith(".pdf"):
               return pdf_loader(file_path)
           elif file_path.endswith(".txt"):
               return txt_loader(file_path)
           else:
               logger.error(f"不支持的文件类型:{file_path}")
               return []

        allowed_file_path:list[str]= listdir_with_allowed_type(
            #读取的文件的绝对路径
           get_absolute_path(chroma_config["data_path"]),

           tuple(chroma_config["allow_knowledge_file_type"])

        )
        for path in allowed_file_path:
           md5_hex=get_file_md5_hex(path)
           if check_md5_hex(md5_hex):
               logger.info(f"文件{path}已经存在")
               continue
           try:
                documents:list[Document]=get_file_documents(path)
                if not documents:
                    logger.error(f"文件{path}没有内容")
                    continue
                split_documents:list[Document]=self.spliter.split_documents(documents)
                if not split_documents:
                    logger.error(f"[加载知识库]{path}分片后没有有效内容，跳过")
                    continue
                #将文件存入向量库中
                self.vector_store.add_documents(split_documents)
                save_md5_hex(md5_hex)
                logger.info(f"[加载知识库]{path}成功")
           except Exception as e:
                logger.error(f"[加载知识库]{path}加载失败：{e}")
                continue




if __name__ == '__main__':
    vs=VectorStoreService()

    vs.load_documents()

    retriever=vs.get_retriever()
    rs=retriever.invoke("迷路")
    for r in rs:
        print(r.page_content)
