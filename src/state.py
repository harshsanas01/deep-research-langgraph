from typing import List, TypedDict
from typing_extensions import Annotated
import operator

from langchain_core.messages import BaseMessage


class ResearchState(TypedDict):
    # Conversation history including:
    # - initial HumanMessage with user query
    # - intermediate assistant messages (planner, etc, if you want)
    # - final assistant message with the report
    messages: Annotated[List[BaseMessage], operator.add]

    # Raw textual notes from search results that will ground the report
    research_notes: Annotated[List[str], operator.add]
