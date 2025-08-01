#!/usr/bin/env python3
"""
Enhanced Role Research Agent with:
- Duplicate search prevention (3-month cache)
- Multimodal file support (PDF, DOCX, URLs)
- Semantic linking and chunking
- Vector RAG with metadata strategy
- Advanced MCP integration
- Complete API exposure
"""

import os
import sys
import asyncio
import json
import sqlite3
import logging
import hashlib
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Any, Union
from dataclasses import dataclass, asdict
from pathlib import Path
import pickle

# Enhanced imports
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

import aiohttp
import asyncpg
from fastapi import FastAPI, HTTPException, Depends, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
import uvicorn

# Enhanced scraping and processing
from playwright.async_api import async_playwright
from bs4 import BeautifulSoup
import PyPDF2
from docx import Document
import fitz  # PyMuPDF for better PDF handling

# Vector and semantic processing
import numpy as np
from sentence_transformers import SentenceTransformer
import faiss
from sklearn.feature_extraction.text import TfidfVectorizer

# MCP Integration
try:
    from mcp import ClientSession, StdioServerParameters
    MCP_AVAILABLE = True
except ImportError:
    MCP_AVAILABLE = False

# LLM Integration
import openai
from openai import AsyncOpenAI

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('enhanced_role_research_agent.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Enhanced Configuration
class EnhancedConfig:
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///enhanced_role_research.db")
    SERPER_API_KEY = os.getenv("SERPER_API_KEY", "")
    TAVILY_API_KEY = os.getenv("TAVILY_API_KEY", "")
    MAX_SEARCH_RESULTS = 10
    MAX_CONTENT_LENGTH = 5000
    CACHE_DURATION_DAYS = 90  # 3 months
    CHUNK_SIZE = 1000
    CHUNK_OVERLAP = 200
    VECTOR_DIMENSION = 768  # For sentence transformers

# Enhanced Pydantic Models
class EnhancedRoleInput(BaseModel):
    job_role: str = Field(..., description="Specific product role (e.g., Product Manager)")
    experience_level: str = Field(..., description="Entry, Mid, or Senior")
    industry: str = Field(..., description="Industry domain (e.g., Fintech, SaaS)")
    role_type: str = Field(..., description="Role type (e.g., B2B SaaS, B2C)")
    custom_files: Optional[List[str]] = Field(default=[], description="List of file paths or URLs to analyze")
    use_cache: bool = Field(default=True, description="Use cached results if available")

class EnhancedSource(BaseModel):
    name: str
    description: str
    writer: str
    url: str
    source_type: str = Field(default="web", description="web, pdf, docx, url")
    content_hash: str
    scraped_at: datetime = Field(default_factory=datetime.now)
    metadata: Dict[str, Any] = Field(default_factory=dict)

class Chunk(BaseModel):
    id: str
    content: str
    source_id: str
    chunk_index: int
    embedding: Optional[List[float]] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)

class EnhancedResearchResult(BaseModel):
    role_input: EnhancedRoleInput
    day_to_day_tasks: List[str]
    technical_skills: List[str]
    soft_skills: List[str]
    ai_automation_potential: str
    best_practices: List[str]
    portfolio_requirements: List[str]
    job_search_keywords: List[str]
    salary_range: str
    sources: List[EnhancedSource]
    chunks: List[Chunk]
    semantic_graph: Dict[str, Any] = Field(default_factory=dict)
    generated_at: datetime = Field(default_factory=datetime.now)
    cache_hit: bool = False

