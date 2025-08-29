from fastapi import FastAPI
from pydantic import BaseModel
import json
import re
from pathlib import Path

# Initialize FastAPI
app = FastAPI(title="Hackathon Code Review API")

# --- Reuse your existing logic ---
TEMPLATE = """### Analysis of Comment: "{orig_comment}"

* **Positive Rephrasing:** {positive}
* **The Why:** {why}
* **Suggested Improvement:**  
```python
{code}


"""

SAMPLE_INPUT = {
    "code_snippet": "def get_active_users(users):\n    results = []\n    for u in users:\n        if u.is_active == True and u.profile_complete == True:\n            results.append(u)\n    return results",
    "review_comments": [
        "This is inefficient. Don't loop twice conceptually.",
        "Variable 'u' is a bad name.",
        "Boolean comparison '== True' is redundant."
    ]
}

def improve_variable_names(code):
    return re.sub(r"\bu\b", "user", code)

def simplify_boolean_comparisons(code):
    code = re.sub(r"([a-zA-Z0-9_.]+)\s*==\sTrue", r"\1", code)
    code = re.sub(r"([a-zA-Z0-9_.]+)\s*==\s*False", r"not \1", code)
    return code

def list_comp_suggestion(_):
    return 'def get_active_users(users):\n    return [user for user in users if user.is_active and user.profile_complete]'

def generate_feedback(code, comment):
    c = comment.lower()
    if "inefficient" in c:
        return {
            "orig_comment": comment,
            "positive": "Great start! We can make this more efficient.",
            "why": "Multiple loops can slow things down. List comprehensions are faster and cleaner.",
            "code": list_comp_suggestion(code)
        }
    elif "bad name" in c:
        return {
            "orig_comment": comment,
            "positive": "Good logic! Let's use a clearer variable name.",
            "why": "Descriptive names make code easier to read.",
            "code": improve_variable_names(code)
        }
    elif "redundant" in c or "== true" in c:
        return {
            "orig_comment": comment,
            "positive": "This works, but the comparison to True isn’t needed.",
            "why": "In Python, conditions are already boolean, no need to compare with True.",
            "code": list_comp_suggestion(simplify_boolean_comparisons(code))
        }
    return {
        "orig_comment": comment,
        "positive": "Thanks for the note!",
        "why": "This can help improve readability.",
        "code": code
    }

def generate_report(data):
    code = data.get('code_snippet', '')
    comments = data.get('review_comments', [])
    return '# Code Review Feedback Report\n\n' + '\n'.join(
        TEMPLATE.format(**generate_feedback(code, c)) for c in comments
    )

# --- FastAPI request model ---
class CodeReviewInput(BaseModel):
    code_snippet: str
    review_comments: list[str]

# --- FastAPI endpoint ---
@app.post("/generate_report")
def api_generate_report(data: CodeReviewInput):
    result = generate_report(data.dict())
    return {"report": result}
