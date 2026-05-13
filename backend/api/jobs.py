from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from db.database import get_db
from db.models import Job, Interaction
from ai_engine.ranker import score_job_relevance
from ai_engine.answer_generator import generate_answers, generate_cover_letter
from automation.apply import assisted_apply
from pydantic import BaseModel
from scrapers.linkedin import scrape_linkedin_jobs

router = APIRouter(prefix="/api/jobs", tags=["Jobs"])

class ScrapeRequest(BaseModel):
    keywords: str = "Machine Learning AI"
    location: str = "Worldwide"
    experience: str = "Mid-Level"

@router.post("/scrape")
async def trigger_scrape(req: ScrapeRequest, db: AsyncSession = Depends(get_db)):
    jobs_added = await scrape_linkedin_jobs(db, req.keywords, req.location, req.experience)
    return {"message": f"Successfully scraped {jobs_added} real jobs globally."}

@router.get("/")
async def get_jobs(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Job).order_by(Job.created_at.desc()))
    return result.scalars().all()

@router.post("/match")
async def match_job(job_id: int, user_cv: str, db: AsyncSession = Depends(get_db)):
    job = await db.get(Job, job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    eval_result = await score_job_relevance(job.description, user_cv)
    job.matcher_score = eval_result.get("score")
    job.extracted_requirements = str(eval_result.get("requirements"))
    await db.commit()
    return {"message": "Job matched successfully", "score": job.matcher_score}

@router.post("/{job_id}/trigger-apply")
async def trigger_apply(job_id: int, user_cv: str, db: AsyncSession = Depends(get_db)):
    job = await db.get(Job, job_id)
    if not job:
        raise HTTPException(status_code=404)
        
    # Generate answers to standard questions
    questions = ["Why do you want to work here?", "What are your salary expectations?"]
    answers = await generate_answers(job.description, user_cv, questions)
    cover_letter = await generate_cover_letter(job.description, user_cv)
    
    # Trigger automation (opens a browser window for user to finish)
    # We intentionally do not use a background task here because Playwright needs to stay alive
    # on the host desktop for the "Assisted" portion.
    await assisted_apply(job.apply_link, answers, cover_letter)
    
    # Update Status
    job.status = "In Progress"
    await db.commit()
    return {"message": "Assisted apply launched", "answers": answers}
