import logging
import os
import datetime
from utils.path_tool import get_absolute_path

#日志保存的根目录
LOG_PATH = get_absolute_path("logs")

#确保目录存在
os.makedirs(LOG_PATH, exist_ok=True)

#日志的配置格式
DEFAULT_LOG_Formatter=logging.Formatter(
    fmt="%(asctime)s - %(name)s - %(levelname)s -%(filename)s:%(lineno)d - %(message)s"
)

def get_logger(
        name:str="agent",
        level:int=logging.INFO,
        log_file:str=None,
        log_file_level:int=logging.DEBUG,


)->logging.Logger:
    logger=logging.getLogger(name)
    logger.setLevel(logging.DEBUG)

    #避免重复添加handler
    if logger.handlers:
        return logger

    #控制台Handler
    console_handler=logging.StreamHandler()
    console_handler.setFormatter(DEFAULT_LOG_Formatter)
    console_handler.setLevel(level)
    logger.addHandler(console_handler)

    #文件Handler
    if not log_file:
        log_file=os.path.join(LOG_PATH,f"{name}_{datetime.datetime.now().strftime('%Y-%m-%d')}.log")

    file_handler=logging.FileHandler(log_file,encoding="utf-8")
    file_handler.setLevel(log_file_level)
    file_handler.setFormatter(DEFAULT_LOG_Formatter)
    logger.addHandler(file_handler)

    return logger

#快捷获取日志器
logger=get_logger()

if __name__ == '__main__':
    logger.info(" world")
    logger.error("hello world")
