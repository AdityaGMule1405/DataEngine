import asyncio
import sqlite3
import requests
import json
from playwright.async_api import async_playwright

DB_NAME = 'job_tracker.db'

def analyze_role_with_ai(title):
    url = 'http://localhost:11434/api/generate'
    prompt = f"Given the job title '{title}', provide a 1-sentence brand vibe and 2 concise resume bullet points. Format: 'Vibe: [sentence]. Bullets: [bullet 1]. [bullet 2].'"
    payload = {
        "model": "llama3", 
        "prompt": prompt,
        "stream": False
    }
    headers = {"Content-Type": "application/json"}
    
    try:
        response = requests.post(url, headers=headers, json=payload, timeout=60)
        response.raise_for_status() 
        data = response.json()
        
        if 'response' in data:
            ai_text = data['response'].strip()
            vibe = "No specific vibe found."
            bullets = "No specific bullets found."

            if "Vibe:" in ai_text and "Bullets:" in ai_text:
                parts = ai_text.split("Bullets:", 1)
                vibe_part = parts[0].replace("Vibe:", "").strip()
                bullets_part = parts[1].strip()

                vibe = vibe_part
                bullets = bullets_part
            else:
                vibe = f"Raw AI text: {ai_text}"
                bullets = "Could not parse specific bullets."
            
            return vibe, bullets
        else:
            print(f"Error: 'response' key not found in AI output: {data}")
            return "AI analysis failed: No 'response' key.", "AI analysis failed: No 'response' key."
    except requests.exceptions.RequestException as e:
        print(f"Error communicating with Ollama: {e}")
        return f"AI analysis failed: {e}", f"AI analysis failed: {e}"
    except json.JSONDecodeError as e:
        print(f"Error decoding JSON from Ollama: {e}. Response text: {response.text if 'response' in locals() else 'N/A'}")
        return f"AI analysis failed: JSON error {e}", f"AI analysis failed: JSON error {e}"

async def run_scraper():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS jobs (
            id INTEGER PRIMARY KEY,
            title TEXT,
            company TEXT,
            distance TEXT,
            vibe TEXT,
            bullets TEXT,
            status TEXT
        )
    ''')
    conn.commit()

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        
        await page.goto("https://in.indeed.com/jobs?q=retail+store+marketing&l=Bengaluru", wait_until='domcontentloaded')
        
        await page.wait_for_selector('.jobTitle', timeout=30000)
        
        job_titles_elements = await page.locator('.jobTitle').all()
        
        jobs_to_process = []
        for i, element in enumerate(job_titles_elements):
            if i >= 3: 
                break
            title = await element.text_content()
            jobs_to_process.append(title.strip())

        for title in jobs_to_process:
            print(f"Analyzing job title: {title}")
            vibe, bullets = analyze_role_with_ai(title)
            
            # Placeholder values for company and distance as they are not scraped in this version
            company = "Zara/H&M Mock"
            distance = "N/A" 
            status = "PENDING"
            
            cursor.execute('''
                INSERT INTO jobs (title, company, distance, vibe, bullets, status)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (title, company, distance, vibe, bullets, status))
            conn.commit()
            print(f"Inserted: {title} | Vibe: {vibe} | Bullets: {bullets[:50]}...")

        await browser.close()
    conn.close()

if __name__ == '__main__':
    asyncio.run(run_scraper())
