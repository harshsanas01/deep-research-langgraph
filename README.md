# Deep Research Agent with LangGraph

This repository implements a **Deep Research Agent** built using **LangGraph**.  
The agent accepts a natural language research question, performs **real web searches**, and generates a **structured research report grounded in those sources**.

The goal of this project is to demonstrate how research can be modeled as a **stateful, multi-step process** rather than a single LLM call.

---

## Overview

Large language models are powerful but unreliable when asked complex, factual questions without grounding. This project addresses that limitation by explicitly modeling the research workflow:

1. **Planning** what information to search for
2. **Searching** the web using a real search API
3. **Synthesizing** the collected evidence into a coherent report

Each step is represented as a node in a LangGraph state machine.

---

## Architecture

The agent is implemented as a LangGraph with the following nodes:

User Query
↓
Planner Node
↓
Search Node
↓
Writer Node
↓
Final Research Report



### State

The graph operates over a shared state:

- `messages`: Conversation history, including the user query and final report
- `research_notes`: Intermediate research artifacts such as search queries and web results

This design makes the agent transparent, debuggable, and easy to extend.

---

## Node Descriptions

### Planner Node
- Takes the user’s research question
- Uses an LLM to generate multiple focused web search queries
- Ensures broad and non-overlapping coverage of the topic

### Search Node
- Executes live web searches using the Tavily Search API
- Collects summaries of relevant web results
- Stores all retrieved context in the graph state

### Writer Node
- Synthesizes the collected research into a structured report
- Produces an executive summary, technical sections, limitations, and conclusion
- Grounds the output strictly in the retrieved web context

---

## Technology Stack

- **LangGraph**: State management and agent orchestration
- **LangChain**: LLM abstractions
- **OpenAI API**: Language model for planning and synthesis
- **Tavily Search API**: Live web search
- **Python**: Core implementation

---

## Setup Instructions

1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/deep-research-langgraph.git
cd deep-research-langgraph

2. Create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate

3. Install dependencies
pip install -r requirements.txt

4. Configure environment variables
Create a .env file using the provided example:
OPENAI_API_KEY=your_openai_api_key
TAVILY_API_KEY=your_tavily_api_key

Make sure .env is not committed to version control.
Running the Agent

You can run the research agent from the command line:
python -m src.main "How is AI used to optimize electric vehicle charging infrastructure?"

The agent will:

1.Plan relevant search queries

2.Perform live web searches

3.Generate a structured research report

4.Print the final report to stdout


Example Output:

The generated report includes:
Executive summary
Sectioned technical analysis
Discussion of challenges and limitations
Conclusion grounded in real web data