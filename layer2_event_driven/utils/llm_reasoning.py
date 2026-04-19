import os
import litellm

def diagnose_failure(stage: str, error_log: str) -> str:
    # List of models to try in order of preference
    models_to_try = [
        os.getenv("DEFAULT_MODEL", "gemini/gemini-1.5-flash"),
        "gemini/gemini-1.5-flash-latest",
        "gemini/gemini-pro",
        "openai/gpt-3.5-turbo" # Last resort if configured
    ]
    
    system_prompt = (
        f"You are the Brain of an autonomous Event-Driven CI/CD system. "
        f"The pipeline just failed at the '{stage}' stage.\n"
        "Your job is to read the error log, diagnose the root cause, and provide a code fix or solution to the developer.\n"
        "Be extremely helpful and format your output as a professional PR comment in Markdown."
    )
    
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": f"Here is the error log:\n\n```text\n{error_log}\n```"}
    ]
    
    last_error = ""
    for model_name in models_to_try:
        if not model_name: continue
        try:
            print(f"[Brain Agent] Attempting diagnosis with: {model_name}...")
            response = litellm.completion(model=model_name, messages=messages)
            return response.choices[0].message.content
        except Exception as e:
            last_error = str(e)
            print(f"[Brain Agent] Failed with {model_name}: {last_error}")
            continue
            
    return f"[X] Agent AI could not connect to many models. Last error:\n\n```\n{last_error}\n```"
