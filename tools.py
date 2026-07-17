"""
Retrieval tools for the deep-search agents.

These are MOCKED so the pipeline runs end to end without external keys.
In production, replace each function body with a real connector, e.g.:
  - web_search  -> a web search API (Serper, Tavily, Google CSE)
  - doc_search  -> Vertex AI Vector Search / FAISS over your documents
  - kb_search   -> an MCP tool server querying BigQuery / a knowledge base
The function signatures and docstrings are what the LLM agent uses to
decide when and how to call the tool, so keep them clear.
"""


def web_search(query: str) -> dict:
    """Search the public web for a query and return top results.

    Args:
        query: The natural-language search query.

    Returns:
        A dict with a 'source' label and a list of 'results' (title + snippet).
    """
    # TODO: replace with a real web search API call.
    return {
        "source": "web",
        "results": [
            {"title": f"Web result for '{query}'",
             "snippet": "Mock snippet. Wire in a real search API here."},
        ],
    }


def doc_search(query: str) -> dict:
    """Semantic search over an internal document corpus (vector search).

    Args:
        query: The natural-language query to embed and match.

    Returns:
        A dict with a 'source' label and matching document chunks.
    """
    # TODO: replace with Vertex AI Vector Search / FAISS retrieval.
    return {
        "source": "documents",
        "results": [
            {"title": f"Doc match for '{query}'",
             "snippet": "Mock document chunk. Wire in vector search here."},
        ],
    }


def kb_search(query: str) -> dict:
    """Structured lookup against a knowledge base / warehouse (e.g. BigQuery).

    Args:
        query: The question to answer from structured records.

    Returns:
        A dict with a 'source' label and structured rows.
    """
    # TODO: replace with an MCP tool server call to BigQuery / Spanner.
    return {
        "source": "knowledge_base",
        "results": [
            {"record": f"KB row relevant to '{query}'",
             "value": "Mock value. Wire in BigQuery via MCP here."},
        ],
    }
