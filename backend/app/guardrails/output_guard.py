# backend/app/guardrails/output_guard.py 
import re 
from pydantic import BaseModel 

class OutputGuardrailResult(BaseModel): 
    flagged: bool 
    reason: str = "" 

CREDENTIAL_PATTERN = r"\b(password|secret|api[_-]?key)\s*[:=]\s*\S+" 

class OutputGuardrail: 
    def validate(self, text: str) -> OutputGuardrailResult: 
        if re.search(CREDENTIAL_PATTERN, text, re.IGNORECASE): 
            return OutputGuardrailResult(flagged=True, reason="credential_leak") 
        return OutputGuardrailResult(flagged=False) 