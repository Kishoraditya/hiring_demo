#!/usr/bin/env python3
"""
Role Research Agent - Main Application
A comprehensive AI-powered research agent for product roles
"""

import os
import sys
import asyncio
import json
import sqlite3
import logging
from datetime import datetime
from typing import List, Dict, Optional, Any
from dataclasses import dataclass, asdict
from pathlib import Path

# Load environment variables from .env file if it exists
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # dotenv not installed, continue without it

import aiohttp
import asyncpg
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
import uvicorn
from duckduckgo_search import DDGS
from bs4 import BeautifulSoup
from playwright.async_api import async_playwright
import openai
from openai import AsyncOpenAI
import streamlit as st
import requests

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('role_research_agent.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Configuration
class Config:
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///role_research.db")
    SERPER_API_KEY = os.getenv("SERPER_API_KEY", "")
    TAVILY_API_KEY = os.getenv("TAVILY_API_KEY", "")
    MAX_SEARCH_RESULTS = 10
    MAX_CONTENT_LENGTH = 5000

# Pydantic Models
class RoleInput(BaseModel):
    job_role: str = Field(..., description="Specific product role (e.g., Product Manager)")
    experience_level: str = Field(..., description="Entry, Mid, or Senior")
    industry: str = Field(..., description="Industry domain (e.g., Fintech, SaaS)")
    role_type: str = Field(..., description="Role type (e.g., B2B SaaS, B2C)")

class Source(BaseModel):
    name: str
    description: str
    writer: str
    url: str
    scraped_at: datetime = Field(default_factory=datetime.now)

class ResearchResult(BaseModel):
    role_input: RoleInput
    day_to_day_tasks: List[str]
    technical_skills: List[str]
    soft_skills: List[str]
    ai_automation_potential: str
    best_practices: List[str]
    portfolio_requirements: List[str]
    job_search_keywords: List[str]
    salary_range: str
    sources: List[Source]
    generated_at: datetime = Field(default_factory=datetime.now)

# Database Manager
class DatabaseManager:
    def __init__(self, db_path: str = "role_research.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize SQLite database with required tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Sources table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sources (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                description TEXT,
                writer TEXT,
                url TEXT UNIQUE NOT NULL,
                scraped_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                content_hash TEXT
            )
        ''')
        
        # Research results table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS research_results (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                job_role TEXT NOT NULL,
                experience_level TEXT NOT NULL,
                industry TEXT NOT NULL,
                role_type TEXT NOT NULL,
                result_json TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def add_source(self, source: Source) -> bool:
        """Add a new source to the database"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute('''
                INSERT OR IGNORE INTO sources (name, description, writer, url, scraped_at)
                VALUES (?, ?, ?, ?, ?)
            ''', (source.name, source.description, source.writer, source.url, source.scraped_at))
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            logger.error(f"Error adding source: {e}")
            return False
    
    def save_research_result(self, result: ResearchResult) -> bool:
        """Save research result to database"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO research_results (job_role, experience_level, industry, role_type, result_json)
                VALUES (?, ?, ?, ?, ?)
            ''', (
                result.role_input.job_role,
                result.role_input.experience_level,
                result.role_input.industry,
                result.role_input.role_type,
                result.model_dump_json()
            ))
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            logger.error(f"Error saving research result: {e}")
            return False

# Web Search Manager
class SearchManager:
    def __init__(self):
        self.ddgs = DDGS()
    
    async def search_web(self, query: str, max_results: int = 10) -> List[Dict[str, str]]:
        """Perform web search using DuckDuckGo"""
        try:
            results = []
            for result in self.ddgs.text(query, max_results=max_results):
                results.append({
                    'title': result.get('title', ''),
                    'url': result.get('href', ''),
                    'snippet': result.get('body', '')
                })
            return results
        except Exception as e:
            logger.error(f"Search error: {e}")
            return []
    
    def generate_search_queries(self, role_input: RoleInput) -> List[str]:
        """Generate targeted search queries for the role"""
        queries = [
            f"{role_input.experience_level} {role_input.job_role} day to day tasks {role_input.industry}",
            f"{role_input.job_role} skills requirements {role_input.role_type}",
            f"{role_input.job_role} salary range {role_input.industry} {role_input.experience_level}",
            f"{role_input.job_role} portfolio examples {role_input.industry}",
            f"{role_input.job_role} best practices {role_input.role_type}",
            f"AI automation {role_input.job_role} future",
            f"{role_input.job_role} interview keywords {role_input.industry}"
        ]
        return queries

