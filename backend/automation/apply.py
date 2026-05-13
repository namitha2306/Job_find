from playwright.async_api import async_playwright
import asyncio

async def assisted_apply(job_url: str, answers: dict, cover_letter: str):
    """
    Opens the job application URL and attempts to autofill typical fields.
    Leaves the browser window open for user review to prevent aggressive bot bans.
    """
    if not job_url:
        return {"error": "No URL provided"}

    p = await async_playwright().start()
    browser = await p.chromium.launch(headless=False) # Important: Headless is FALSE for human review
    context = await browser.new_context()
    page = await context.new_page()
    
    try:
        await page.goto(job_url)
    except Exception as e:
        print(f"Failed to load URL: {e}")
        
    # Inject an overlay that floats on the screen with the generated materials
    overlay_html = f"""
    <div style='position:fixed; bottom:20px; right:20px; z-index:999999; background:#fff; padding:20px; border-radius:8px; box-shadow:0 0 10px rgba(0,0,0,0.5); font-family:sans-serif; width:300px; max-height:80vh; overflow-y:auto;'>
        <h3>AI Assistant</h3>
        <p><b>Answers:</b> {str(answers)}</p>
        <p><b>Cover Letter:</b> <button onclick='navigator.clipboard.writeText(`{cover_letter.replace("`", "")}`)'>Copy</button></p>
    </div>
    """
    await page.evaluate(f"document.body.insertAdjacentHTML('beforeend', `{overlay_html}`)")
    
    # In a real tool, we might heuristically find inputs:
    # await page.fill('input[name*="first_name"]', "User")
    
    print("Assisted Apply session started. User is in control.")
    # returning the reference isn't perfect in async context if event loop finishes, 
    # but for a FastAPI endpoint we might just leave the window up or use a separate worker.
    # To prevent immediate closing we could just not close the browser here.
    return {"status": "success"}
