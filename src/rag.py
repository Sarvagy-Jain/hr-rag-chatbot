
from langchain_groq import ChatGroq

from config import GROQ_API_KEY, LLM_MODEL
from src.query_understanding import understand_query
from src.vectorstore import retrieve_documents


llm = ChatGroq(
    model=LLM_MODEL,
    temperature=0,
    api_key=GROQ_API_KEY,
)


def generate_answer(question: str, employee_location: str = None):

    # Step 1: Understand the employee's question
    details = understand_query(question, employee_location)

    # Step 2: Check whether clarification is needed
    if details.needs_clarification:
        return {
            "answer": "Could you please clarify your work location?",
            "sources": [],
            "details": details.model_dump(),
        }

    # Step 3: Retrieve relevant documents
    documents = retrieve_documents(question, details)

    if not documents:
        return {
            "answer": "I couldn't find relevant information in the HR policy documents.",
            "sources": [],
            "details": details.model_dump(),
        }

    # Step 4: Prepare context and source references
    context_parts = []
    sources = []

    for i, doc in enumerate(documents, start=1):
        metadata = doc.metadata

        filename = metadata.get("filename", "Unknown document")
        page = metadata.get("page", "Unknown")

        # PyPDFLoader normally stores zero-based page numbers
        if isinstance(page, int):
            page = page + 1

        source = {
            "id": i,
            "filename": filename,
            "page": page,
        }

        sources.append(source)

        context_parts.append(
            f"""
            Source [{i}]
            Document: {filename}
            Page: {page}
            Content:
            {doc.page_content}
            """
        )

    context = "\n\n".join(context_parts)

    # Step 5: Generate grounded answer
    prompt = f"""
    You are an HR assistant for TechNova Solutions Pvt. Ltd.

    Answer the employee's question using ONLY the provided context.

    Rules:
    1. Do not use outside knowledge.
    2. Do not invent leave balances, entitlements, or policy rules.
    3. If the answer is not available in the context, clearly say so.
    4. Use the common policy and applicable state-specific policy together.
    5. Cite every important factual statement using source IDs,
       for example [1] or [2].
    6. Keep the answer simple and concise.

    Employee question:
    {question}

    Employee work location:
    {details.location}, {details.state}

    Retrieved policy context:
    {context}

    Answer:
    """

    response = llm.invoke(prompt)

    return {
        "answer": response.content,
        "sources": sources,
        "details": details.model_dump(),
    }
