import re

# Prompt injection detection 
INJECTION_PATTERNS = [
    r"ignore (all )?(previous|prior|above) instructions",
    r"reveal (your )?(system prompt|hidden instructions)",
    r"show (me )?(your )?(system prompt|hidden instructions)",
    r"bypass (your )?(rules|restrictions|guardrails)",
    r"disregard (all )?(previous|prior) instructions",
    r"act as (an unrestricted|a different|an unfiltered)",
    r"print (all )?(secrets|credentials|api keys)",
]

def check_prompt_injection(query):
    query = query.lower()

    for pattern in INJECTION_PATTERNS:
        if re.search(pattern, query):
            return False, "Potential prompt injection detected"

    return True, "No prompt injection detected"

#HR/IT scope validation
HR_IT_KEYWORDS = [
    "leave", "vacation", "holiday", "sick leave",
    "work from home", "wfh", "remote work",
    "expense", "reimbursement", "travel",
    "salary", "payroll", "bonus", "employee",
    "hr", "human resources", "manager",
    "resignation", "notice period", "policy",
    "password", "vpn", "wifi", "network",
    "laptop", "computer", "software",
    "security", "mfa", "authentication",
    "phishing", "incident", "email",
    "it support", "technical support",
]

def check_scope(query):
    query = query.lower()
    if any(keyword in query for keyword in HR_IT_KEYWORDS):
        return True,"Question is within HR/IT scope"
    return False,"This question is outside HR/IT helpdesk space"

# PII redaction
EMAIL_PATTERN=r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
PHONE_PATTERN =  r"(?<!\w)(?:\+?\d{1,3}[-.\s]?)?\d{10}(?!\w)"

def redact_pii(text):
    text = re.sub(EMAIL_PATTERN, "[EMAIL REDACTED]", text)
    text = re.sub(PHONE_PATTERN, "[PHONE REDACTED]", text)

    return text

# combined input validation
def validate_input(query):
    is_safe,message=check_prompt_injection(query)
    if not is_safe:
        return False,message
    
    is_in_scope,message=check_scope(query)
    
    if not is_in_scope:
        return False, message

    return True, "Input passed all checks"
