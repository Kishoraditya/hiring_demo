# 🚀 Getting Started with Role Research Agent

This guide will walk you through setting up and running the Role Research Agent from scratch, even if you're new to Python or AI development.

## 📋 Prerequisites

### Required Software
- **Python 3.8+** - [Download Python](https://www.python.org/downloads/)
- **Git** - [Download Git](https://git-scm.com/downloads)
- **OpenAI API Key** - [Get API Key](https://platform.openai.com/api-keys)

### System Requirements
- **OS**: Windows 10+, macOS 10.14+, or Linux
- **RAM**: 4GB minimum, 8GB recommended
- **Storage**: 2GB free space
- **Internet**: Required for web scraping and API calls

## 🔧 Installation Methods

### Method 1: Automated Setup (Recommended)

1. **Download the project**
```bash
git clone https://github.com/your-username/role-research-agent.git
cd role-research-agent
```

2. **Run automated setup**
```bash
python setup.py
```

This will automatically:
- Check system requirements
- Create virtual environment
- Install all dependencies
- Set up configuration files
- Initialize database
- Run tests

3. **Configure API keys**
```bash
# Edit the .env file that was created
nano .env  # Linux/Mac
notepad .env  # Windows
```

Add your OpenAI API key:
```
OPENAI_API_KEY=sk-your-actual-api-key-here
```

4. **Start the application**
```bash
# Terminal 1: API Server
python main.py

# Terminal 2: Web Interface  
streamlit run streamlit_app.py
```

### Method 2: Manual Setup

If you prefer manual control or the automated setup fails:

1. **Clone repository**
```bash
git clone https://github.com/your-username/role-research-agent.git
cd role-research-agent
```

2. **Create virtual environment**
```bash
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate
```

3. **Install Python dependencies**
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

4. **Install Playwright browsers**
```bash
playwright install
```

5. **Set up environment**
```bash
cp .env.example .env
# Edit .env and add your API keys
```

6. **Initialize database**
```bash
python -c "from main import DatabaseManager; DatabaseManager()"
```

### Method 3: Docker Setup

For containerized deployment:

1. **Clone and configure**
```bash
git clone https://github.com/your-username/role-research-agent.git
cd role-research-agent
cp .env.example .env
# Edit .env with your API keys
```

2. **Start with Docker Compose**
```bash
docker-compose up -d
```

This starts:
- API server on port 8000
- Web UI on port 8501
- PostgreSQL database on port 5432
- Redis cache on port 6379

## 🎯 First Usage

### Using the Web Interface

1. **Open your browser** to `http://localhost:8501`

2. **Fill out the research form:**
   - **Job Role**: Select from dropdown (e.g., "Product Manager")
   - **Experience Level**: Entry, Mid, or Senior
   - **Industry**: Choose your target industry (e.g., "Fintech")
   - **Role Type**: Select role type (e.g., "B2B SaaS")

3. **Click "Start Research"** and wait 2-3 minutes

4. **Review the results:**
   - Day-to-day tasks
   - Required skills
   - Salary insights
   - Portfolio requirements
   - Job search keywords
   - Research sources

5. **Download reports** in JSON or text format

### Using the API

1. **Test the API** with curl:
```bash
curl -X POST "http://localhost:8000/research" \
     -H "Content-Type: application/json" \
     -d '{
       "job_role": "Product Manager",
       "experience_level": "Senior",
       "industry": "Fintech", 
       "role_type": "B2B SaaS"
     }'
```

2. **View API documentation** at `http://localhost:8000/docs`

### Using the Command Line

```bash
python main.py cli \
  --role "Product Manager" \
  --level "Senior" \
  --industry "Fintech" \
  --type "B2B SaaS" \
  --output report.json
```

## 🔍 Understanding the Output

### Research Report Structure

```json
{
  "role_input": {
    "job_role": "Product Manager",
    "experience_level": "Senior",
    "industry": "Fintech",
    "role_type": "B2B SaaS"
  },
  "day_to_day_tasks": [
    "Define and prioritize product roadmap",
    "Collaborate with engineering teams on feature development",
    "Analyze user feedback and market research",
    "Conduct stakeholder meetings and presentations"
  ],
  "technical_skills": [
    "SQL and data analysis",
    "Product analytics tools (Mixpanel, Amplitude)",
    "Project management software (Jira, Asana)",
    "Design tools (Figma, Sketch)"
  ],
  "soft_skills": [
    "Strategic thinking",
    "Communication and presentation",
    "Leadership and team collaboration",
    "Problem-solving and analytical thinking"
  ],
  "ai_automation_potential": "Medium impact - AI can assist with data analysis and user research, but strategic decision-making and stakeholder management require human judgment",
  "best_practices": [
    "Implement user-centered design principles",
    "Use data-driven decision making",
    "Maintain regular communication with all stakeholders",
    "Continuously validate assumptions with user testing"
  ],
  "portfolio_requirements": [
    "Case studies of successful product launches",
    "Metrics and KPI dashboards showing impact",
    "Examples of user research and market analysis",
    "Product roadmaps and strategic documents"
  ],
  "job_search_keywords": [
    "product manager", "product management", "roadmap",
    "stakeholder management", "user experience", "analytics",
    "fintech", "B2B SaaS", "product strategy"
  ],
  "salary_range": "$120,000 - $195,000 annually (varies by location and company size)",
  "sources": [
    {
      "name": "Glassdoor Product Manager Insights",
      "description": "Salary data and job requirements for PM roles",
      "writer": "Glassdoor Inc.",
      "url": "https://glassdoor.com/...",
      "scraped_at": "2024-01-15T10:30:00"
    }
  ]
}
```

### Key Sections Explained

- **day_to_day_tasks**: Specific activities you'll perform regularly
- **technical_skills**: Hard skills and tools you need to master
- **soft_skills**: Interpersonal and cognitive abilities required
- **ai_automation_potential**: How AI might impact this role
- **best_practices**: Industry standards and recommended approaches
- **portfolio_requirements**: What to showcase when applying
- **job_search_keywords**: Terms to use in job searches and applications
- **salary_range**: Compensation expectations based on market data
- **sources**: All websites and sources used in the research

## 🛠️ Customization & Configuration

### Environment Variables

Edit your `.env` file to customize behavior:

```bash
# Core API Configuration
OPENAI_API_KEY=your-key-here
OPENAI_MODEL=gpt-4o-mini  # or gpt-4o for better quality

# Search Configuration
MAX_SEARCH_RESULTS=15     # More results = more comprehensive research
MAX_CONTENT_LENGTH=8000   # Longer content = more detailed analysis

# Performance Tuning
RATE_LIMIT_PER_MINUTE=30  # API calls per minute
CONCURRENT_REQUESTS=3     # Parallel scraping requests

# Database Configuration
DATABASE_URL=sqlite:///role_research.db  # Local SQLite
# DATABASE_URL=postgresql://user:pass@host:5432/db  # PostgreSQL for production
```

### Adding Custom Industries

To add support for new industries, edit the Streamlit interface:

```python
# In streamlit_app.py, update the industry selectbox:
industry = st.selectbox(
    "Industry",
    [
        "Fintech", "SaaS", "E-commerce", "Healthtech",
        "Your New Industry",  # Add here
        # ... existing options
    ]
)
```

### Custom Search Sources

To prioritize specific websites, modify the search queries:

```python
# In main.py, SearchManager.generate_search_queries():
def generate_search_queries(self, role_input: RoleInput) -> List[str]:
    base_queries = [
        f"{role_input.job_role} site:linkedin.com",  # Prioritize LinkedIn
        f"{role_input.job_role} site:glassdoor.com", # Prioritize Glassdoor
        # Add your preferred sources
    ]
    return base_queries
```

## 🧪 Testing Your Setup

### 1. Health Check
```bash
curl http://localhost:8000/health
```
Expected response: `{"status": "healthy", "timestamp": "..."}`

### 2. Simple Research Test
```bash
curl -X POST "http://localhost:8000/research" \
     -H "Content-Type: application/json" \
     -d '{"job_role": "Product Manager", "experience_level": "Entry", "industry": "SaaS", "role_type": "B2B"}'
```

### 3. Database Check
```bash
python -c "
from main import DatabaseManager
db = DatabaseManager()
import sqlite3
conn = sqlite3.connect('role_research.db')
cursor = conn.cursor()
cursor.execute('SELECT COUNT(*) FROM sources')
print(f'Sources in database: {cursor.fetchone()[0]}')
conn.close()
"
```

### 4. Run Full Test Suite
```bash
python -m pytest tests/ -v
```

## 🚨 Common Issues & Solutions

### Issue: "OpenAI API key not found"
**Solution**: 
1. Check that `.env` file exists in project root
2. Verify `OPENAI_API_KEY=sk-...` is correctly set
3. Restart the application after changing `.env`

### Issue: "Browser executable not found"
**Solution**:
```bash
playwright install chromium
# or install all browsers:
playwright install
```

### Issue: "Database locked" or connection errors
**Solution**:
1. Stop all running instances of the application
2. Delete `role_research.db` file
3. Restart the application (database will be recreated)

### Issue: Scraping timeouts or blocked requests
**Solution**:
1. Add delays between requests in `.env`:
   ```
   SCRAPING_DELAY=2  # seconds between requests
   ```
2. Consider using proxy services for production
3. Some sites may block automated requests - this is normal

### Issue: Memory usage high during research
**Solution**:
- Reduce `MAX_SEARCH_RESULTS` in `.env`
- Reduce `MAX_CONTENT_LENGTH` in `.env`
- Close other applications during research

### Issue: Streamlit UI not connecting to API
**Solution**:
1. Verify API is running on port 8000
2. Check firewall isn't blocking local connections
3. Update `API_BASE_URL` in streamlit_app.py if needed

## 🚀 Production Deployment

### Option 1: Single Server Deployment

1. **Prepare server** (Ubuntu/Debian):
```bash
sudo apt update
sudo apt install python3-pip python3-venv nginx certbot
```

2. **Deploy application**:
```bash
git clone your-repo
cd role-research-agent
python setup.py --skip-tests
```

3. **Configure reverse proxy** (nginx):
```nginx
server {
    listen 80;
    server_name your-domain.com;
    
    location /api/ {
        proxy_pass http://localhost:8000/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
    
    location / {
        proxy_pass http://localhost:8501/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

4. **Start with systemd**:
```bash
# Create service files for API and UI
sudo systemctl enable role-research-api
sudo systemctl start role-research-api
```

### Option 2: Docker Deployment

```bash
# Production deployment
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d
```

### Option 3: Cloud Platform Deployment

**Render.com**:
1. Connect GitHub repository
2. Set environment variables in dashboard
3. Deploy with auto-scaling

**Heroku**:
```bash
heroku create your-app-name
heroku config:set OPENAI_API_KEY=your-key
git push heroku main
```

**Railway**:
1. Connect GitHub repository
2. Set environment variables
3. Deploy with automatic HTTPS

## 📊 Monitoring & Maintenance

### Log Monitoring
```bash
# View application logs
tail -f role_research_agent.log

# Monitor database growth
ls -lh role_research.db

# Check system resources
htop  # or top on older systems
```

### Database Maintenance
```bash
# Backup database
cp role_research.db backup_$(date +%Y%m%d).db

# Clean old sources (optional)
python -c "
import sqlite3
conn = sqlite3.connect('role_research.db')
cursor = conn.cursor()
cursor.execute('DELETE FROM sources WHERE scraped_at < datetime(\"now\", \"-30 days\")')
conn.commit()
print(f'Cleaned {cursor.rowcount} old sources')
conn.close()
"
```

### Performance Optimization
- Use Redis for caching frequent requests
- Implement rate limiting for public APIs
- Use CDN for static assets
- Monitor API response times
- Set up database indexing for large datasets

## 🤝 Contributing & Extending

### Adding New Role Types
1. Update the role selection in `streamlit_app.py`
2. Add role-specific search queries in `SearchManager`
3. Update LLM prompts for role-specific analysis

### Adding New Data Sources
1. Create new scraper modules in `scrapers/`
2. Add API integrations for job boards
3. Extend search capabilities with new providers

### Custom Analysis Features
1. Add new analysis types in `LLMProcessor`
2. Extend output schema in Pydantic models
3. Update UI to display new data types

## 📚 Learning Resources

### Understanding the Codebase
- **main.py**: Core application and API server
- **streamlit_app.py**: Web user interface
- **DatabaseManager**: Handles data storage and retrieval
- **SearchManager**: Web search orchestration
- **WebScraper**: Content extraction from websites
- **LLMProcessor**: AI-powered content analysis

### Next Steps
1. **Explore the code**: Start with `main.py` and follow the flow
2. **Customize for your needs**: Add new industries, roles, or analysis types
3. **Contribute**: Submit pull requests with improvements
4. **Scale up**: Deploy to production and handle more users

### Getting Help
- **GitHub Issues**: Report bugs and request features
- **Documentation**: Check `docs/` folder for detailed guides
- **Community**: Join discussions and share use cases

---

**🎉 Congratulations!** You now have a fully functional Role Research Agent. Start researching roles and building your career intelligence!