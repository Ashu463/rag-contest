from backend.retrieval import retrieve
from backend.reranker import rerank

RETRIEVE_INFORMATION_TOOL = {
    "type": "function",
    "function": {
        "name": "retrieve_information",
        "description": "Search the document corpus for passages relevant to a query.",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "The search query to look up relevant passages for.",
                }
            },
            "required": ["query"],
        },
    },
}


def call_tool(name: str, arguments: dict) -> str:
    if name != "retrieve_information":
        raise ValueError(f"Unknown tool: {name}")

    query = arguments["query"]
    candidates = retrieve(query, top_k=10)
    if not candidates:
        return "No relevant information found."

    reranked = rerank(query, candidates, top_k=3)
    return "\n\n---\n\n".join(candidate["text"] for candidate in reranked)
