import json
from typing import Optional, Literal

from pydantic import BaseModel, Field
from langchain_groq import ChatGroq

from config import GROQ_API_KEY, LLM_MODEL


class QueryDetails(BaseModel):
    location: Optional[str] = Field(
        description="Employee's work city or state, if mentioned"
    )
    state: Optional[str] = Field(
        description="Indian state corresponding to the work location"
    )
    category: Optional[
        Literal[
            "leave",
            "expense",
            "attendance_wfh",
            "compensation",
            "exit",
            "handbook",
        ]
    ] = None
    intent: str = Field(
        description="What information the employee wants"
    )
    needs_clarification: bool = Field(
        description="True if location is ambiguous or required but missing"
    )


llm = ChatGroq(
    model=LLM_MODEL,
    temperature=0,
    api_key=GROQ_API_KEY,
    model_kwargs={"response_format": {"type": "json_object"}},
)


CATEGORY_ALIASES = {
    "travel_reimbursement": "expense",
    "travel_expense": "expense",
    "reimbursement": "expense",
    "expense_claim": "expense",
    "expense_reimbursement": "expense",
    "business_travel": "expense",
    "food_expense": "expense",
    "accommodation_claim": "expense",
    "salary_policy": "compensation",
    "payroll": "compensation",
    "work_from_home": "attendance_wfh",
    "attendance": "attendance_wfh",
    "wfh": "attendance_wfh",
    "casual_leave": "leave",
    "sick_leave": "leave",
    "earned_leave": "leave",
    "resignation": "exit",
    "notice_period": "exit",
    "company_policy": "handbook",
}

VALID_CATEGORIES = {
    "leave",
    "expense",
    "attendance_wfh",
    "compensation",
    "exit",
    "handbook",
}


def normalize_category(category):
    if category is None:
        return None

    category = str(category).strip().lower()
    category = category.replace("-", "_")
    category = " ".join(category.split())
    category = category.replace(" ", "_")

    if category in VALID_CATEGORIES:
        return category

    if category in CATEGORY_ALIASES:
        return CATEGORY_ALIASES[category]

    raise ValueError(
        f"Unsupported category returned by LLM: {category}"
    )


def understand_query(question: str, employee_location: str = None):
    prompt = f"""
You are an HR query understanding assistant for an Indian company.

Extract the employee's work location, Indian state, HR policy category,
and intent.

Supported states:
Delhi, Haryana, Uttar Pradesh, Karnataka, Maharashtra,
Telangana, Rajasthan, Madhya Pradesh, Tamil Nadu, Odisha,
West Bengal.

CATEGORY CLASSIFICATION:
- leave: casual leave, sick leave, earned leave, annual leave,
  holidays, leave balance and leave entitlement.
- expense: travel reimbursement, travel claims, food expenses,
  accommodation claims, expense limits, bills and business travel.
- attendance_wfh: attendance, work from home, working hours,
  late arrival and work schedules.
- compensation: salary, bonus, benefits, insurance and allowances.
- exit: resignation, notice period, termination and full/final settlement.
- handbook: general company policies.

Always return exactly one of:
leave, expense, attendance_wfh, compensation, exit, handbook.

Examples:
"How do I claim travel expenses?" -> expense
"What is the hotel reimbursement limit?" -> expense
"How many casual leaves do I get?" -> leave
"What is the notice period?" -> exit
"Can I work from home?" -> attendance_wfh
"What medical insurance benefits are available?" -> compensation

LOCATION RULES:
- Resolve Indian city names to their states.
- Employee profile work location takes priority.
- Never guess a location if none is provided.
- Delhi NCR is ambiguous. Ask whether Delhi, Haryana
  (Gurugram/Faridabad), or Uttar Pradesh (Noida/Ghaziabad).
- If location is missing or ambiguous, set needs_clarification to true.
- Never confuse a business travel destination with employee work location.
- Never guess policy entitlements.

Return ONLY valid JSON with these fields:
{{
  "location": null,
  "state": null,
  "category": "expense",
  "intent": "description of request",
  "needs_clarification": false
}}

Employee profile work location:
{employee_location or "Not provided"}

Employee question:
{question}
"""

    response = llm.invoke(prompt)
    result = json.loads(response.content)
    result["category"] = normalize_category(result.get("category"))
    return QueryDetails.model_validate(result)
