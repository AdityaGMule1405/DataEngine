import asyncio
import sqlite3
import os
import pandas as pd
from playwright.async_api import async_playwright
from geopy.distance import geodesic

DB_NAME = 'job_tracker.db'
HOME_COORDS = (12.9382, 77.7404)

def setup_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS jobs (
            id INTEGER PRIMARY KEY,
            title TEXT,
            company TEXT,
            distance_km REAL,
            vibe TEXT,
            resume_bullets TEXT,
            status TEXT
        )
    ''')
    conn.commit()
    return conn, cursor

def analyze_role(title):
    # Mock analysis based on title
    if "data" in title.lower() or "engineer" in title.lower():
        return ("High-end minimalist aesthetic.", "- Highlighted fast-paced sales\n- Emphasized visual merchandising")
    else:
        return ("Standard corporate environment.", "- Developed key client relationships\n- Managed project timelines efficiently")

async def run_scraper():
    conn, cursor = setup_db()
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        await page.goto('https://news.ycombinator.com/jobs')

        job_titles = await page.locator('.titleline > a').all_inner_texts()
        
        # Take only the top 3 jobs as per task
        for i, title in enumerate(job_titles[:3]):
            company = "Y Combinator" # Mock company
            mock_distance_km = 12.5 # Mock distance
            vibe, resume_bullets = analyze_role(title)
            status = 'PENDING'

            cursor.execute('''
                INSERT INTO jobs (title, company, distance_km, vibe, resume_bullets, status)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (title, company, mock_distance_km, vibe, resume_bullets, status))
            
        conn.commit()
        await browser.close()
    
    conn.close()
    print("DATA ACQUISITION PIPELINE COMPLETE")

if __name__ == '__main__':
    asyncio.run(run_scraper())
