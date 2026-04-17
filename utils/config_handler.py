"""
yaml
k:v
"""
import yaml
from utils.path_tool import get_absolute_path
import re

def load_rag_config(config_path:str=get_absolute_path("config/rag.yaml"),encoding:str="utf-8"):

    with open(config_path, 'r', encoding=encoding) as f:
        return yaml.load(f, Loader=yaml.FullLoader)

def load_chroma_config(config_path:str=get_absolute_path("config/chroma.yaml"),encoding:str="utf-8"):

    with open(config_path, 'r', encoding=encoding) as f:
        return yaml.load(f, Loader=yaml.FullLoader)

def load_prompts_config(config_path:str=get_absolute_path("config/prompts.yaml"),encoding:str="utf-8"):

    with open(config_path, 'r', encoding=encoding) as f:
        return yaml.load(f, Loader=yaml.FullLoader)

def load_agent_config(config_path:str=get_absolute_path("config/agent.yaml"),encoding:str="utf-8"):

    with open(config_path, 'r', encoding=encoding) as f:
        return yaml.load(f, Loader=yaml.FullLoader)


rag_config = load_rag_config()
chroma_config = load_chroma_config()
prompts_config=load_prompts_config()
agent_config=load_agent_config()

if __name__ == '__main__':
    print(rag_config["chat_model_name"])
