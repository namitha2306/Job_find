import json
import os
from openai import AsyncOpenAI
from dotenv import load_dotenv

load_dotenv()
client = AsyncOpenAI() if os.getenv("OPENAI_API_KEY") else None

async def generate_answers(job_description: str, user_cv: str, questions: list[str]) -> dict:
    if not client:
        return {q: "This is a mock AI-generated answer since no OPENAI_API_KEY was provided." for q in questions}
    
    prompt = f"""
    You are applying for a job. Act as the applicant.
    Use the provided CV and Job Description to answer the questions in a highly professional, tailored manner.
    
    Job Description:
    {job_description}
    
    User CV:
    {user_cv}
    
    Questions to answer:
    {json.dumps(questions)}
    
    Return a JSON object where the keys are the exact questions and the values are your answers.
    Answers should be concise (150-300 characters typically) unless a longer response is appropriate.
    """
    
    response = await client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"}
    )
    
    return json.loads(response.choices[0].message.content)

async def generate_cover_letter(job_description: str, user_cv: str) -> str:
    """ Generates a customized cover letter """
    if not client:
        return "Dear Hiring Manager,\n\nI am very interested in this role. Unfortunately, the OpenAI API key was missing during generation.\n\nBest,\nApplicant"

    prompt = f"""
    Write a 3-paragraph professional cover letter based on this CV and Job Description.
    Keep it modern, impactful, and devoid of fluff.

    JD: {job_description}
    CV: {user_cv}
    """
    response = await client.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": prompt}]
    )
    return response.choices[0].message.content
