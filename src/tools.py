import os
from dotenv import load_dotenv
from langchain_tavily import TavilySearch

load_dotenv()

def get_tavily_tool() -> TavilySearch:
    api_key = os.getenv("TAVILY_API_KEY")
    if not api_key:
        raise RuntimeError("TAVILY_API_KEY is not set in environment")

    tool = TavilySearch(max_results=5)
    return tool
