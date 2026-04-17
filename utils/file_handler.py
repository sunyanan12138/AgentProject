import os,hashlib
from utils.logger_handler import logger
from  langchain_core.documents import Document
from  langchain_community.document_loaders import TextLoader,PyPDFLoader
import re
#获取文件的md5值的十六进制字符串
def get_file_md5_hex(file_path:str)->str:
    if not os.path.exists(file_path):
        logger.error(f"文件不存在:{file_path}")
        return None
    if not os.path.isfile(file_path):
        logger.error(f"不是文件:{file_path}")
        return None
    md5_obj=hashlib.md5()

    chunk_size=1024*4 #4KB分片，避免文件过大内存爆炸
    try:
        with open(file_path,"rb") as f:#rb,必须二进制读取
            while chunk :=f.read(chunk_size):
                md5_obj.update(chunk)
                """
                chunk=f.read(chunk_size)
                while chunk:
                    chunk=f.read(chunk_size)
                    md5_obj.update(chunk)
                """
                md5_hex=md5_obj.hexdigest()
                return md5_hex

    except Exception as e:
        logger.error(f"获取文件{file_path}的md5值失败:{e}")
        return None

def listdir_with_allowed_type(dir_path:str,allowed_types:tuple[str]):
    """
    列出指定目录下的所有文件，并筛选出指定类型的文件
    :param dir_path:
    :param allowed_types:
    :return:
    """
    file_list=[]
    if not os.path.exists(dir_path):
        logger.error(f"目录不存在:{dir_path}")
        return allowed_types
    for f in os.listdir(dir_path):
        if f.endswith(allowed_types):
            file_list.append(os.path.join(dir_path,f))

    return tuple(file_list)



def pdf_loader(file_path:str,password=None)->list[ Document]:
    try:
        loader = PyPDFLoader(file_path)
        return loader.load()
    except Exception as e:
        logger.error(f"加载PDF文件{file_path}失败:{e}")
        return []

def txt_loader(file_path:str)->list[ Document]:
    try:
        loader = TextLoader(file_path, encoding='utf-8')
        return loader.load()
    except UnicodeDecodeError:
        try:
            loader = TextLoader(file_path, encoding='gbk')
            return loader.load()
        except Exception as e:
            logger.error(f"加载TXT文件{file_path}失败:{e}")
            return []
    except Exception as e:
        logger.error(f"加载TXT文件{file_path}失败:{e}")
        return []
def clean_text(text: str) -> str:
    """做轻量文本清洗，统一空白、换行和 BOM。"""
    if not text:
        return ""

    cleaned = text.replace("\ufeff", "").replace("\u3000", " ")
    cleaned = cleaned.replace("\r\n", "\n").replace("\r", "\n")
    cleaned = re.sub(r"[ \t]+", " ", cleaned)
    cleaned = re.sub(r" *\n *", "\n", cleaned)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
    return cleaned.strip()