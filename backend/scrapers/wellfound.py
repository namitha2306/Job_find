import asyncio
from db.models import Job
from sqlalchemy.ext.asyncio import AsyncSession
import random

async def mock_scrape_wellfound(db: AsyncSession):
    """
    Simulates scraping 15-20 diverse AI/ML jobs with different regions and experience levels.
    """
    print("Agent 1 [Job Scraper]: Scraping Jobs globally...")
    
    base_titles = [
        "Machine Learning Engineer", "AI Application Developer", "Data Scientist", 
        "NLP Researcher", "LLM Evaluation Specialist", "Prompt Engineer", 
        "AI Product Manager", "Computer Vision Engineer"
    ]
    base_companies = ["Anthropic", "Harvey", "Hugging Face", "OpenAI", "Scale AI", "Glean", "Cohere", "Mistral", "Google DeepMind"]
    base_locations = ["San Francisco, US", "New York, US", "London, Europe", "Paris, Europe", "Berlin, Europe", "Singapore, Asia", "Tokyo, Asia", "Global (Remote)"]
    levels = ["Entry-Level", "Mid-Level", "Senior"]

    mock_jobs = []
    
    for _ in range(15):
        location = random.choice(base_locations)
        is_remote = "Remote" in location or random.random() > 0.5
        if is_remote and "Remote" not in location:
            location += " (Remote)"
        elif not is_remote and random.random() > 0.5:
            location += " (Hybrid)"

        j = Job(
            title=random.choice(base_titles) + (" (AI Focus)" if random.random() > 0.7 else ""),
            company=random.choice(base_companies),
            location=location,
            description="We are seeking talented individuals to build out our generative AI infrastructure. Requires strong programming skills in Python, PyTorch, or TensorFlow. You will be dealing with distributed training, fine-tuning, and scalable architecture.",
            apply_link="https://wellfound.com/jobs",
            experience_level=random.choice(levels),
            is_remote=is_remote
        )
        mock_jobs.append(j)
    
    for job in mock_jobs:
        db.add(job)
    
    await db.commit()
    print(f"Agent 1: Ingested {len(mock_jobs)} new jobs.")
