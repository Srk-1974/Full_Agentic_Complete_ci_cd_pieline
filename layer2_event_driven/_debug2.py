import os
import litellm
import sys
from dotenv import load_dotenv

# Force UTF-8 encoding
sys.stdout.reconfigure(encoding='utf-8')

load_dotenv()

models = [
    "gemini/gemini-1.5-flash", 
    "gemini/gemini-1.5-pro",
    "gemini/gemini-2.0-flash",
    "gemini/gemini-pro"
]

print("--- DEBUGGING API ACCESS ---")
for m in models:
    try:
        response = litellm.completion(model=m, messages=[{"role": "user", "content": "hi"}])
        print("SUCCESS: " + m)
    except Exception as e:
        print("FAILED: " + m + "  ->  " + str(e).replace("\n", " "))
