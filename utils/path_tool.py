"""
为整个工程提供统一的绝对路径
"""
import os
# 获取项目路径
def get_project_path():
    """
    获取项目路径
    :return:
    """
    # 获取当前文件的绝对路径
    current_path = os.path.abspath(__file__)
    # 获取当前文件所在的目录
    parent_path = os.path.dirname(current_path)
    # 获取父目录的父目录,给
    project_path = os.path.dirname(parent_path)
    return project_path

#获取绝对路径
def get_absolute_path(file_path:str)->str:
    """
    获取绝对路径
    :rtype: str
    :param file_path: 相对路径
    :return: 绝对路径
    """
    # 获取项目路径
    project_path = get_project_path()
    # 拼接绝对路径
    absolute_path = os.path.join(project_path, file_path)
    return absolute_path


if __name__ == '__main__':
    print(get_project_path())
    print(get_absolute_path('config/config.yaml'))