"""
Agent definitions for the ADK deep-search pipeline.

Design:
  QueryPlanner (sequential step 1)
      -> ParallelResearch: WebSearcher | DocSearcher | KBSearcher  (run concurrently)
          -> Synthesizer (sequential step 3)
              -> Validator (sequential step 4)

State flows forward through `output_key`; each agent reads the previous
agent's output from session state using {placeholder} references.
"""

from google.adk.agents import LlmAgent, SequentialAgent, ParallelAgent

from tools import web_search, doc_search, kb_search

GEMINI_MODEL = "gemini-2.0-flash"

# --- Step 1: plan the research (sequential; everything depends on this) ---
query_planner = LlmAgent(
    name="QueryPlanner",
    model=GEMINI_MODEL,
    instruction=(
        "You are a research planner. Given the user's question, break it into "
        "2-4 focused sub-queries and note which source (web, documents, "
        "knowledge base) is best for each. Return a short, structured plan."
    ),
    output_key="plan",
)

# --- Step 2: independent retrieval, run in PARALLEL (no cross-dependency) ---
web_searcher = LlmAgent(
    name="WebSearcher",
    model=GEMINI_MODEL,
    instruction=(
        "Using the plan in {plan}, call web_search for the web-relevant "
        "sub-queries and summarize what you find with sources."
    ),
    tools=[web_search],
    output_key="web_results",
)

doc_searcher = LlmAgent(
    name="DocSearcher",
    model=GEMINI_MODEL,
    instruction=(
        "Using the plan in {plan}, call doc_search for document-relevant "
        "sub-queries and summarize the matching passages."
    ),
    tools=[doc_search],
    output_key="doc_results",
)

kb_searcher = LlmAgent(
    name="KBSearcher",
    model=GEMINI_MODEL,
    instruction=(
        "Using the plan in {plan}, call kb_search for factual/structured "
        "sub-queries and summarize the records returned."
    ),
    tools=[kb_search],
    output_key="kb_results",
)

parallel_research = ParallelAgent(
    name="ParallelResearch",
    sub_agents=[web_searcher, doc_searcher, kb_searcher],
)

# --- Step 3: synthesize (sequential; needs all retrieval done) ---
synthesizer = LlmAgent(
    name="Synthesizer",
    model=GEMINI_MODEL,
    instruction=(
        "Combine the findings from {web_results}, {doc_results}, and "
        "{kb_results} into a single, well-organized answer to the user's "
        "question. Attribute each claim to its source. Do not invent facts."
    ),
    output_key="draft",
)

# --- Step 4: validate + ground (sequential; needs the draft) ---
validator = LlmAgent(
    name="Validator",
    model=GEMINI_MODEL,
    instruction=(
        "Review the draft in {draft}. Flag any claim not supported by the "
        "retrieved sources, remove or caveat it, ensure every key statement "
        "has a citation, and return the final grounded report."
    ),
    output_key="final_report",
)

# --- Full pipeline: sequential outer flow wrapping the parallel step ---
deep_search_pipeline = SequentialAgent(
    name="DeepSearchPipeline",
    sub_agents=[query_planner, parallel_research, synthesizer, validator],
)

root_agent = deep_search_pipeline
