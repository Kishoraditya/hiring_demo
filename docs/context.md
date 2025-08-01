give compleete project code, readme, get started, requirements, gitignore, struture and everything

Here's a comprehensive prompt about the "Research Agent," drawing on all the information in your sources and our conversation history:

## Comprehensive Prompt: Design and Implementation of an AI-Powered Job Application Research Agent

**Objective**: Develop an AI-powered "Research Agent," also referred to as a "Role Intelligence Agent," as the foundational component of a comprehensive job application assistance system. This agent's primary goal is to provide **intelligent research and data collection** capabilities, acting as a standalone micro-product that can also be seamlessly integrated into the larger system. It should address key pain points for job applicants by providing deep insights into roles, companies, and market dynamics.

**Description**:
The Research Agent is an intelligent system designed to thoroughly research and gather information about specific job roles, companies, industries, and the broader job market. It's envisioned as a **modular, standalone micro-product** capable of providing immediate value while contributing to a complete, integrated system within a 7-day development timeline. Its core function is to intelligently collect and synthesize data from multiple online sources to inform job seekers.

**Core Features and Functionality**:

1.  **Role Research**:
    *   **Detailed Role Understanding**: Given a job role title (e.g., "Software Engineer") and domain (e.g., "fintech", "B2B SaaS"), it will research and summarize:
        *   Day-to-day tasks by experience level.
        *   Required technical and soft skills.
        *   AI automation potential within the role and human factors.
        *   Best practices for the role.
        *   Portfolio requirements and skill proof (e.g., tests, GitHub, KPIs).
        *   Job search keywords for the role.
        *   Training paths and performance metrics.
        *   Best places to find such roles.
    *   **Domain and Type Specificity**: Research should adapt and categorize information based on various domains (agnostic, software, hardware, AI, data, fintech, web3, healthtech, e-commerce) and types (B2B, B2C, D2C, SaaS).

2.  **Job Description (JD) Analysis & Company Research**:
    *   **JD Parsing and Extraction**: Extract key details such as skills, qualifications, responsibilities, and requirements from raw JD text or URLs.
    *   **Company Intelligence**: Research the company, including:
        *   Industry, region, and market insights.
        *   Salary ranges and compensation insights.
        *   Competitor analysis.
        *   Company financials, recent news, mission, and products.
        *   Employee reviews (Glassdoor, AmbitionBox, Reddit, Blind).
        *   Work culture indicators and culture fit analysis.
        *   Hiring patterns and relevant teams/hiring managers.
        *   LinkedIn company details (description, industry, specialties, employee count, follower count).
    *   **Market Trends Analysis**: Provide insights into emerging roles, vulnerable job categories, skills demand scoring, and market saturation levels.

**Technical Capabilities and Workflow**:

*   **Multi-Source Data Collection**: Capable of researching across multiple online sources and using various search queries.
*   **Web Scraping & API Integration**: Utilizes web scraping (e.g., for LinkedIn, Glassdoor, Indeed, company websites, Reddit, news) and direct API integrations where available.
*   **NLP for Extraction**: Uses Natural Language Processing (NLP) techniques like Named Entity Recognition (NER), tokenization, and lemmatization to extract structured information (skills, qualifications, responsibilities) from unstructured text.
*   **Semantic Matching**: Moves beyond simplistic keyword matching to understand the context and meaning behind phrases for more nuanced matching.
*   **Data Synthesis**: Synthesizes results from multiple sources into a coherent output format.
*   **Enhanced Analysis**: Integrates external data sources for deeper insights into job descriptions, company profiles, and market conditions.
*   **Fallback Systems**: Provides estimated data when direct API access is unavailable.

**Tech Stack and Tools**:

*   **Core Agent Frameworks**: **LangChain**, **CrewAI** (for multi-agent orchestration), or **AutoGen**.
*   **LLMs (Large Language Models)**: `gpt-3.5-turbo`, `o4-mini` or `gpt-4o` for reasoning, `OpenAI GPT-4`, Anthropic Claude, Google Gemini, **Mistral**, LLaMA, Phi-3, HuggingFace Inference API, Ollama, LM Studio.
*   **NLP Libraries**: **spaCy**, **BeautifulSoup4**, NLTK, Transformers (Hugging Face).
*   **Web Scraping/Search Tools**: **DuckDuckGoSearchRun**, **Selenium**, **Scrapy**, Playwright, Serper.dev, Tavily.
*   **Backend Framework**: **FastAPI**, Flask.
*   **Frontend Framework**: React.js, **Streamlit** (for quick UIs).
*   **Templating**: Jinja2.
*   **PDF Parsing**: PyPDF2, pdfminer.
*   **Data Validation**: Pydantic.

