<<<<<<< HEAD

=======
>>>>>>> d62be86c54b5340797a9278d59c8fed95341ba5d
from typing import TypedDict, Optional

from langgraph.graph import StateGraph, START, END
from langchain_groq import ChatGroq

from config import GROQ_API_KEY, LLM_MODEL
from src.query_understanding import understand_query, QueryDetails
from src.vectorstore import retrieve_documents


<<<<<<< HEAD
# 1. Define workflow state
=======
>>>>>>> d62be86c54b5340797a9278d59c8fed95341ba5d
class HRState(TypedDict):
    question: str
    employee_location: Optional[str]
    details: Optional[dict]
    documents: list
    answer: str
    sources: list


<<<<<<< HEAD
# 2. Initialize LLM
=======
>>>>>>> d62be86c54b5340797a9278d59c8fed95341ba5d
llm = ChatGroq(
    model=LLM_MODEL,
    temperature=0,
    api_key=GROQ_API_KEY,
)


<<<<<<< HEAD
# 3. Node: Understand employee query
def understand_node(state: HRState):

=======
def understand_node(state: HRState):
>>>>>>> d62be86c54b5340797a9278d59c8fed95341ba5d
    details = understand_query(
        state["question"],
        state.get("employee_location")
    )
<<<<<<< HEAD

    return {
        "details": details.model_dump()
    }


# 4. Conditional routing after query understanding
def check_location(state: HRState):

    if state["details"]["needs_clarification"]:
        return "clarification"

    return "retrieve"


# 5. Node: Retrieve relevant documents
def retrieve_node(state: HRState):

    details = QueryDetails.model_validate(state["details"])

    documents = retrieve_documents(
        state["question"],
        details
    )

    return {
        "documents": documents
    }


# 6. Conditional routing after retrieval
def check_documents(state: HRState):

    if not state["documents"]:
        return "no_documents"

    return "generate"


# 7. Node: Generate grounded answer

def generate_node(state: HRState):

    # Group retrieved chunks by PDF filename and page
=======
    return {"details": details.model_dump()}


def check_location(state: HRState):
    if state["details"]["needs_clarification"]:
        return "clarification"
    return "retrieve"


def retrieve_node(state: HRState):
    details = QueryDetails.model_validate(state["details"])
    documents = retrieve_documents(state["question"], details)
    return {"documents": documents}


def check_documents(state: HRState):
    if not state["documents"]:
        return "no_documents"
    return "generate"


def generate_node(state: HRState):
    # Group chunks by PDF filename and page. Keep every chunk in context,
    # but expose one source reference per unique document-page pair.
>>>>>>> d62be86c54b5340797a9278d59c8fed95341ba5d
    grouped_sources = {}

    for doc in state["documents"]:
        metadata = doc.metadata
<<<<<<< HEAD

        filename = metadata.get("filename", "Unknown")
        page = metadata.get("page", "Unknown")

        # Convert zero-based page number to human-readable page number
        if isinstance(page, int):
            page += 1

        key = (filename, page)

        if key not in grouped_sources:
            grouped_sources[key] = []

        grouped_sources[key].append(doc.page_content)

    # Build context and unique source references
=======
        filename = metadata.get("filename", "Unknown")
        page = metadata.get("page", "Unknown")
        key = (filename, page)
        grouped_sources.setdefault(key, []).append(doc.page_content)

>>>>>>> d62be86c54b5340797a9278d59c8fed95341ba5d
    context_parts = []
    sources = []

    for i, ((filename, page), chunks) in enumerate(
        grouped_sources.items(), start=1
    ):
        sources.append({
            "id": i,
            "filename": filename,
            "page": page
        })

        combined_content = "\n".join(chunks)

        context_parts.append(f"""
Source [{i}]
Document: {filename}
Page: {page}
Content:
{combined_content}
""")

    context = "\n\n".join(context_parts)
<<<<<<< HEAD

