import sys
from dotenv import load_dotenv

from langchain_core.messages import HumanMessage

from .state import ResearchState
from .graph import build_research_graph

load_dotenv()


def run_cli():
    if len(sys.argv) < 2:
        print("Usage: python -m src.main \"Your research question here\"")
        sys.exit(1)

    user_query = sys.argv[1]

    app = build_research_graph()

    # Initial state
    initial_state: ResearchState = {
        "messages": [HumanMessage(content=user_query)],
        "research_notes": [],
    }

    final_state = app.invoke(initial_state)

    # Find the last assistant message (our report)
    from langchain_core.messages import AIMessage

    report_msg = None
    for msg in reversed(final_state["messages"]):
        if isinstance(msg, AIMessage):
            report_msg = msg
            break

    if report_msg is None:
        print("No assistant report generated.")
        sys.exit(1)

    print("\n=== Deep Research Report ===\n")
    print(report_msg.content)


if __name__ == "__main__":
    run_cli()
