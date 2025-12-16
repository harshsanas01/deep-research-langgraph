from typing import List

from pydantic import BaseModel
from dotenv import load_dotenv
from .tools import get_tavily_tool
from langchain_openai import ChatOpenAI
from langchain_core.messages import (
    HumanMessage,
    AIMessage,
    SystemMessage,
)

from .state import ResearchState
from .tools import get_tavily_tool

load_dotenv()

# Shared models
llm_planner = ChatOpenAI(
    model="gpt-4o-mini",   # or another model you prefer
    temperature=0.3,
)

llm_writer = ChatOpenAI(
    model="gpt-4o-mini",
    temperature=0.4,
)


class SearchPlan(BaseModel):
    """Structured output for planner."""
    queries: List[str]


def planner_node(state: ResearchState) -> ResearchState:
    """
    Takes the latest user message and turns it into a small set of search queries.
    """
    messages = state["messages"]
    user_msg = messages[-1]   # assume last message is the user query

    system_prompt = (
        "You are a research planner. Given a user question, "
        "produce 3 to 6 focused web search queries that will help answer it. "
        "Queries should be specific, diverse, and non-overlapping."
    )

    plan_llm = llm_planner.with_structured_output(SearchPlan)
    plan = plan_llm.invoke(
        [
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_msg.content),
        ]
    )

    # Optionally store this as an AI message in the conversation
    plan_msg = AIMessage(
        content="Planned search queries:\n" + "\n".join(f"- {q}" for q in plan.queries)
    )
    messages.append(plan_msg)

    # Slight hack: we store the queries temporarily as a single research_notes entry
    # or you could add a dedicated field in the state
    state["research_notes"].append(
        "PLANNER_QUERIES::" + " || ".join(plan.queries)
    )

    return state


def search_node(state):
    tool = get_tavily_tool()

    query_blob = [x for x in state["research_notes"] if x.startswith("PLANNER_QUERIES::")][-1]
    queries = query_blob.replace("PLANNER_QUERIES::", "").split("||")

    all_notes = []

    for idx, q in enumerate(queries, start=1):
        result = tool.invoke(q)

        all_notes.append(f"# Search {idx}: {q}")

        # NEW TAVILY TOOL RETURNS STRING OR LIST OF STRINGS
        if isinstance(result, list):
            for r in result:
                all_notes.append(f"- {r}")
        else:
            all_notes.append(f"- {result}")

    merged_notes = "\n".join(all_notes)

    state["research_notes"].append("SEARCH_SUMMARY::\n" + merged_notes)
    state["messages"].append(AIMessage(content="Web searches completed successfully."))

    return state



def writer_node(state: ResearchState) -> ResearchState:
    """
    Uses the collected research notes to write a grounded report.
    The report is added as an assistant message to `messages`.
    """
    messages = state["messages"]

    user_msg = None
    for msg in reversed(messages):
        if isinstance(msg, HumanMessage):
            user_msg = msg
            break

    if user_msg is None:
        raise RuntimeError("No user message found in messages")

    # Collect search notes
    summaries = [
        note.replace("SEARCH_SUMMARY::", "").strip()
        for note in state["research_notes"]
        if note.startswith("SEARCH_SUMMARY::")
    ]

    research_context = "\n\n".join(summaries) if summaries else "No web search context available."

    system_prompt = (
        "You are a deep research assistant. Write a detailed, well structured report "
        "that answers the user's question using the research context provided.\n\n"
        "Requirements:\n"
        "- Start with a brief executive summary.\n"
        "- Then use clear section headings, bullet points where helpful, and short paragraphs.\n"
        "- Explicitly reference facts to the research context, but do not fabricate URLs.\n"
        "- If evidence is weak or mixed, say so clearly.\n"
    )

    final_messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(
            content=(
                f"User question:\n{user_msg.content}\n\n"
                f"Research context (web search results):\n{research_context}"
            )
        ),
    ]

    report = llm_writer.invoke(final_messages)

    # Append final report as an assistant message in the main conversation
    state["messages"].append(AIMessage(content=report.content))

    return state