# Enhanced Database Manager with Caching
class EnhancedDatabaseManager:
    def __init__(self, db_path: str = "enhanced_role_research.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize enhanced SQLite database with caching and vector support"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Enhanced sources table with content hashing
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sources (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                description TEXT,
                writer TEXT,
                url TEXT UNIQUE NOT NULL,
                source_type TEXT DEFAULT 'web',
                content_hash TEXT UNIQUE,
                scraped_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                metadata TEXT,
                last_accessed TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Research results with caching
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS research_results (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                query_hash TEXT UNIQUE NOT NULL,
                job_role TEXT NOT NULL,
                experience_level TEXT NOT NULL,
                industry TEXT NOT NULL,
                role_type TEXT NOT NULL,
                result_json TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_accessed TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                access_count INTEGER DEFAULT 1
            )
        ''')
        
        # Content chunks for vector search
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS chunks (
                id TEXT PRIMARY KEY,
                content TEXT NOT NULL,
                source_id INTEGER,
                chunk_index INTEGER,
                embedding BLOB,
                metadata TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (source_id) REFERENCES sources (id)
            )
        ''')
        
        # Search cache for duplicate prevention
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS search_cache (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                query_hash TEXT UNIQUE NOT NULL,
                query TEXT NOT NULL,
                results TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_accessed TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def get_cached_research(self, role_input: EnhancedRoleInput) -> Optional[EnhancedResearchResult]:
        """Get cached research result if within cache duration"""
        query_hash = self._generate_query_hash(role_input)
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Check if we have a recent result
        cache_cutoff = datetime.now() - timedelta(days=EnhancedConfig.CACHE_DURATION_DAYS)
        cursor.execute('''
            SELECT result_json, created_at FROM research_results 
            WHERE query_hash = ? AND created_at > ?
        ''', (query_hash, cache_cutoff))
        
        result = cursor.fetchone()
        conn.close()
        
        if result:
            result_json, created_at = result
            logger.info(f"Cache hit for query: {role_input.job_role} - {role_input.experience_level}")
            
            # Update access count and timestamp
            self._update_cache_access(query_hash)
            
            # Parse and return cached result
            data = json.loads(result_json)
            data['cache_hit'] = True
            return EnhancedResearchResult(**data)
        
        return None
    
    def save_research_result(self, result: EnhancedResearchResult) -> bool:
        """Save research result with caching"""
        try:
            query_hash = self._generate_query_hash(result.role_input)
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT OR REPLACE INTO research_results 
                (query_hash, job_role, experience_level, industry, role_type, result_json, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                query_hash,
                result.role_input.job_role,
                result.role_input.experience_level,
                result.role_input.industry,
                result.role_input.role_type,
                result.model_dump_json(),
                datetime.now()
            ))
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            logger.error(f"Error saving research result: {e}")
            return False
    
    def _generate_query_hash(self, role_input: EnhancedRoleInput) -> str:
        """Generate hash for query deduplication"""
        query_string = f"{role_input.job_role}_{role_input.experience_level}_{role_input.industry}_{role_input.role_type}"
        return hashlib.md5(query_string.encode()).hexdigest()
    
    def _update_cache_access(self, query_hash: str):
        """Update cache access statistics"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE research_results 
            SET last_accessed = ?, access_count = access_count + 1
            WHERE query_hash = ?
        ''', (datetime.now(), query_hash))
        conn.commit()
        conn.close()

# Enhanced Multimodal Content Processor
class MultimodalProcessor:
    def __init__(self):
        self.supported_extensions = {'.pdf', '.docx', '.txt', '.html', '.url'}
    
    async def process_content(self, content_source: str, source_type: str = "web") -> Dict[str, Any]:
        """Process different types of content sources"""
        try:
            if source_type == "url":
                return await self._process_url(content_source)
            elif content_source.endswith('.pdf'):
                return await self._process_pdf(content_source)
            elif content_source.endswith('.docx'):
                return await self._process_docx(content_source)
            elif content_source.endswith('.txt'):
                return await self._process_text(content_source)
            else:
                return await self._process_url(content_source)
        except Exception as e:
            logger.error(f"Error processing content {content_source}: {e}")
            return {"content": "", "metadata": {}}
    
    async def _process_url(self, url: str) -> Dict[str, Any]:
        """Process web URL content"""
        try:
            async with async_playwright() as p:
                browser = await p.chromium.launch(headless=True)
                page = await browser.new_page()
                await page.goto(url, timeout=15000, wait_until='domcontentloaded')
                content = await page.content()
                await browser.close()
                
                # Extract text and metadata
                soup = BeautifulSoup(content, 'html.parser')
                text = self._extract_text_from_html(soup)
                metadata = {
                    'title': soup.title.string if soup.title else '',
                    'url': url,
                    'domain': url.split('/')[2] if '/' in url else '',
                    'word_count': len(text.split()),
                    'source_type': 'web'
                }
                
                return {"content": text, "metadata": metadata}
        except Exception as e:
            logger.error(f"Error processing URL {url}: {e}")
            return {"content": "", "metadata": {"url": url, "error": str(e)}}
    
    async def _process_pdf(self, file_path: str) -> Dict[str, Any]:
        """Process PDF content"""
        try:
            doc = fitz.open(file_path)
            text = ""
            metadata = {
                'filename': os.path.basename(file_path),
                'page_count': len(doc),
                'source_type': 'pdf'
            }
            
            for page_num in range(len(doc)):
                page = doc.load_page(page_num)
                text += page.get_text()
            
            doc.close()
            metadata['word_count'] = len(text.split())
            
            return {"content": text, "metadata": metadata}
        except Exception as e:
            logger.error(f"Error processing PDF {file_path}: {e}")
            return {"content": "", "metadata": {"filename": file_path, "error": str(e)}}
    
    async def _process_docx(self, file_path: str) -> Dict[str, Any]:
        """Process DOCX content"""
        try:
            doc = Document(file_path)
            text = "\n".join([paragraph.text for paragraph in doc.paragraphs])
            metadata = {
                'filename': os.path.basename(file_path),
                'paragraph_count': len(doc.paragraphs),
                'source_type': 'docx'
            }
            
            metadata['word_count'] = len(text.split())
            return {"content": text, "metadata": metadata}
        except Exception as e:
            logger.error(f"Error processing DOCX {file_path}: {e}")
            return {"content": "", "metadata": {"filename": file_path, "error": str(e)}}
    
    async def _process_text(self, file_path: str) -> Dict[str, Any]:
        """Process text file content"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                text = f.read()
            
            metadata = {
                'filename': os.path.basename(file_path),
                'source_type': 'text',
                'word_count': len(text.split())
            }
            
            return {"content": text, "metadata": metadata}
        except Exception as e:
            logger.error(f"Error processing text file {file_path}: {e}")
            return {"content": "", "metadata": {"filename": file_path, "error": str(e)}}
    
    def _extract_text_from_html(self, soup: BeautifulSoup) -> str:
        """Extract clean text from HTML"""
        for script in soup(['script', 'style', 'nav', 'footer', 'header']):
            script.decompose()
        
        text = soup.get_text()
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        text = ' '.join(chunk for chunk in chunks if chunk)
        
        return text[:EnhancedConfig.MAX_CONTENT_LENGTH]

# Enhanced Vector and Semantic Processor
class VectorProcessor:
    def __init__(self):
        self.model = SentenceTransformer('all-MiniLM-L6-v2')
        self.vector_dimension = EnhancedConfig.VECTOR_DIMENSION
        self.chunk_size = EnhancedConfig.CHUNK_SIZE
        self.chunk_overlap = EnhancedConfig.CHUNK_OVERLAP
    
    def chunk_content(self, content: str, source_id: str) -> List[Chunk]:
        """Chunk content with overlap for better semantic processing"""
        chunks = []
        words = content.split()
        
        for i in range(0, len(words), self.chunk_size - self.chunk_overlap):
            chunk_words = words[i:i + self.chunk_size]
            chunk_text = ' '.join(chunk_words)
            
            if len(chunk_text.strip()) < 50:  # Skip very short chunks
                continue
            
            chunk_id = f"{source_id}_chunk_{i//self.chunk_size}"
            chunk = Chunk(
                id=chunk_id,
                content=chunk_text,
                source_id=source_id,
                chunk_index=i//self.chunk_size,
                metadata={'word_count': len(chunk_words)}
            )
            chunks.append(chunk)
        
        return chunks
    
    def generate_embeddings(self, chunks: List[Chunk]) -> List[Chunk]:
        """Generate embeddings for chunks"""
        texts = [chunk.content for chunk in chunks]
        embeddings = self.model.encode(texts)
        
        for chunk, embedding in zip(chunks, embeddings):
            chunk.embedding = embedding.tolist()
        
        return chunks
    
    def semantic_search(self, query: str, chunks: List[Chunk], top_k: int = 5) -> List[Chunk]:
        """Perform semantic search on chunks"""
        if not chunks:
            return []
        
        query_embedding = self.model.encode([query])
        
        # Calculate similarities
        similarities = []
        for chunk in chunks:
            if chunk.embedding:
                similarity = np.dot(query_embedding[0], chunk.embedding) / (
                    np.linalg.norm(query_embedding[0]) * np.linalg.norm(chunk.embedding)
                )
                similarities.append((similarity, chunk))
        
        # Sort by similarity and return top_k
        similarities.sort(key=lambda x: x[0], reverse=True)
        return [chunk for _, chunk in similarities[:top_k]]

# Enhanced MCP Integration
class MCPManager:
    def __init__(self):
        self.mcp_clients = {}
        self.initialized = False
    
    async def initialize(self):
        """Initialize MCP connections"""
        if not MCP_AVAILABLE:
            logger.warning("MCP not available, using fallback methods")
            return False
        
        try:
            # Initialize web search MCP
            self.mcp_clients['web_search'] = await ClientSession.create(
                StdioServerParameters(
                    command="npx",
                    args=["-y", "@modelcontextprotocol/server-web-search"]
                )
            )
            
            # Initialize LLM MCP
            self.mcp_clients['llm'] = await ClientSession.create(
                StdioServerParameters(
                    command="npx",
                    args=["-y", "@modelcontextprotocol/server-openai"]
                )
            )
            
            self.initialized = True
            logger.info("MCP connections established")
            return True
        except Exception as e:
            logger.error(f"MCP initialization failed: {e}")
            return False
    
    async def search_with_mcp(self, query: str) -> List[Dict[str, str]]:
        """Use MCP for enhanced web search"""
        if not self.initialized or 'web_search' not in self.mcp_clients:
            return []
        
        try:
            result = await self.mcp_clients['web_search'].call_tool(
                "web_search",
                {"query": query, "max_results": 5}
            )
            
            results = []
            for item in result.content:
                results.append({
                    'title': item.get('title', ''),
                    'url': item.get('url', ''),
                    'snippet': item.get('snippet', '')
                })
            return results
        except Exception as e:
            logger.error(f"MCP search error: {e}")
            return []
    
    async def analyze_with_mcp(self, content: str, role_input: EnhancedRoleInput) -> Dict[str, Any]:
        """Use MCP for LLM analysis"""
        if not self.initialized or 'llm' not in self.mcp_clients:
            return {}
        
        try:
            prompt = f"""
            Analyze this content for the role: {role_input.job_role} 
            Experience Level: {role_input.experience_level}
            Industry: {role_input.industry}
            Role Type: {role_input.role_type}
            
            Content: {content[:2000]}
            
            Extract and categorize into JSON format:
            - day_to_day_tasks
            - technical_skills
            - soft_skills
            - ai_automation_potential
            - best_practices
            - portfolio_requirements
            - job_search_keywords
            - salary_insights
            """
            
            result = await self.mcp_clients['llm'].call_tool(
                "chat_completion",
                {
                    "model": "gpt-4o-mini",
                    "messages": [
                        {"role": "system", "content": "You are an expert job market analyst."},
                        {"role": "user", "content": prompt}
                    ],
                    "temperature": 0.3
                }
            )
            
            try:
                return json.loads(result.content[0].text)
            except:
                return {}
                
        except Exception as e:
            logger.error(f"MCP LLM error: {e}")
            return {}

# Enhanced Research Agent
class EnhancedRoleResearchAgent:
    def __init__(self):
        self.db_manager = EnhancedDatabaseManager()
        self.multimodal_processor = MultimodalProcessor()
        self.vector_processor = VectorProcessor()
        self.mcp_manager = MCPManager()
        self.llm_client = AsyncOpenAI(api_key=EnhancedConfig.OPENAI_API_KEY) if EnhancedConfig.OPENAI_API_KEY else None
    
    async def initialize(self):
        """Initialize all components"""
        await self.mcp_manager.initialize()
    
    async def research_role(self, role_input: EnhancedRoleInput) -> EnhancedResearchResult:
        """Enhanced research with caching, multimodal support, and semantic processing"""
        logger.info(f"Starting enhanced research for: {role_input.job_role} - {role_input.experience_level}")
        
        # Check cache first
        if role_input.use_cache:
            cached_result = self.db_manager.get_cached_research(role_input)
            if cached_result:
                return cached_result
        
        # Process custom files if provided
        all_chunks = []
        all_sources = []
        
        # Process custom files/URLs
        for content_source in role_input.custom_files:
            logger.info(f"Processing custom content: {content_source}")
            processed = await self.multimodal_processor.process_content(content_source)
            
            if processed["content"]:
                # Create source
                source = EnhancedSource(
                    name=f"Custom: {content_source}",
                    description=processed["content"][:200],
                    writer="User provided",
                    url=content_source,
                    source_type=processed["metadata"].get("source_type", "custom"),
                    content_hash=hashlib.md5(processed["content"].encode()).hexdigest(),
                    metadata=processed["metadata"]
                )
                all_sources.append(source)
                
                # Chunk and embed content
                chunks = self.vector_processor.chunk_content(processed["content"], source.url)
                chunks = self.vector_processor.generate_embeddings(chunks)
                all_chunks.extend(chunks)
        
        # Perform web search if no custom content or additional search needed
        if not role_input.custom_files or len(all_chunks) < 5:
            search_results = await self._perform_web_search(role_input)
            
            for result in search_results:
                processed = await self.multimodal_processor.process_content(result['url'], "url")
                
                if processed["content"]:
                    source = EnhancedSource(
                        name=result['title'],
                        description=result['snippet'],
                        writer=processed["metadata"].get("domain", "Unknown"),
                        url=result['url'],
                        source_type="web",
                        content_hash=hashlib.md5(processed["content"].encode()).hexdigest(),
                        metadata=processed["metadata"]
                    )
                    all_sources.append(source)
                    
                    chunks = self.vector_processor.chunk_content(processed["content"], source.url)
                    chunks = self.vector_processor.generate_embeddings(chunks)
                    all_chunks.extend(chunks)
        
        # Analyze chunks semantically
        all_results = []
        for chunk in all_chunks:
            analysis = await self._analyze_chunk(chunk, role_input)
            if analysis:
                all_results.append(analysis)
        
        # Synthesize results
        synthesized = self._synthesize_results(all_results, role_input)
        
        # Create semantic graph
        semantic_graph = self._create_semantic_graph(all_chunks, role_input)
        
        # Create final result
        research_result = EnhancedResearchResult(
            role_input=role_input,
            sources=all_sources,
            chunks=all_chunks,
            semantic_graph=semantic_graph,
            **synthesized
        )
        
        # Save to database
        self.db_manager.save_research_result(research_result)
        
        logger.info(f"Enhanced research completed for: {role_input.job_role}")
        return research_result
    
    async def _perform_web_search(self, role_input: EnhancedRoleInput) -> List[Dict[str, str]]:
        """Perform web search using MCP or fallback"""
        queries = [
            f"{role_input.experience_level} {role_input.job_role} day to day tasks {role_input.industry}",
            f"{role_input.job_role} skills requirements {role_input.role_type}",
            f"{role_input.job_role} salary range {role_input.industry} {role_input.experience_level}"
        ]
        
        all_results = []
        for query in queries:
            # Try MCP first, fallback to direct search
            results = await self.mcp_manager.search_with_mcp(query)
            if not results:
                # Fallback to direct search (implement as needed)
                pass
            all_results.extend(results)
        
        return all_results[:10]  # Limit results
    
    async def _analyze_chunk(self, chunk: Chunk, role_input: EnhancedRoleInput) -> Optional[Dict[str, Any]]:
        """Analyze individual chunk using MCP or fallback"""
        # Try MCP first
        analysis = await self.mcp_manager.analyze_with_mcp(chunk.content, role_input)
        
        if not analysis and self.llm_client:
            # Fallback to direct OpenAI API
            try:
                response = await self.llm_client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=[
                        {"role": "system", "content": "You are an expert job market analyst."},
                        {"role": "user", "content": f"Analyze this content for {role_input.job_role}: {chunk.content[:1000]}"}
                    ],
                    temperature=0.3
                )
                
                try:
                    analysis = json.loads(response.choices[0].message.content)
                except:
                    analysis = {}
            except Exception as e:
                logger.error(f"LLM analysis error: {e}")
                analysis = {}
        
        return analysis
    
    def _synthesize_results(self, results: List[Dict], role_input: EnhancedRoleInput) -> Dict[str, Any]:
        """Synthesize multiple analysis results"""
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
        
        # Aggregate results
        for result in results:
            for key in ["day_to_day_tasks", "technical_skills", "soft_skills", "best_practices", "portfolio_requirements", "job_search_keywords"]:
                if key in result and isinstance(result[key], list):
                    synthesized[key].extend(result[key])
        
        # Remove duplicates and clean
        for key in ["day_to_day_tasks", "technical_skills", "soft_skills", "best_practices", "portfolio_requirements", "job_search_keywords"]:
            synthesized[key] = list(set([item for item in synthesized[key] if item and len(item.strip()) > 2]))
        
        return synthesized
    
    def _create_semantic_graph(self, chunks: List[Chunk], role_input: EnhancedRoleInput) -> Dict[str, Any]:
        """Create semantic graph from chunks"""
        if not chunks:
            return {}
        
        # Create TF-IDF vectorizer for keyword extraction
        texts = [chunk.content for chunk in chunks]
        vectorizer = TfidfVectorizer(max_features=100, stop_words='english')
        tfidf_matrix = vectorizer.fit_transform(texts)
        
        # Get top keywords
        feature_names = vectorizer.get_feature_names_out()
        top_keywords = feature_names[:20].tolist()
        
        # Create connections between chunks based on similarity
        connections = []
        for i, chunk1 in enumerate(chunks):
            for j, chunk2 in enumerate(chunks[i+1:], i+1):
                if chunk1.embedding and chunk2.embedding:
                    similarity = np.dot(chunk1.embedding, chunk2.embedding) / (
                        np.linalg.norm(chunk1.embedding) * np.linalg.norm(chunk2.embedding)
                    )
                    if similarity > 0.7:  # High similarity threshold
                        connections.append({
                            'source': chunk1.id,
                            'target': chunk2.id,
                            'similarity': float(similarity)
                        })
        
        return {
            'nodes': [{'id': chunk.id, 'content_preview': chunk.content[:100]} for chunk in chunks],
            'edges': connections,
            'keywords': top_keywords,
            'role_focus': role_input.job_role
        }

