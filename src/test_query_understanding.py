<<<<<<< HEAD

from src.query_understanding import understand_query


test_questions = [
=======
from src.query_understanding import understand_query


TEST_QUESTIONS = [
>>>>>>> d62be86c54b5340797a9278d59c8fed95341ba5d
    "I work in Bengaluru. How many casual leaves do I get?",
    "I work in Bengaluru. How can I claim travel reimbursement?",
    "I work in Bengaluru. What is the hotel reimbursement limit?",
    "I work in Bengaluru. What is my notice period?",
    "I work in Bengaluru. Can I work from home?",
    "I work in Bengaluru. What are the company policies?",
<<<<<<< HEAD
]

for question in test_questions:

    print("\nQUESTION:", question)

    result = understand_query(question)

    print("RESULT:", result.model_dump())
=======
    "I work in Bengaluru. What medical insurance benefits do employees get?",
]


def main():
    for question in TEST_QUESTIONS:
        print("\nQUESTION:", question)
        result = understand_query(question)
        print("RESULT:", result.model_dump())


if __name__ == "__main__":
    main()
>>>>>>> d62be86c54b5340797a9278d59c8fed95341ba5d
