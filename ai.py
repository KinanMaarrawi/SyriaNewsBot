import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


def summarize_articles(articles):
    if not articles:
        return "No major developments today."

    headlines = "\n".join(f"- {a['title']}: {a.get('context', '')}" for a in articles)

    prompt = f"""
You are writing a factual Syria situation brief.

Based ONLY on the text provided below:
- Summarise real-world developments
- DO NOT guess names, roles, or leaders. 
- Unless leadership/names are explicitly mentioned in the headlines, do not guess. Keep it generic instead.
- Do NOT use prior knowledge
- Merge related events, don't re-iterate headlines
- 3–5 bullet points max
- Neutral, factual tone

Headlines:
{headlines}
"""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.2,
    )

    return response.choices[0].message.content.strip()
