import os
import json
from openai import OpenAI

client = OpenAI(api_key=os.getenv("LLM_API_KEY", "your-api-key"))

def score_lead(company: str, title: str, domain: str) -> dict:
    """Scores a prospect 1-10 against a B2B SaaS / High-Ticket Service ICP."""
    prompt = f"""
    Evaluate this B2B prospect for an AI sales automation platform.
    Company: {company} ({domain})
    Title: {title}

    Return valid JSON with two keys:
    - "score": integer from 1 to 10 (10 = ideal decision maker at a B2B company)
    - "reason": one short sentence explaining the score
    """
    
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"},
        temperature=0.2,
    )
    return json.loads(response.choices[0].message.content)

