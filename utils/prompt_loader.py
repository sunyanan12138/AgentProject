"""
提示词加载工具
"""
from utils.config_handler import prompts_config
from utils.path_tool import get_absolute_path
from utils.logger_handler import logger
def load_system_prompt():
   try:
       system_prompt_path = get_absolute_path(prompts_config["main_prompt_path"])

   except KeyError as e:
      logger.error(f"[load_system_prompt]在yaml配置中没有main_prompt_path配置项")
      raise  e

   try:
      return open(system_prompt_path, "r", encoding="utf-8").read()

   except FileNotFoundError as e:
       logger.error(f"[load_system_prompt]在{system_prompt_path}中找不到文件")
       raise e


def load_rag_prompt():
   try:
       rag_prompt_path = get_absolute_path(prompts_config["rag_summarize_prompt_path"])

   except KeyError as e:
      logger.error(f"[load_rag_prompt]在yaml配置中没有rag_summarize_prompt_path配置项")
      raise  e

   try:
       return open(rag_prompt_path, "r", encoding="utf-8").read()

   except FileNotFoundError as e:
       logger.error(f"[load_rag_prompt]在{rag_prompt_path}中找不到文件")
       raise e
def load_report_prompt():
   try:
       report_path = get_absolute_path(prompts_config["report_prompt_path"])

   except KeyError as e:
      logger.error(f"[load_system_prompt]在yaml配置中没有report_prompt_path配置项")
      raise  e

   try:
       return open(report_path, "r", encoding="utf-8").read()

   except FileNotFoundError as e:
       logger.error(f"[load_report_prompt]在{report_path}中找不到文件")
       raise e

if __name__ == '__main__':
    print(load_report_prompt())
