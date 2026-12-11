
import logging
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from app.services.gemini import generate_study_plan

router = APIRouter()


logger = logging.getLogger("quizcraftqa-ai.study_plan")


class StudyPlanRequest(BaseModel):
    text: str
    weeks: int = Field(default=4, ge=1, le=52)
    weak_topics: list[str] = Field(default=[], max_length=20)



@router.post("/study-plan")
async def study_plan(request: StudyPlanRequest):
    try:
        logger.info(f"Generating study plan: weeks={request.weeks}, weak_topics={request.weak_topics}")
        plan = await generate_study_plan(
            text=request.text,
            weeks=request.weeks,
            weak_topics=request.weak_topics,
        )
        logger.info("Study plan generated successfully")
        return {"plan": plan}
    except Exception as e:
        logger.error(f"Error generating study plan: {e}")
        raise HTTPException(status_code=500, detail="Failed to generate study plan")
