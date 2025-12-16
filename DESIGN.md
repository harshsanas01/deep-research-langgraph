# DESIGN

## Overview

The goal of this project was to design and implement a **deep research agent** that goes beyond a single large language model call. Instead of directly answering a user query, the system explicitly models research as a **multi-step, stateful process** that includes planning, evidence gathering, and synthesis.

The agent accepts a natural language research question, performs live web searches, and produces a structured research report grounded in those sources. The core design focus was **reducing hallucination**, **improving factual grounding**, and **making intermediate reasoning observable**.

LangGraph was chosen as the orchestration framework because research workflows naturally involve multiple steps, shared state, and clear transitions between phases.

---

## Design Goals

The primary goals that guided the design were:

1. **Grounded Outputs**  
   Ensure that the final response is based on real web data rather than the model’s internal knowledge.

2. **Explicit Reasoning Steps**  
   Separate planning, searching, and writing into distinct stages to mirror how a human researcher works.

3. **State Transparency**  
   Make intermediate artifacts (search queries, search results) visible and inspectable.

4. **Extensibility**  
   Enable future enhancements such as looping, retries, citation extraction, or evaluation without rewriting the system.

---

## High-Level Architecture

The system is implemented as a LangGraph state machine with the following linear flow:

User Query
↓
Planner Node
↓
Search Node
↓
Writer Node
↓
Final Research Report


Each node is responsible for a single well-defined task and operates over a shared state.

---

## State Design

The graph operates over a single shared state object:

ResearchState = {
    messages: List[BaseMessage],
    research_notes: List[str]
}

## messages

1.Contains the full conversation history

2.Includes the initial user query

3.Includes the final assistant-generated research report

4.Satisfies the requirement that the system be message-driven

## research_notes

Stores intermediate artifacts such as:

1.Planned search queries

2.Web search summaries

Allows inspection and debugging of the research process

Decouples raw evidence from conversational output

This separation ensures that the LLM used for synthesis does not lose access to factual context as the conversation grows.

## Node Design

# Planner Node

Purpose: Decide what information needs to be gathered.

The planner node takes the user’s natural language question and uses an LLM to generate multiple focused web search queries. Instead of relying on a single query, the planner produces several queries that cover different aspects of the topic.

This improves coverage and reduces the chance of missing important perspectives.

Key design decisions:

Use structured output to ensure predictable query generation

Limit the number of queries to avoid unnecessary API calls

Store queries in the shared state for transparency

# Search Node

Purpose: Ground the agent in real-world information.

The search node executes live web searches using the Tavily Search API. The results are collected as plain text summaries and stored in the state without interpretation.

Key design decisions:

Treat search results as raw evidence

Avoid summarization or rewriting at this stage

Keep search logic isolated from synthesis logic

This ensures that factual grounding happens before any generative step.

# Writer Node

Purpose: Synthesize evidence into insight.

The writer node receives:

The original user question

The collected web search results

It then produces a structured research report with:

An executive summary

Thematic sections

Discussion of limitations

A concluding synthesis

The writer is explicitly instructed to rely only on the provided research context, reducing hallucination risk.

# What Worked Well

Explicit separation of planning, searching, and writing

Clear state management using LangGraph

Grounding responses in live web data

Simple linear graph that is easy to reason about

Clean CLI interface for testing and iteration

This structure made failures easy to diagnose and reduced unexpected model behavior.

# What Did Not Work Well

Early versions relied on deprecated search APIs, requiring migration

Search result formats varied between API versions

Environment management required careful isolation (virtualenv vs conda)

These issues influenced the decision to keep search logic minimal and defensive.

# Known Limitations

The agent performs a single research pass without iteration

No explicit citation formatting or source ranking

No confidence scoring for claims

No automated evaluation of output quality

Linear execution without branching or retries

These limitations were accepted to keep the core architecture simple and focused.

# Future Improvements

If given more time, the following enhancements would be prioritized:

Iterative research loops when evidence is insufficient

Citation extraction and formatting

Evidence quality scoring

Support for multiple search providers

LangSmith tracing and visualization

Automated factuality evaluation

The current design intentionally leaves room for these features without requiring architectural changes.

# Summary

This project demonstrates how a large language model can be transformed into a research assistant by explicitly modeling planning, evidence gathering, and synthesis as separate steps. By using LangGraph and real web search, the system produces grounded, structured research outputs while remaining transparent and extensible.

The focus was not on building a maximal system, but on building a clear, correct, and explainable foundation for deep research agents.