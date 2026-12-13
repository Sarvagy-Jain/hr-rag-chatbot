
from src.query_understanding import understand_query


test_questions = [
    "I work in Bengaluru. How many casual leaves do I get?",
    "I work in Bengaluru. How can I claim travel reimbursement?",
    "I work in Bengaluru. What is the hotel reimbursement limit?",
    "I work in Bengaluru. What is my notice period?",
    "I work in Bengaluru. Can I work from home?",
    "I work in Bengaluru. What are the company policies?",
]

for question in test_questions:

    print("\nQUESTION:", question)

    result = understand_query(question)

    print("RESULT:", result.model_dump())
