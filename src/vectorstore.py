from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma

from config import CHROMA_DIR, COLLECTION_NAME, EMBEDDING_MODEL


def get_embeddings() -> HuggingFaceEmbeddings:
    return HuggingFaceEmbeddings(
        model_name=EMBEDDING_MODEL,
        encode_kwargs={"normalize_embeddings": True},
    )


def get_vectorstore() -> Chroma:
    return Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=get_embeddings(),
        persist_directory=str(CHROMA_DIR),
    )


def retrieve_documents(query: str, details, k: int = 4):
    vs = get_vectorstore()

    if details.needs_clarification:
        return []

    category = details.category
    state = details.state

    common_filter = {
        "$and": [
            {"scope": "common"},
            {"category": category},
        ]
    }

    common_docs = vs.similarity_search(
        query, k=k, filter=common_filter
    )

    location_docs = []

    if state:
        location_filter = {
            "$and": [
                {"scope": "location"},
                {"state": state},
                {"category": category},
            ]
        }

        location_docs = vs.similarity_search(
            query, k=k, filter=location_filter
        )

<<<<<<< HEAD
    # Remove exact duplicate chunks
=======
    # Remove exact duplicate chunks without dropping distinct chunks
    # that happen to come from the same PDF page.
>>>>>>> d62be86c54b5340797a9278d59c8fed95341ba5d
    unique_docs = []
    seen = set()

    for doc in common_docs + location_docs:
        key = (
            doc.metadata.get("filename"),
            doc.metadata.get("page"),
            doc.page_content.strip()
        )

        if key not in seen:
            seen.add(key)
            unique_docs.append(doc)

    return unique_docs
<<<<<<< HEAD

=======
>>>>>>> d62be86c54b5340797a9278d59c8fed95341ba5d
