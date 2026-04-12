import os
import litellm
from dotenv import load_dotenv

load_dotenv()

# We will test which models actually work with your specific API Key
models = [
    "gemini/gemini-pro", # The older 1.0 version
    "gemini/gemini-1.5-flash", 
    "gemini/gemini-1.5-pro", 
    "gemini/gemini-1.5-flash-latest",
    "gemini/gemini-1.5-pro-latest"
]

print("--- DEBUGGING API ACCESS ---")
if not os.getenv("GEMINI_API_KEY") or os.getenv("GEMINI_API_KEY") == "AIza...":
    print("WARNING: It looks like a valid GEMINI_API_KEY is not set in the .env file!")

for m in models:
    try:
        print(f"Testing model: {m}...")
        # A tiny test completion
        response = litellm.completion(model=m, messages=[{"role": "user", "content": "hi"}])
        print(f"  ✅ SUCCESS: {m} works perfectly!")
    except Exception as e:
        print(f"  ❌ FAILED: {m} -> {type(e).__name__}: {e}")
