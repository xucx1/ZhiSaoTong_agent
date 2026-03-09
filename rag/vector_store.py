# -*- coding: utf-8 -*-
"""
@Time    : 2026/3/9,11:37
@Author  : xcx
@File    : vector_store.py
@Describe: 
"""
import os

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from utils.config_handler import chroma_config
from model.factory import embedding_model
from utils.file_handle import txt_loader, pdf_loader, listdir_with_allowed_type, get_file_md5_hex
from utils.logger_handler import logger
from utils.path_tool import get_abs_path


class VectorStoreService:
    def __init__(self):
        self.vector_store = Chroma(
            collection_name=chroma_config["collection_name"],
            embedding_function=embedding_model,
            persist_directory=chroma_config["persist_directory"],
        )
        self.spliter = RecursiveCharacterTextSplitter(
            chunk_size=chroma_config["chunk_size"],
            chunk_overlap=chroma_config["chunk_overlap"],
            separators=chroma_config["separators"],
            length_function=len
        )

    def get_retriever(self):
        return self.vector_store.as_retriever(search_kwargs={"k": chroma_config["k"]})

    def load_document(self):
        """
        从数据文件夹内读取数据，转为向量存入数据库
        同时要计算文件的md5去重
        :return: None
        """
        def check_md5_hex(md5_for_check: str):
            if not os.path.exists(get_abs_path(chroma_config["md5_hex_store"])):
                # 创建文件
                open(get_abs_path(chroma_config["md5_hex_store"]), "w", encoding="utf-8").close()
                return False    # md5没处理过
            else:
                # 文件存在，读文件 .readlines() 的作用是一次性读取文件的所有内容，并将每一行作为一个字符串存入一个列表中。
                with open(get_abs_path(chroma_config["md5_hex_store"]), "r", encoding="utf-8") as f:
                    for line in f.readlines():
                        line = line.strip()
                        if line == md5_for_check:
                            return True # md5处理过

                    return False    # md5没处理过

        def save_md5_hex(md5_for_save: str):
            """将传入的md5字符串，记录到文件内保存"""
            with open(get_abs_path(chroma_config["md5_hex_store"]), "a", encoding="utf-8") as f:
                f.write(md5_for_save + '\n')

        def get_file_document(read_path: str):
            if read_path.endswith(".txt"):
                return txt_loader(read_path)
            if read_path.endswith(".pdf"):
                return pdf_loader(read_path)
            return []

        # 返回类型是list[str]??存储合法的文件路径
        allow_files_path = listdir_with_allowed_type(
            get_abs_path(chroma_config["data_path"]),
            tuple(chroma_config["allow_knowledge_file_type"])
        )
        for path in allow_files_path:
            # 获取文件的md5
            md5_hex = get_file_md5_hex(path)

            if check_md5_hex(md5_hex):
                logger.info(f"[加载知识库]{path}内容已存在知识库内，跳过")
                continue
            try:
                documents: list[Document] = get_file_document(path)
                if not documents:
                    logger.warning(f"[加载知识库]{path}内没有有效文本内容，跳过")
                    continue
                split_documents: list[Document] = self.spliter.split_documents(documents)
                if not split_documents:
                    logger.warning(f"[加载知识库]{path}分片后没有有效文本内容，跳过")
                    continue

                # 将数据加载到知识库中
                self.vector_store.add_documents(split_documents)
                save_md5_hex(md5_hex)
                logger.info(f"[加载知识库]{path}文件内容已上传到知识库")
            except Exception as e:
                # exc_info=True 会在日志文件中记录详细的报错堆栈；exc_info=False 仅记录报错信息本身
                logger.error(f"[加载知识库]{path}加载失败：{str(e)}", exc_info=True)
                continue

if __name__ == '__main__':
    vs = VectorStoreService()
    vs.load_document()
    retriever = vs.get_retriever()
    res = retriever.invoke("扫地")
    for item in res:
        print(item.page_content)
        print("="*20)