# FastAPI Application with Enhanced Endpoints
app = FastAPI(
    title="Enhanced Role Research Agent API",
    description="AI-powered research agent with multimodal support, caching, and semantic processing",
    version="2.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global enhanced agent instance
enhanced_agent = EnhancedRoleResearchAgent()

@app.on_event("startup")
async def startup_event():
    """Initialize enhanced agent on startup"""
    await enhanced_agent.initialize()

@app.post("/research/enhanced", response_model=EnhancedResearchResult)
async def enhanced_research_endpoint(role_input: EnhancedRoleInput):
    """Enhanced research endpoint with all features"""
    try:
        result = await enhanced_agent.research_role(role_input)
        return result
    except Exception as e:
        logger.error(f"Enhanced research error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/research/upload")
async def upload_and_research(
    role_input: EnhancedRoleInput,
    files: List[UploadFile] = File(...)
):
    """Upload files and perform research"""
    try:
        # Save uploaded files
        file_paths = []
        for file in files:
            file_path = f"uploads/{file.filename}"
            os.makedirs("uploads", exist_ok=True)
            
            with open(file_path, "wb") as buffer:
                content = await file.read()
                buffer.write(content)
            
            file_paths.append(file_path)
        
        # Add files to role input
        role_input.custom_files.extend(file_paths)
        
        # Perform research
        result = await enhanced_agent.research_role(role_input)
        return result
    except Exception as e:
        logger.error(f"Upload research error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/cache/stats")
async def get_cache_stats():
    """Get cache statistics"""
    try:
        conn = sqlite3.connect(enhanced_agent.db_manager.db_path)
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM research_results")
        total_results = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM sources")
        total_sources = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM chunks")
        total_chunks = cursor.fetchone()[0]
        
        conn.close()
        
        return {
            "total_research_results": total_results,
            "total_sources": total_sources,
            "total_chunks": total_chunks,
            "cache_duration_days": EnhancedConfig.CACHE_DURATION_DAYS
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/cache/clear")
async def clear_cache():
    """Clear all cached data"""
    try:
        conn = sqlite3.connect(enhanced_agent.db_manager.db_path)
        cursor = conn.cursor()
        
        cursor.execute("DELETE FROM research_results")
        cursor.execute("DELETE FROM sources")
        cursor.execute("DELETE FROM chunks")
        cursor.execute("DELETE FROM search_cache")
        
        conn.commit()
        conn.close()
        
        return {"message": "Cache cleared successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/semantic/search")
async def semantic_search(query: str, top_k: int = 5):
    """Perform semantic search on cached chunks"""
    try:
        # This would need to be implemented to search through stored chunks
        # For now, return a placeholder
        return {"message": "Semantic search endpoint - implementation needed"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info") 