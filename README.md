# 🔍 Role Research Agent

An AI-powered research agent that provides comprehensive insights into product roles by analyzing multiple online sources and synthesizing structured information.

## 🚀 Features

- **Multi-Source Research**: Searches across job boards, company websites, and professional networks
- **Intelligent Analysis**: Uses OpenAI GPT-4 to extract and categorize role information
- **Structured Output**: Provides detailed insights including tasks, skills, salary, and best practices
- **Source Tracking**: Maintains a database of all research sources with citations
- **Web Interface**: Beautiful Streamlit UI for easy interaction
- **API Access**: RESTful API for integration with other systems

## 🏗️ System Architecture

### Workflow Overview

1. **User Input** → Role, Experience Level, Industry, Role Type
2. **Search Generation** → Creates targeted search queries
3. **Web Scraping** → Extracts content from relevant URLs
4. **LLM Analysis** → OpenAI processes content into structured data
5. **Data Synthesis** → Combines multiple sources into comprehensive report
6. **Source Storage** → Saves all sources to database with metadata
7. **Result Delivery** → Returns structured JSON with citations

### Components

- **SearchManager**: Handles web search using DuckDuckGo/Tavily
- **WebScraper**: Extracts content from URLs using Playwright
- **LLMProcessor**: Analyzes content using OpenAI GPT-4
- **DatabaseManager**: Stores sources and research results
- **RoleResearchAgent**: Orchestrates the entire workflow

## 🛠️ Setup Instructions

### 1. Prerequisites

- Python 3.8+
- Git
- OpenAI API key
- (Optional) Tavily or Serper API key for enhanced search

### 2. Installation

```bash
# Clone the repository
git clone <your-repo-url>
cd role-research-agent

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install Playwright browsers
playwright install
```

### 3. API Key Configuration

Create a `.env` file in the project root:

```bash
# Required: OpenAI API Key
OPENAI_API_KEY=your_openai_api_key_here

# Optional: Enhanced search APIs
TAVILY_API_KEY=your_tavily_api_key_here
SERPER_API_KEY=your_serper_api_key_here

# Optional: Database configuration
DATABASE_URL=sqlite:///role_research.db
```

### 4. Running the Application

#### Option A: FastAPI Backend Only
```bash
python main.py
```
Server will start at `http://localhost:8000`

#### Option B: Streamlit Frontend
```bash
# Terminal 1: Start the backend
python main.py

# Terminal 2: Start the frontend
streamlit run streamlit_app.py
```
Frontend will be available at `http://localhost:8501`

## 📊 API Endpoints

### POST /research
Research a specific role with comprehensive analysis.

**Request Body:**
```json
{
  "job_role": "Product Manager",
  "experience_level": "Senior",
  "industry": "Fintech",
  "role_type": "B2B SaaS"
}
```

**Response:**
```json
{
  "role_input": {...},
  "day_to_day_tasks": ["task1", "task2"],
  "technical_skills": ["skill1", "skill2"],
  "soft_skills": ["skill1", "skill2"],
  "ai_automation_potential": "description",
  "best_practices": ["practice1", "practice2"],
  "portfolio_requirements": ["req1", "req2"],
  "job_search_keywords": ["keyword1", "keyword2"],
  "salary_range": "range or description",
  "sources": [...],
  "generated_at": "timestamp"
}
```

### GET /health
Check system health and API key status.

### GET /sources
Retrieve all stored research sources.

## 🔧 Troubleshooting

### Common Issues

1. **OpenAI API Key Missing**
   - Error: `OpenAI API key is required but not provided`
   - Solution: Set `OPENAI_API_KEY` in your `.env` file

2. **Playwright Installation Issues**
   - Error: `playwright: command not found`
   - Solution: Run `playwright install` after installing requirements

3. **Port Already in Use**
   - Error: `Address already in use`
   - Solution: Change ports in the code or kill existing processes

4. **API Connection Issues**
   - Check that both backend (`main.py`) and frontend (`streamlit_app.py`) are running
   - Verify API keys are correctly set
   - Check firewall settings

### Debug Mode

Enable detailed logging by setting the log level:

```python
# In main.py, change:
logging.basicConfig(level=logging.DEBUG)
```

## 📁 Project Structure

```
role-research-agent/
├── main.py                 # FastAPI backend with research logic
├── streamlit_app.py        # Streamlit frontend interface
├── requirements.txt        # Python dependencies
├── README.md              # This file
├── env_example.txt        # Environment variables template
├── data/                  # Data storage
│   ├── logs/             # Application logs
│   └── role_research.db  # SQLite database
├── docs/                  # Documentation
└── tests/                 # Test files
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- OpenAI for GPT-4 API
- Streamlit for the web interface
- FastAPI for the backend framework
- Playwright for web scraping capabilities
