import os

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

load_dotenv()



def get_llm():
    llm = ChatOpenAI(
        model="qwen3-max-2026-01-23",
        api_key=os.getenv("DASHSCOPE_API_KEY"),
        base_url=os.getenv("DASHSCOPE_BASE_URL")
    )

    return llm

