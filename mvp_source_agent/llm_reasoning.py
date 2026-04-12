import os
import litellm

def analyze_code_diff(diff_text: str) -> str:
    """Sends the code diff to the chosen LLM and returns the analysis."""
    
    # Get model from env, fallback to gemini-1.5-pro if not defined
    model_name = os.getenv("DEFAULT_MODEL", "gemini/gemini-1.5-pro")
    
    system_prompt = (
        "You are an expert DevOps and QA AI Agent. Your task is to perform an automated code review on a GitHub Pull Request.\n"
        "You will be provided with the code diffs (patches). \n"
        "1. Summarize the changes concisely.\n"
        "2. Identify any obvious bugs, syntax errors, or logical flaws.\n"
        "3. Provide a prediction on whether this code looks safe to merge or if it might break existing tests.\n"
        "Format your output clearly using Markdown."
    )
    
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": f"Please review the following PR changes:\n\n{diff_text}"}
    ]
    
    try:
        print(f"Calling LLM Model [{model_name}]...")
        # LiteLLM handles the routing and translation to the specific provider automatically
        response = litellm.completion(
            model=model_name,
            messages=messages
        )
        return response.choices[0].message.content
    except Exception as e:
        print(f"Error calling LLM: {str(e)}")
        # It's good practice to let the devs know if the agent failed, directly on the PR
        return f"⚠️ **Agent AI Encountered an Error during analysis:**\n\n```\n{str(e)}\n```"
