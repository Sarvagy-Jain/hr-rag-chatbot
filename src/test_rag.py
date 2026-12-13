
from src.rag import generate_answer


def main():
    question = "I work in Bengaluru. How many casual leaves do I get?"

    result = generate_answer(question)

    print("\n========== AI UNDERSTANDING ==========")
    print(result["details"])

    print("\n========== GENERATED ANSWER ==========")
    print(result["answer"])

    print("\n========== SOURCES ==========")
    for source in result["sources"]:
        print(
            f"[{source['id']}] "
            f"{source['filename']} - Page {source['page']}"
        )


if __name__ == "__main__":
    main()
