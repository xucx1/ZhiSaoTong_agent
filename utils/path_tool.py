# -*- coding: utf-8 -*-
"""
@Time    : 2026/3/8,21:42
@Author  : xcx
@File    : path_tool.py
@Describe: 
"""
import os

def get_project_root() -> str:
    # return os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir))
    # 当前文件的绝对路径
    current_file = os.path.abspath(__file__)
    # 获取工程的根目录，先获取文件所在的文件夹的绝对路径
    current_dir = os.path.dirname(current_file)
    # 获取工程根目录
    project_dir = os.path.dirname(current_dir)
    return project_dir


def get_abs_path(relative_path: str) -> str:
    """
    传入相对路径，得到绝对路径
    :param relative_path:相对路径
    :return: 绝对路径
    """
    return os.path.join(get_project_root(), relative_path)