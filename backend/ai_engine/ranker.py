import json
import os
from openai import AsyncOpenAI
from dotenv import load_dotenv

load_dotenv()
client = AsyncOpenAI() if os.getenv("OPENAI_API_KEY") else None

async def score_job_relevance(job_description: str, user_cv: str) -> dict:
    if not client:
        # Mock response when no API key is set
        return {
            "score": 88,
            "requirements": ["Python", "Machine Learning", "RAG"],
            "missing_skills": ["Docker"]
        }
    
    prompt = f"""
    You are an AI hiring assistant. Compare the job description with the user's CV.
    
    Job Description:
    {job_description}
    
    User CV:
    {user_cv}
    
    Return a JSON object with:
    - "score": A number from 0 to 100 indicating fit. Be strict. Only AI/ML roles should get high scores.
    - "requirements": A list of short strings representing the top 5 key skills/requirements for the job.
    - "missing_skills": Skills missing from the CV.
    """
    
    response = await client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"}
    )
    
    content = response.choices[0].message.content
    return json.loads(content)
    
    response = await client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"}
    )
    
    content = response.choices[0].message.content
    return json.loads(content)
