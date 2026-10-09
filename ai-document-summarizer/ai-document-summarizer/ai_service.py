
import os
from groq import Groq


def summarize_text(text, summary_length="Medium", summary_language="English"):
    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise ValueError(
            "Groq API key is missing. Check your .env file."
        )

    client = Groq(api_key=api_key)

    length_instructions = {
        "Short": "Write 2-3 concise sentences.",
        "Medium": "Write one clear paragraph and key points.",
        "Detailed": "Write a detailed summary with headings and key points.",
    }

    prompt = f"""
Summarize the following text extracted from a document image.

Summary style: {length_instructions[summary_length]}
Write the summary in {summary_language}.

Preserve important facts, dates, names, figures, and conclusions.
Do not invent information.

DOCUMENT TEXT:
{text}
"""

    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a document summarization assistant. "
                    "Summarize documents accurately and clearly. "
                    f"Always write the summary in {summary_language}."
                ),
            },
            {"role": "user", "content": prompt},
        ],
        temperature=0.2,
        max_tokens=1200,
    )

    return response.choices[0].message.content