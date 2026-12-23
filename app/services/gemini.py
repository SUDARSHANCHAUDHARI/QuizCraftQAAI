import logging
import os
from dotenv import load_dotenv
from fastapi import Header, HTTPException
from google import genai
from google.genai import errors

load_dotenv()

logger = logging.getLogger("quizcraftqa-ai.gemini")

GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")


def require_gemini_key(x_gemini_api_key: str = Header(default="")) -> str:
    # The SDK falls back to a server-side key when given an empty one, so refuse it here.
    key = x_gemini_api_key.strip()
    if not key:
        raise HTTPException(status_code=400, detail="Send your Gemini API key in the X-Gemini-API-Key header")
    return key


async def _generate(api_key: str, prompt: str) -> str:
    # One client per request, so one caller's key is never used for another.
    try:
        async with genai.Client(api_key=api_key, vertexai=False).aio as client:
            response = await client.models.generate_content(model=GEMINI_MODEL, contents=prompt)
    except errors.APIError as e:
        logger.error(f"Gemini error: {e.code} {e.status}")
        if e.code in (400, 401, 403):
            raise HTTPException(status_code=400, detail="Gemini rejected the request. Check your Gemini API key.") from e
        if e.code == 429:
            raise HTTPException(status_code=429, detail="Gemini rate limit reached. Try again later.") from e
        raise
    if not response.text:
        raise ValueError("Gemini returned an empty response")
    return response.text


async def generate_questions(api_key: str, text: str, question_type: str, count: int) -> list:
    prompt = f"""
You are an ISTQB exam question generator.

Based on the following syllabus text, generate {count} exam questions of type: {question_type}.

For each question return a JSON object with:
- "type": "mcq" | "true_false" | "fill_blank"
- "prompt": the question text
- "options": list of 4 options (for mcq only)
- "correctAnswer": the correct answer
- "explanation": brief explanation (1-2 sentences)
- "difficulty": "easy" | "medium" | "hard"

Return a JSON array only, no extra text.

Syllabus text:
{text[:3000]}
"""
    import json, re
    raw = (await _generate(api_key, prompt)).strip()
    raw = re.sub(r"^```json|^```|```$", "", raw, flags=re.MULTILINE).strip()
    return json.loads(raw)


async def generate_study_plan(api_key: str, text: str, weeks: int, weak_topics: list) -> str:
    weak = f"Focus extra on these weak topics: {', '.join(weak_topics)}." if weak_topics else ""
    prompt = f"""
You are an ISTQB study coach.

Based on the following syllabus text, create a {weeks}-week study plan for the ISTQB exam.
{weak}

Include:
- Week-by-week topics
- Hours per topic
- Question types to practice
- Final week tips

Syllabus text:
{text[:3000]}
"""
    return await _generate(api_key, prompt)
