# -*- coding: utf-8 -*-
"""
@Time    : 2026/3/9,18:58
@Author  : xcx
@File    : rag_service.py
@Describe: 总结服务类：用户提问 -> 搜索参考资料 -> 将提问和参考资料提交给模型 -> 让模型总结回复
"""
from langchain_core.documents import Document
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import PromptTemplate

from model.factory import chat_model
from rag.vector_store import VectorStoreService
from utils.prompt_loader import load_rag_prompt


class RagSummarizeService(object):
    def __init__(self):
        self.vector_store = VectorStoreService()
        self.retriever = self.vector_store.get_retriever()
        self.prompt_text = load_rag_prompt()
        self.prompt_template = PromptTemplate.from_template(self.prompt_text)
        self.model = chat_model
        self.chain = self._init_chain()

    def rag_summarize(self, query: str) -> str:
        context_docs = self.retriever_docs(query)
        context = ""
        counter = 0
        for doc in context_docs:
            counter += 1
            context += f"参考资料{counter}：参考资料：{doc.page_content} | 参考元数据：{doc.metadata}\n"

        return self.chain.invoke(
            {
                "input": query,
                "context": context,
            }
        )

    def _init_chain(self):
        chain = self.prompt_template | self.model | StrOutputParser()
        return chain

    # 检索文档
    def retriever_docs(self, query: str) -> list[Document]:
        return self.retriever.invoke(query)


if __name__ == "__main__":
    rag_service = RagSummarizeService()
    print(rag_service.rag_summarize("小户型适合哪种扫地机器人？"))
