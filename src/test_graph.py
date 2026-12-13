<<<<<<< HEAD

=======
>>>>>>> d62be86c54b5340797a9278d59c8fed95341ba5d
from src.graph import ask_hr


TEST_CASES = [
    {
        "name": "Leave policy",
        "question": "I work in Bengaluru. How many casual leaves do I get?",
    },
    {
        "name": "Expense reimbursement",
        "question": "I work in Bengaluru. How can I claim travel reimbursement?",
    },
    {
        "name": "Hotel reimbursement limit",
        "question": "I work in Bengaluru. What is the hotel reimbursement limit?",
    },
    {
        "name": "Compensation",
        "question": "I work in Bengaluru. What medical insurance benefits do employees get?",
    },
    {
        "name": "Attendance / WFH",
        "question": "I work in Bengaluru. Can I work from home?",
    },
    {
        "name": "Exit policy",
        "question": "I work in Bengaluru. What is my notice period?",
    },
    {
        "name": "Handbook",
        "question": "I work in Bengaluru. What are the company policies?",
    },
    {
        "name": "Missing location",
        "question": "How many casual leaves do employees get?",
    },
    {
        "name": "Delhi NCR clarification",
        "question": "I work in Delhi NCR. What is my leave entitlement?",
    },
    {
        "name": "Unsupported personal information",
        "question": "I work in Bengaluru. How many leaves do I personally have remaining?",
    },
]


def main():
<<<<<<< HEAD

    for index, test in enumerate(TEST_CASES, start=1):

        print("\n" + "=" * 70)
        print(f"TEST {index}: {test['name']}")
        print("=" * 70)

=======
    for index, test in enumerate(TEST_CASES, start=1):
        print("\n" + "=" * 70)
        print(f"TEST {index}: {test['name']}")
        print("=" * 70)
>>>>>>> d62be86c54b5340797a9278d59c8fed95341ba5d
        print("\nQUESTION:")
        print(test["question"])

        try:
            result = ask_hr(test["question"])

            print("\nANSWER:")
            print(result["answer"])

            print("\nQUERY UNDERSTANDING:")
            print(result["details"])

            print("\nSOURCES:")
<<<<<<< HEAD

=======
>>>>>>> d62be86c54b5340797a9278d59c8fed95341ba5d
            if result["sources"]:
                for source in result["sources"]:
                    print(
                        f"[{source['id']}] "
                        f"{source['filename']} | Page {source['page']}"
                    )
            else:
                print("No sources retrieved.")

<<<<<<< HEAD
        except Exception as e:
            print(f"\nERROR: {type(e).__name__}: {e}")
=======
        except Exception as error:
            print(f"\nERROR: {type(error).__name__}: {error}")
>>>>>>> d62be86c54b5340797a9278d59c8fed95341ba5d


if __name__ == "__main__":
    main()
