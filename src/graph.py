from langgraph.graph import END, StateGraph

from .state import ResearchState
from .nodes import planner_node, search_node, writer_node


def build_research_graph():
    graph = StateGraph(ResearchState)

    graph.add_node("planner", planner_node)
    graph.add_node("search", search_node)
    graph.add_node("writer", writer_node)

    graph.set_entry_point("planner")

    graph.add_edge("planner", "search")
    graph.add_edge("search", "writer")
    graph.add_edge("writer", END)

    app = graph.compile()
    return app
