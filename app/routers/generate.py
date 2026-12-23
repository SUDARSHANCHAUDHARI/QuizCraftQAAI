
import logging
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from app.services.gemini import generate_questions, require_gemini_key

router = APIRouter()


logger = logging.getLogger("quizcraftqa-ai.generate")


class GenerateRequest(BaseModel):
    text: str
    question_type: str = "mixed"  # "mcq", "true_false", "fill_blank", "mixed"
    count: int = Field(default=5, ge=1, le=20)  # caps the caller's Gemini cost per request



@router.post("/generate")
async def generate(request: GenerateRequest, api_key: str = Depends(require_gemini_key)):
    try:
        logger.info(f"Generating questions: type={request.question_type}, count={request.count}")
        questions = await generate_questions(
            api_key=api_key,
            text=request.text,
            question_type=request.question_type,
            count=request.count,
        )
        logger.info(f"Generated {len(questions)} questions")
        return {"questions": questions}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generating questions: {e}")
        raise HTTPException(status_code=500, detail="Failed to generate questions")