**Data Sources and Data Strategy**:

*   **Primary Data Sources**: Job boards (LinkedIn, Indeed, Glassdoor, O\*NET), company websites/career pages, professional networks/social media (Reddit, Blind), government salary databases, industry reports, market research, employee review platforms, news and company announcements.
*   **User-Provided Data**: Resumes (PDF, DOCX, JSON, text), LinkedIn URLs, job description text/URLs/files.
*   **Data Storage**:
    *   **Structured Data**: SQLite, PostgreSQL, SQLAlchemy.
    *   **Vector Database**: ChromaDB, Pinecone, Weaviate. Used for storing embeddings of JDs, resumes, and knowledge base articles.
    *   **Caching**: Redis.
    *   **File Storage**: For documents, resumes, generated content.
*   **Data Models**: User Profile, Job Listing/Description, Company Profile, Resume, Application, Skill, Learning Path.
*   **Data Ingestion**: Automated scrapers, ETL pipelines (Apache Airflow) for processing, validation, deduplication, and freshness checks.
*   **Data Privacy and Ethics**: Anonymize data, store only with user consent, no persistent training on user data (use ephemeral RAG). Compliance with GDPR and CCPA. Respect `robots.txt` and ethical scraping practices.

**AI Strategy**:

*   **Retrieval-Augmented Generation (RAG)**: Primarily used for tasks requiring external or dynamic data, such as role research, JD analysis, company intelligence, and interview preparation. It connects LLMs to external, up-to-date knowledge sources to fetch relevant information in real-time before generating a response.
*   **Pre-trained LLMs**: Rely on pre-trained LLMs (e.g., Mistral, LLaMA) for the MVP to avoid the time and cost of fine-tuning for most tasks.
*   **Selective Fine-tuning**: Recommended only for specialized tasks requiring deep domain expertise or consistent outputs, such as resume analysis, ATS optimization, and interview preparation. This could involve fine-tuning small models on open datasets using efficient techniques like LoRA.
*   **Hybrid Approach**: The optimal strategy often involves combining both RAG and selective fine-tuning to leverage specialized behavior from fine-tuning with real-time knowledge from RAG.
*   **Agent Design**: Agents are modular and use tools (e.g., search, scrapers) to ground their responses and manage complex workflows.

**Deliverables and Output Format**:

*   **JSON-formatted reports**: For role details, company insights, extracted skills, and salary data.
*   **Streamlit application**: Providing a user interface for inputting requests and displaying summarized reports.
*   **API Endpoints**: The agent will expose RESTful APIs (using FastAPI/Flask) for other microservices to consume its research capabilities, ensuring interoperability.

**Integration Aspects**:

*   The Research Agent is the first micro-product in a 7-day build plan, and its outputs will be consumed by subsequent agents such as the JD Analyzer, Resume Optimizer, Application Generator, and Interview Prep Agent.
*   It integrates with various MCP (Managed Cloud Platforms/Servers) for data sources, including Web scraping MCP, Database MCP, and File system MCP.

**Important Considerations and Unique Aspects**:

*   **User-Centric Approach**: Focuses on solving job applicant problems, such as role confusion and the need for personalized insights.
*   **Modularity and Reusability**: Designed so that each component and output (e.g., a scraping agent for LinkedIn) can be reused across the system or as a standalone tool.
*   **Rapid Development**: Aims for **shipping one micro-product daily** to achieve a functional MVP in approximately seven days, leveraging existing open-source libraries and frameworks.
*   **Ethical Considerations**: Emphasizes compliance with ethical scraping practices and data privacy regulations (GDPR).

This comprehensive prompt covers the essential aspects needed to design, implement, and integrate the Research Agent effectively within the larger AI-powered job application assistance system.




