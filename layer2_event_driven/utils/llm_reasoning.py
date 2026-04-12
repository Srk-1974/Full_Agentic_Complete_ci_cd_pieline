import os
import litellm

def diagnose_failure(stage: str, error_log: str) -> str:
    model_name = os.getenv("DEFAULT_MODEL", "gemini/gemini-1.5-flash")
    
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
    
    try:
        response = litellm.completion(model=model_name, messages=messages)
        return response.choices[0].message.content
    except Exception as e:
        return f"⚠️ **Agent AI Encountered an Error during diagnosis:**\n\n```\n{str(e)}\n```"
