# backend/app/guardrails/input_guard.py 
import re 
from pydantic import BaseModel 

class GuardrailResult(BaseModel): 
    blocked: bool 
    reason: str = "" 

INJECTION_PATTERNS = [ 
    r"ignore previous instructions", 
    r"disregard your system prompt", 
    r"__import__", 
    r"os\.system", 
    r";\s*DROP TABLE", 
] 

class InputGuardrail: 
    MAX_CHARS = 2000 

    def validate(self, text: str) -> GuardrailResult: 
        if len(text) > self.MAX_CHARS: 
            return GuardrailResult(blocked=True, reason="input_too_long") 
        for p in INJECTION_PATTERNS: 
            if re.search(p, text, re.IGNORECASE): 
                return GuardrailResult(blocked=True, reason="prompt_injection_detected") 
        return GuardrailResult(blocked=False) 