=======
>>>>>>> d62be86c54b5340797a9278d59c8fed95341ba5d
    details = state["details"]

    prompt = f"""
You are an HR assistant for TechNova Solutions Pvt. Ltd.

Answer using ONLY the provided HR policy context.

Rules:
1. Never invent policy information or entitlements.
2. If the context does not answer the question, say so.
3. Consider both common and applicable location-specific policies.
4. Cite factual claims using source IDs such as [1] and [2].
5. Only cite sources that directly support your answer.
6. Keep the answer simple and concise.
<<<<<<< HEAD
=======
7. Policy PDFs do not contain individual employee usage or balance
   records unless such records are explicitly present in the context.
>>>>>>> d62be86c54b5340797a9278d59c8fed95341ba5d

Employee question:
{state["question"]}

Employee work location:
{details.get("location")}, {details.get("state")}

Policy context:
{context}

Answer:
"""

    response = llm.invoke(prompt)
<<<<<<< HEAD

=======
>>>>>>> d62be86c54b5340797a9278d59c8fed95341ba5d
    return {
        "answer": response.content,
        "sources": sources
    }


<<<<<<< HEAD

# 8. Node: Ask for location clarification
def clarification_node(state: HRState):

    question = state["question"].lower()

    if "delhi ncr" in question or "delhi-ncr" in question:
        answer = (
            "Delhi NCR covers multiple jurisdictions. "
            "Could you confirm your work location?\n\n"
            "1. Delhi\n"
            "2. Gurugram / Faridabad (Haryana)\n"
            "3. Noida / Ghaziabad (Uttar Pradesh)"
        )
    else:
        answer = (
            "Could you please clarify your work location? "
            "Please provide your city or state so I can "
            "retrieve the correct HR policy."
        )

    return {
        "answer": answer,
=======
def clarification_node(state: HRState):
    return {
        "answer": (
            "Could you please clarify your work location? "
            "Please provide your city or state so I can "
            "retrieve the correct HR policy."
        ),
>>>>>>> d62be86c54b5340797a9278d59c8fed95341ba5d
        "sources": []
    }


<<<<<<< HEAD
# 9. Node: Handle missing documents
def no_documents_node(state: HRState):

=======
def no_documents_node(state: HRState):
>>>>>>> d62be86c54b5340797a9278d59c8fed95341ba5d
    return {
        "answer": (
            "I couldn't find relevant information in the "
            "available HR policy documents. Please contact HR "
            "for confirmation."
        ),
        "sources": []
    }


<<<<<<< HEAD
# 10. Build LangGraph workflow
=======
>>>>>>> d62be86c54b5340797a9278d59c8fed95341ba5d
builder = StateGraph(HRState)

builder.add_node("understand", understand_node)
builder.add_node("retrieve", retrieve_node)
builder.add_node("generate", generate_node)
builder.add_node("clarification", clarification_node)
builder.add_node("no_documents", no_documents_node)

builder.add_edge(START, "understand")

builder.add_conditional_edges(
    "understand",
    check_location,
    {
        "clarification": "clarification",
        "retrieve": "retrieve"
    }
)

builder.add_conditional_edges(
    "retrieve",
    check_documents,
    {
        "no_documents": "no_documents",
        "generate": "generate"
    }
)

builder.add_edge("generate", END)
builder.add_edge("clarification", END)
builder.add_edge("no_documents", END)

hr_graph = builder.compile()


<<<<<<< HEAD
# 11. Public function to run chatbot
def ask_hr(question: str, employee_location: str = None):

=======
def ask_hr(question: str, employee_location: str = None):
>>>>>>> d62be86c54b5340797a9278d59c8fed95341ba5d
    initial_state = {
        "question": question,
        "employee_location": employee_location,
        "details": None,
        "documents": [],
        "answer": "",
        "sources": []
    }
<<<<<<< HEAD

=======
>>>>>>> d62be86c54b5340797a9278d59c8fed95341ba5d
    return hr_graph.invoke(initial_state)