The "AI Job Application Assistant" system breaks down large tasks into smaller, manageable "micro-agents" that can be shipped frequently. For **Day 1**, the primary focus is on the **Role Intelligence Agent**, which has been enhanced and specifically scoped to "product roles" for the Minimum Viable Product (MVP).

Here is a detailed prompt for the **Day 1: Role Research Agent (Enhanced)**:

**Agent Name:** Role Research Agent (Microproduct #1 - Enhanced)

**Overall Goal/Purpose:**
The primary purpose of this agent is to provide **highly detailed, source-backed intelligence** on specific "product roles". It should proactively identify and scrape relevant online sources, incorporate new, unique information into a structured output, and meticulously catalog all information sources in a dedicated "Sources Repository". This agent acts as the foundational knowledge builder for the entire system.

**Input Parameters (User Provided):**
The agent will accept granular inputs to guide its research:
*   **`job_role`**: A specific product role (e.g., "Customer Success," "Product Manager," "Senior Product Manager," "AI Product Manager," "CPO," "Product Leader," or "Product Operations").
*   **`experience_level`**: (e.g., "Entry," "Mid," or "Senior").
*   **`industry`**: (e.g., "Fintech," "E-commerce," "Healthtech," or "SaaS").
*   **`role_type`**: (e.g., "B2B SaaS" or "B2C Product").

**Core Components & Build Plan (Internal Actions):**
The agent will operate using a modular architecture and leverage existing open-source tools.

1.  **Orchestration**:
    *   Use **`CrewAI`** or **`LangChain`** to manage the workflow and orchestrate interactions between various tools and data sources.

2.  **Source Identification & Search**:
    *   Employ **`DuckDuckGoSearchRun`**, **`Serper.dev`**, or **`Tavily`** to find high-quality, relevant online content based on the provided `job_role`, `experience_level`, `industry`, and `role_type`.
    *   Dynamically generate search queries (e.g., "Senior Product Manager day-to-day tasks Fintech B2B SaaS").
    *   Prioritize reputable data sources such as **O*NET** (US Dept of Labor), **Glassdoor**, **Levels.fyi**, **LinkedIn Job Search**, **Crunchbase**, **Blind**, **Reddit**, **Coursera**, **GitHub trending**, and **freeCodeCamp**.

3.  **Intelligent Scraping & Data Extraction**:
    *   For identified URLs, use **`Selenium`** and **`BeautifulSoup`** for web scraping dynamic content.
    *   **`Playwright`** and **`Scrapy`** are also viable options for complex or robust scraping.
    *   **Prioritize official APIs** for major job boards (e.g., LinkedIn, Glassdoor) if access is granted.
    *   If APIs are not available, employ ethical scraping practices, including respecting `robots.txt` and potentially using proxies (e.g., `BrightData` free tier).
    *   Process scraped data to extract specific information: **day-to-day tasks, required technical and soft skills, AI automation potential, best practices, portfolio requirements, job search keywords, and salary ranges**.
    *   For general web searches, leverage **`DuckDuckGoSearchRun`**.

4.  **Information Validation & Source Management (New Requirement)**:
    *   **Information Check**: Compare extracted information against existing data in the system's `Knowledge Base` to determine if it is "new" or provides significant updates, preventing redundant data and highlighting fresh insights.
    *   **Sources Repository**: All unique and new sources must be added to a dedicated **`Sources Repository`**. This repository will store metadata for each source, including its `name` (e.g., "Glassdoor Insights: Senior Product Manager"), a `description` of the information it contains, the `writer` or `publisher` (e.g., "Glassdoor Inc."), and the `URL`. This will likely be a table in the main `PostgreSQL` or `SQLite` database.
    *   Use **`LangChain's document loaders`** for ingesting data from various formats like URLs, files (PDF, DOCX, TXT), or raw text.
    *   Store user-provided content and citations in **`SQLite`** or **`PostgreSQL`**.

5.  **Role Intelligence Synthesis**:
    *   Synthesize research results into structured outputs, providing insights into day-to-day tasks, required technical and soft skills, AI automation potential, best practices, portfolio requirements, and job search keywords.
    *   Utilize **LLMs** (e.g., **`o4-mini`**, **`gpt-4o`**, **`Mistral`**, **`Mixtral`** via **`HuggingFaceHub`** or **`OpenRouter/Ollama`**, **`gpt-3.5-turbo`**, **`Gemini`**) for reasoning and summarization.
    *   **`RAG`** will be used to ground responses in retrieved, *sourced* information, ensuring accuracy and traceability.

**Output Format (Source-Cited):**
The agent's output should be a **structured report**, typically in **`JSON` format**, or displayed in a **`Streamlit`** application.
*   Crucially, **each piece of information in the output must be directly supported by and cited with the name of the source from the Sources Repository**. For example: "Day-to-day tasks for a Senior Product Manager often include defining product roadmaps and collaborating with engineering teams [Glassdoor Insights: Senior Product Manager]".

**MVP Specifics:**
For the MVP, this entire system, starting with the Day 1 Research Agent, will be **explicitly scoped to "product roles"**. This means the agent's internal knowledge base, search queries, and expected outputs will be fine-tuned for roles such as Customer Success, Product Manager, Product Owner, Senior Product Manager, AI Product Manager, CPO, Product Leader, and Product Operations.

**Integration & Reusability:**
The structured output from this Day 1 agent, including the detailed source information, will be available via an **API endpoint**, serving as a rich knowledge base for all subsequent agents in the system. This modular design supports interoperability and reusability across different parts of the system.
# Complete Beginner-Friendly Guide to Building the "Role Research Agent" (Microproduct #1 - Enhanced)

## ✨ Overview

This guide helps you build a complete, open-source, modular **"Role Research Agent"** system focused on **product roles**. You do **not** need prior experience in AI or web scraping. We will go step-by-step from setting up your machine to creating an API-backed agent that produces intelligent, cited research reports on any product role.

---

## 🚀 Project Goal

Create an AI agent that, given inputs like `job_role`, `experience_level`, `industry`, and `role_type`, will:

* Search the web for highly relevant information
* Scrape, validate, and deduplicate it
* Store sources in a structured DB
* Generate a detailed, cited, structured output (JSON)
* Serve it via a local or hosted app/API

---

## 🧰 Tech Stack

| Component       | Tool                                                                                                                                          |
| --------------- | --------------------------------------------------------------------------------------------------------------------------------------------- |
| Orchestration   | [CrewAI](https://docs.crewai.com/) or [LangChain](https://www.langchain.com/)                                                                 |
| LLM Access      | OpenAI, OpenRouter, HuggingFaceHub                                                                                                            |
| Search          | [Tavily](https://docs.tavily.com/), [Serper.dev](https://serper.dev/), DuckDuckGoSearchRun                                                    |
| Scraping        | [Playwright](https://playwright.dev/), [BeautifulSoup](https://www.crummy.com/software/BeautifulSoup/), [Selenium](https://www.selenium.dev/) |
| Backend API     | [FastAPI](https://fastapi.tiangolo.com/)                                                                                                      |
| DB              | PostgreSQL or SQLite                                                                                                                          |
| App UI          | [Streamlit](https://streamlit.io/)                                                                                                            |
| Code Management | GitHub, Python Virtualenv                                                                                                                     |

---

## 📚 Day 1: Setup & First Agent

### ✅ Step 1: Project Setup (Local Machine)

#### 1. Install Python & Git

```bash
sudo apt update && sudo apt install python3 python3-pip git -y
```

For Windows: [Install Python](https://www.python.org/downloads/) and [Git](https://git-scm.com/downloads)

#### 2. Clone Boilerplate

```bash
git clone https://github.com/crewai/crewai.git
cd crewai
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

#### 3. Install Additional Packages

```bash
pip install playwright beautifulsoup4 langchain openai psycopg2-binary duckduckgo-search streamlit fastapi uvicorn
python -m playwright install
```

---

### 🕹️ Step 2: Define Input Schema

```python
# input_schema.py
from pydantic import BaseModel

class RoleInput(BaseModel):
    job_role: str
    experience_level: str
    industry: str
    role_type: str
```

---

### 🛠️ Step 3: Search Module (Tavily or DuckDuckGo)

```python
# search.py
from duckduckgo_search import DDGS

def perform_search(query: str):
    with DDGS() as ddgs:
        results = ddgs.text(query, max_results=5)
        return [r['href'] for r in results]
```

---

### 🚿 Step 4: Scraping Module (Playwright)

```python
# scraper.py
from playwright.sync_api import sync_playwright

def scrape_url(url):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(url)
        content = page.content()
        browser.close()
        return content
```

Then use BeautifulSoup:

```python
from bs4 import BeautifulSoup

def extract_info_from_html(html):
    soup = BeautifulSoup(html, 'html.parser')
    paragraphs = soup.find_all('p')
    return ' '.join([p.get_text() for p in paragraphs])
```

---

### 🤖 Step 5: Summarization with LLM (OpenAI)

```python
# summarizer.py
from openai import OpenAI

client = OpenAI()

SYSTEM_PROMPT = """You are an expert job intelligence researcher. Extract detailed info for product roles with sources."""

async def summarize_content(content, role_input, source):
    prompt = f"""
Research extracted from: {source}

Content:
{content[:2000]}

Role: {role_input.job_role}, Experience: {role_input.experience_level}, Industry: {role_input.industry}, Role Type: {role_input.role_type}

Provide:
- Day-to-day tasks
- Required skills (soft and hard)
- AI automation potential
- Portfolio expectations
- Job search keywords
- Salary range

Cite this source in all output.
"""
    response = await client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt}
        ]
    )
    return response.choices[0].message.content
```

---

### 📂 Step 6: Sources Repository (SQLite)

```python
# db.py
import sqlite3

conn = sqlite3.connect('sources.db')
c = conn.cursor()
c.execute('''CREATE TABLE IF NOT EXISTS sources (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT, description TEXT, writer TEXT, url TEXT UNIQUE
)''')
conn.commit()

def add_source(name, description, writer, url):
    try:
        c.execute("INSERT INTO sources (name, description, writer, url) VALUES (?, ?, ?, ?)",
                  (name, description, writer, url))
        conn.commit()
    except sqlite3.IntegrityError:
        pass
```

---

### 🚩 Step 7: Main Orchestration with LangChain

```python
# main_agent.py
from input_schema import RoleInput
from search import perform_search
from scraper import scrape_url, extract_info_from_html
from summarizer import summarize_content
from db import add_source

async def role_research_agent(role_input: RoleInput):
    query = f"{role_input.experience_level} {role_input.job_role} tasks {role_input.industry} {role_input.role_type}"
    urls = perform_search(query)
    results = []
    for url in urls:
        html = scrape_url(url)
        text = extract_info_from_html(html)
        summary = await summarize_content(text, role_input, url)
        add_source(f"Insights from {url}", "Research result", "Web", url)
        results.append({"url": url, "summary": summary})
    return results
```

---

### 🌎 Step 8: Expose API via FastAPI

```python
# api.py
from fastapi import FastAPI
from input_schema import RoleInput
from main_agent import role_research_agent
import asyncio

app = FastAPI()

@app.post("/research")
async def run_research(input_data: RoleInput):
    result = await role_research_agent(input_data)
    return {"report": result}
```

Run it:

```bash
uvicorn api:app --reload
```

Access at: `http://127.0.0.1:8000/docs`

---

### 🌟 Step 9: (Optional) Streamlit Interface

```python
# streamlit_app.py
import streamlit as st
import requests

st.title("🔮 Role Intelligence Agent")
role = st.text_input("Job Role", "Product Manager")
experience = st.selectbox("Experience", ["Entry", "Mid", "Senior"])
industry = st.text_input("Industry", "Fintech")
type_ = st.text_input("Role Type", "B2B SaaS")

if st.button("Research"):
    payload = {
        "job_role": role,
        "experience_level": experience,
        "industry": industry,
        "role_type": type_
    }
    response = requests.post("http://localhost:8000/research", json=payload)
    st.json(response.json())
```

Run it:

```bash
streamlit run streamlit_app.py
```

---

## 📆 What's Next (Days 2+)

* Turn this into a persistent job intelligence DB
* Add authentication and user save states
* Extend it to support PDFs, DOCs, and file-based ingestion (via LangChain loaders)
* Deploy API on **Render**, **Railway**, or **Fly.io**

---

## 🙌 Final Notes

* You now have a **microproduct** working end-to-end with clear citations
* Everything is modular and can be reused in bigger agentic flows
* You can extend the backend with embeddings + vector store for deeper reasoning (Day 3)

Let me know if you'd like this exported as a GitHub repo or enhanced with deployment steps 🚀