# Web Scraper
class WebScraper:
    def __init__(self):
        self.session = None
    
    async def scrape_url(self, url: str) -> Optional[str]:
        """Scrape content from URL using Playwright"""
        try:
            async with async_playwright() as p:
                browser = await p.chromium.launch(headless=True)
                page = await browser.new_page()
                
                # Set user agent
                await page.set_extra_http_headers({
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                })
                
                # Reduced timeout and more lenient wait condition
                await page.goto(url, timeout=15000, wait_until='domcontentloaded')
                content = await page.content()
                await browser.close()
                
                return self.extract_text_from_html(content)
        except Exception as e:
            logger.error(f"Scraping error for {url}: {e}")
            return None
    
    def extract_text_from_html(self, html: str) -> str:
        """Extract clean text from HTML using BeautifulSoup"""
        soup = BeautifulSoup(html, 'html.parser')
        
        # Remove script and style elements
        for script in soup(['script', 'style', 'nav', 'footer', 'header']):
            script.decompose()
        
        # Get text
        text = soup.get_text()
        
        # Clean up text
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        text = ' '.join(chunk for chunk in chunks if chunk)
        
        return text[:Config.MAX_CONTENT_LENGTH]

# LLM Integration
class LLMProcessor:
    def __init__(self):
        if not Config.OPENAI_API_KEY:
            logger.error("OpenAI API key is missing! Please set OPENAI_API_KEY environment variable.")
            raise ValueError("OpenAI API key is required but not provided")
        self.client = AsyncOpenAI(api_key=Config.OPENAI_API_KEY)
    
    async def analyze_content(self, content: str, role_input: RoleInput, source_url: str) -> Dict[str, Any]:
        """Analyze scraped content using LLM"""
        system_prompt = """
        You are an expert job market analyst specializing in product roles. 
        Extract detailed, actionable information about the given role.
        Always provide specific, practical insights with clear categorization.
        """
        
        user_prompt = f"""
        Analyze this content for the role: {role_input.job_role} 
        Experience Level: {role_input.experience_level}
        Industry: {role_input.industry}
        Role Type: {role_input.role_type}
        
        Source: {source_url}
        Content: {content}
        
        Extract and categorize:
        1. Day-to-day tasks (specific activities)
        2. Technical skills required
        3. Soft skills required  
        4. AI automation potential and impact
        5. Best practices for success
        6. Portfolio/proof requirements
        7. Relevant job search keywords
        8. Salary insights if available
        
        Return as JSON with these exact keys:
        {{
            "day_to_day_tasks": ["task1", "task2"],
            "technical_skills": ["skill1", "skill2"],
            "soft_skills": ["skill1", "skill2"],
            "ai_automation_potential": "description",
            "best_practices": ["practice1", "practice2"],
            "portfolio_requirements": ["req1", "req2"],
            "job_search_keywords": ["keyword1", "keyword2"],
            "salary_insights": "range or description"
        }}
        """
        
        try:
            response = await self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.3,
                max_tokens=1500
            )
            
            content = response.choices[0].message.content
            # Try to parse as JSON
            try:
                return json.loads(content)
            except json.JSONDecodeError:
                # Fallback: extract JSON from markdown code blocks
                import re
                json_match = re.search(r'```json\n(.*?)\n```', content, re.DOTALL)
                if json_match:
                    return json.loads(json_match.group(1))
                else:
                    logger.warning(f"Could not parse LLM response as JSON: {content}")
                    return {}
                    
        except Exception as e:
            logger.error(f"LLM processing error: {e}")
            return {}

