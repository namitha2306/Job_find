from playwright.async_api import async_playwright
from db.models import Job
from sqlalchemy.ext.asyncio import AsyncSession
import urllib.parse
import asyncio

async def scrape_linkedin_jobs(db: AsyncSession, keywords: str, location: str, experience: str):
    """
    Scrapes the public LinkedIn jobs directory using Playwright dynamically.
    Avoids explicit login walls by querying the public search index.
    """
    # Append experience to keywords for better public search context since filters can be strict
    query = urllib.parse.quote(f"{keywords} {experience}")
    loc = urllib.parse.quote(location)
    
    # f_TPR=r86400 restricts to past 24 hours to ensure fresh jobs
    url = f"https://www.linkedin.com/jobs/search?keywords={query}&location={loc}&f_TPR=r86400"
    
    p = await async_playwright().start()
    # Note: Headless must be true for background scrape to prevent interrupting user
    browser = await p.chromium.launch(headless=True)
    page = await browser.new_page()
    
    print(f"Agent 1 [Live Scraper]: Navigating to {url}")
    await page.goto(url)
    
    # Wait for the DOM job cards to settle
    await page.wait_for_timeout(4000)
    
    # Public layout generally uses base-search-card or similar layouts
    cards = await page.query_selector_all("div.base-search-card")
    if not cards:
        cards = await page.query_selector_all("li > div.base-card")
        
    jobs_added = 0
    # Scrape top 15 jobs to keep the request fast
    for card in cards[:15]:
        try:
            title_el = await card.query_selector(".base-search-card__title")
            company_el = await card.query_selector(".base-search-card__subtitle")
            location_el = await card.query_selector(".job-search-card__location")
            link_el = await card.query_selector("a.base-card__full-link")
            
            if title_el and company_el and link_el:
                title = (await title_el.inner_text()).strip()
                company = (await company_el.inner_text()).strip()
                loc_text = (await location_el.inner_text()).strip() if location_el else location
                link = await link_el.get_attribute("href")
                
                # Strip exact tracking parameters from LinkedIn URLs
                clean_link = link.split("?")[0] if link else link

                is_remote = "remote" in loc_text.lower() or "remote" in title.lower()

                # Add real job to database
                new_job = Job(
                    title=title,
                    company=company,
                    location=loc_text,
                    description=f"Live scrape from LinkedIn: {title} at {company}. (Click Original JD to view full context)",
                    apply_link=clean_link,
                    experience_level=experience,
                    is_remote=is_remote,
                    status="Saved"
                )
                db.add(new_job)
                jobs_added += 1
        except Exception as e:
            print(f"Scraper Error on card: {e}")
            continue

    await db.commit()
    await browser.close()
    return jobs_added