# Main Research Agent
class RoleResearchAgent:
    def __init__(self):
        self.db_manager = DatabaseManager()
        self.search_manager = SearchManager()
        self.scraper = WebScraper()
        self.llm_processor = LLMProcessor()
    
    async def research_role(self, role_input: RoleInput) -> ResearchResult:
        """Main research orchestration method"""
        logger.info(f"Starting research for: {role_input.job_role} - {role_input.experience_level}")
        
        # Generate search queries
        queries = self.search_manager.generate_search_queries(role_input)
        
        all_results = []
        sources = []
        
        # Search and scrape for each query
        for i, query in enumerate(queries, 1):
            logger.info(f"Searching ({i}/{len(queries)}): {query}")
            search_results = await self.search_manager.search_web(query, max_results=2)  # Reduced from 3 to 2
            
            for j, result in enumerate(search_results, 1):
                url = result['url']
                logger.info(f"Processing URL {j}/{len(search_results)}: {url}")
                content = await self.scraper.scrape_url(url)
                
                if content:
                    # Analyze with LLM
                    analysis = await self.llm_processor.analyze_content(content, role_input, url)
                    if analysis:
                        all_results.append(analysis)
                        
                        # Create source
                        source = Source(
                            name=f"Insights: {result['title'][:100]}",
                            description=result['snippet'][:200],
                            writer=url.split('/')[2] if '/' in url else "Unknown",
                            url=url
                        )
                        sources.append(source)
                        self.db_manager.add_source(source)
        
        # Synthesize results
        synthesized = self.synthesize_results(all_results, role_input)
        
        # If no results were found, create a basic response
        if not all_results:
            logger.warning("No analysis results found, creating basic response")
            synthesized = {
                "day_to_day_tasks": ["Research and analyze market trends", "Collaborate with cross-functional teams"],
                "technical_skills": ["Product management tools", "Data analysis"],
                "soft_skills": ["Communication", "Leadership", "Problem-solving"],
                "ai_automation_potential": "AI can assist with data analysis and routine tasks",
                "best_practices": ["Focus on user needs", "Iterate based on feedback"],
                "portfolio_requirements": ["Case studies", "Product launches"],
                "job_search_keywords": [f"{role_input.job_role}", f"{role_input.industry}", "product management"],
                "salary_range": "Data not available"
            }
        
        # Create final result
        research_result = ResearchResult(
            role_input=role_input,
            sources=sources,
            **synthesized
        )
        
        # Save to database
        self.db_manager.save_research_result(research_result)
        
        logger.info(f"Research completed for: {role_input.job_role}")
        return research_result
    
    def synthesize_results(self, results: List[Dict], role_input: RoleInput) -> Dict[str, Any]:
        """Synthesize multiple analysis results into a comprehensive report"""
        synthesized = {
            "day_to_day_tasks": [],
            "technical_skills": [],
            "soft_skills": [],
            "ai_automation_potential": "",
            "best_practices": [],
            "portfolio_requirements": [],
            "job_search_keywords": [],
            "salary_range": "Data not available"
        }
        
        # Aggregate lists
        for result in results:
            for key in ["day_to_day_tasks", "technical_skills", "soft_skills", "best_practices", "portfolio_requirements", "job_search_keywords"]:
                if key in result and isinstance(result[key], list):
                    synthesized[key].extend(result[key])
        
        # Remove duplicates and clean
        for key in ["day_to_day_tasks", "technical_skills", "soft_skills", "best_practices", "portfolio_requirements", "job_search_keywords"]:
            synthesized[key] = list(set([item for item in synthesized[key] if item and len(item.strip()) > 2]))
        
        # Handle text fields
        automation_insights = [r.get("ai_automation_potential", "") for r in results if r.get("ai_automation_potential")]
        if automation_insights:
            synthesized["ai_automation_potential"] = automation_insights[0]  # Take first meaningful insight
        
        salary_insights = [r.get("salary_insights", "") for r in results if r.get("salary_insights")]
        if salary_insights:
            synthesized["salary_range"] = salary_insights[0]
        
        return synthesized

# FastAPI Application
app = FastAPI(
    title="Role Research Agent API",
    description="AI-powered research agent for product roles",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global agent instance
research_agent = RoleResearchAgent()

def validate_api_keys():
    """Validate that required API keys are present"""
    issues = []
    if not Config.OPENAI_API_KEY:
        issues.append("OpenAI API key is missing")
    if not Config.TAVILY_API_KEY and not Config.SERPER_API_KEY:
        issues.append("No search API key found (TAVILY_API_KEY or SERPER_API_KEY)")
    return issues

@app.post("/research", response_model=ResearchResult)
async def research_role_endpoint(role_input: RoleInput):
    """Research a specific role and return comprehensive insights"""
    try:
        # Validate API keys first
        api_issues = validate_api_keys()
        if api_issues:
            raise HTTPException(status_code=500, detail=f"API Configuration Issues: {'; '.join(api_issues)}")
        
        result = await research_agent.research_role(role_input)
        return result
    except Exception as e:
        logger.error(f"API error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health_check():
    """Health check endpoint with API key validation"""
    api_issues = validate_api_keys()
    return {
        "status": "healthy" if not api_issues else "unhealthy",
        "api_issues": api_issues,
        "timestamp": datetime.now().isoformat()
    }

@app.get("/sources")
async def get_sources():
    """Get all sources from database"""
    try:
        conn = sqlite3.connect(research_agent.db_manager.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM sources ORDER BY scraped_at DESC LIMIT 50")
        sources = cursor.fetchall()
        conn.close()
        
        return {
            "sources": [
                {
                    "id": s[0], "name": s[1], "description": s[2], 
                    "writer": s[3], "url": s[4], "scraped_at": s[5]
                } for s in sources
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# CLI Interface
def main_cli():
    """Command line interface for the research agent"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Role Research Agent CLI")
    parser.add_argument("--role", required=True, help="Job role (e.g., 'Product Manager')")
    parser.add_argument("--level", required=True, choices=["Entry", "Mid", "Senior"], help="Experience level")
    parser.add_argument("--industry", required=True, help="Industry (e.g., 'Fintech')")
    parser.add_argument("--type", required=True, help="Role type (e.g., 'B2B SaaS')")
    parser.add_argument("--output", help="Output file path (JSON)")
    
    args = parser.parse_args()
    
    role_input = RoleInput(
        job_role=args.role,
        experience_level=args.level,
        industry=args.industry,
        role_type=args.type
    )
    
    # Run research
    agent = RoleResearchAgent()
    result = asyncio.run(agent.research_role(role_input))
    
    # Output
    if args.output:
        with open(args.output, 'w') as f:
            f.write(result.model_dump_json(indent=2))
        print(f"Results saved to {args.output}")
    else:
        print(result.model_dump_json(indent=2))

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "cli":
        main_cli()
    else:
        # Run FastAPI server
        uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")

