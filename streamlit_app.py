#!/usr/bin/env python3
"""
Streamlit Web Interface for Role Research Agent
"""

import streamlit as st
import requests
import json
from datetime import datetime
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from typing import Dict, Any

# Configure Streamlit page
st.set_page_config(
    page_title="Role Research Agent",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
.main-header {
    font-size: 3rem;
    color: #1f77b4;
    text-align: center;
    margin-bottom: 2rem;
}
.section-header {
    font-size: 1.5rem;
    color: #ff7f0e;
    border-bottom: 2px solid #ff7f0e;
    margin: 1rem 0;
}
.info-card {
    background-color: #f0f2f6;
    padding: 1rem;
    border-radius: 10px;
    margin: 0.5rem 0;
}
.metric-card {
    background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
    color: white;
    padding: 1rem;
    border-radius: 10px;
    margin: 0.5rem 0;
}
</style>
""", unsafe_allow_html=True)

# API Configuration
API_BASE_URL = "http://localhost:8000"

def call_research_api(role_input: Dict[str, str]) -> Dict[str, Any]:
    """Call the research API"""
    try:
        response = requests.post(f"{API_BASE_URL}/research", json=role_input, timeout=600)  # Increased to 10 minutes
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        st.error(f"API Error: {e}")
        return None

def display_research_results(result: Dict[str, Any]):
    """Display research results in a structured format"""
    
    # Overview Section
    st.markdown('<h2 class="section-header">📊 Research Overview</h2>', unsafe_allow_html=True)
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <h3>Role</h3>
            <p>{result['role_input']['job_role']}</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class="metric-card">
            <h3>Level</h3>
            <p>{result['role_input']['experience_level']}</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div class="metric-card">
            <h3>Industry</h3>
            <p>{result['role_input']['industry']}</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown(f"""
        <div class="metric-card">
            <h3>Type</h3>
            <p>{result['role_input']['role_type']}</p>
        </div>
        """, unsafe_allow_html=True)
    
    # Main Content
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Day-to-day Tasks
        st.markdown('<h3 class="section-header">📋 Day-to-Day Tasks</h3>', unsafe_allow_html=True)
        if result.get('day_to_day_tasks'):
            for i, task in enumerate(result['day_to_day_tasks'][:8], 1):
                st.markdown(f"**{i}.** {task}")
        else:
            st.info("No specific tasks found in research.")
        
        # Skills Section
        st.markdown('<h3 class="section-header">🛠️ Required Skills</h3>', unsafe_allow_html=True)
        
        skills_col1, skills_col2 = st.columns(2)
        
        with skills_col1:
            st.markdown("**Technical Skills:**")
            if result.get('technical_skills'):
                for skill in result['technical_skills'][:10]:
                    st.markdown(f"• {skill}")
            else:
                st.info("No technical skills data found.")
        
        with skills_col2:
            st.markdown("**Soft Skills:**")
            if result.get('soft_skills'):
                for skill in result['soft_skills'][:10]:
                    st.markdown(f"• {skill}")
            else:
                st.info("No soft skills data found.")
        
        # Best Practices
        st.markdown('<h3 class="section-header">⭐ Best Practices</h3>', unsafe_allow_html=True)
        if result.get('best_practices'):
            for practice in result['best_practices'][:6]:
                st.markdown(f"✅ {practice}")
        else:
            st.info("No best practices found.")
    
    with col2:
        # AI Automation Potential
        st.markdown('<h3 class="section-header">🤖 AI Impact</h3>', unsafe_allow_html=True)
        if result.get('ai_automation_potential'):
            st.markdown(f"""
            <div class="info-card">
                {result['ai_automation_potential']}
            </div>
            """, unsafe_allow_html=True)
        else:
            st.info("No AI automation insights available.")
        
        # Salary Information
        st.markdown('<h3 class="section-header">💰 Salary Range</h3>', unsafe_allow_html=True)
        if result.get('salary_range') and result['salary_range'] != "Data not available":
            st.markdown(f"""
            <div class="info-card">
                <strong>{result['salary_range']}</strong>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.info("No salary data available.")
        
        # Portfolio Requirements
        st.markdown('<h3 class="section-header">📁 Portfolio Needs</h3>', unsafe_allow_html=True)
        if result.get('portfolio_requirements'):
            for req in result['portfolio_requirements'][:5]:
                st.markdown(f"📌 {req}")
        else:
            st.info("No portfolio requirements found.")
    
    # Job Search Keywords
    st.markdown('<h3 class="section-header">🔍 Job Search Keywords</h3>', unsafe_allow_html=True)
    if result.get('job_search_keywords'):
        keywords = result['job_search_keywords'][:15]
        # Create a simple tag display
        keyword_html = " ".join([f'<span style="background-color: #e1f5fe; padding: 4px 8px; margin: 2px; border-radius: 12px; font-size: 0.8rem;">{kw}</span>' for kw in keywords])
        st.markdown(keyword_html, unsafe_allow_html=True)
    else:
        st.info("No keywords generated.")
    
    # Sources Section
    st.markdown('<h3 class="section-header">📚 Research Sources</h3>', unsafe_allow_html=True)
    if result.get('sources'):
        with st.expander(f"View {len(result['sources'])} Sources"):
            for i, source in enumerate(result['sources'], 1):
                st.markdown(f"""
                **{i}. {source['name']}**  
                *By: {source['writer']}*  
                📝 {source['description'][:150]}...  
                🔗 [{source['url']}]({source['url']})
                ---
                """)
    else:
        st.info("No sources available.")

def create_skills_visualization(result: Dict[str, Any]):
    """Create visualizations for skills data"""
    if not (result.get('technical_skills') or result.get('soft_skills')):
        return
    
    st.markdown('<h3 class="section-header">📊 Skills Analysis</h3>', unsafe_allow_html=True)
    
    # Combine skills data
    tech_skills = result.get('technical_skills', [])[:10]
    soft_skills = result.get('soft_skills', [])[:10]
    
    # Create DataFrame
    skills_data = []
    for skill in tech_skills:
        skills_data.append({"Skill": skill, "Type": "Technical", "Count": 1})
    for skill in soft_skills:
        skills_data.append({"Skill": skill, "Type": "Soft", "Count": 1})
    
    if skills_data:
        df = pd.DataFrame(skills_data)
        
        # Create bar chart
        fig = px.bar(
            df, 
            x="Count", 
            y="Skill", 
            color="Type",
            orientation='h',
            title="Skills Breakdown",
            color_discrete_map={"Technical": "#1f77b4", "Soft": "#ff7f0e"}
        )
        fig.update_layout(height=400, showlegend=True)
        st.plotly_chart(fig, use_container_width=True)

def main():
    """Main Streamlit application"""
    
    # Header
    st.markdown('<h1 class="main-header">🔍 Role Research Agent</h1>', unsafe_allow_html=True)
    st.markdown("**AI-Powered Intelligence for Product Roles**")
    st.markdown("---")
    
    # Sidebar for inputs
    with st.sidebar:
        st.header("🎯 Research Parameters")
        
        # Role Input Form
        with st.form("research_form"):
            job_role = st.selectbox(
                "Job Role",
                [
                    "Product Manager",
                    "Senior Product Manager", 
                    "AI Product Manager",
                    "Product Owner",
                    "Customer Success Manager",
                    "Product Leader",
                    "CPO",
                    "Product Operations",
                    "Growth Product Manager"
                ]
            )
            
            experience_level = st.selectbox(
                "Experience Level",
                ["Entry", "Mid", "Senior"]
            )
            
            industry = st.selectbox(
                "Industry",
                [
                    "Fintech",
                    "SaaS", 
                    "E-commerce",
                    "Healthtech",
                    "EdTech",
                    "Web3/Crypto",
                    "AI/ML",
                    "Enterprise Software",
                    "Consumer Tech"
                ]
            )
            
            role_type = st.selectbox(
                "Role Type",
                ["B2B SaaS", "B2C Product", "D2C", "Enterprise", "Startup"]
            )
            
            submit_button = st.form_submit_button("🚀 Start Research", use_container_width=True)
        
        # API Status Check
        st.markdown("---")
        st.header("🔧 System Status")
        try:
            health_response = requests.get(f"{API_BASE_URL}/health", timeout=5)
            if health_response.status_code == 200:
                health_data = health_response.json()
                if health_data.get("status") == "healthy":
                    st.success("✅ API Connected")
                else:
                    st.warning("⚠️ API Connected but has issues:")
                    for issue in health_data.get("api_issues", []):
                        st.error(f"• {issue}")
            else:
                st.error("❌ API Error")
        except Exception as e:
            st.error("❌ API Unreachable")
            st.markdown("Make sure to run: `python main.py` first")
            st.markdown(f"Error: {str(e)}")
    
    # Main Content Area
    if submit_button:
        role_input = {
            "job_role": job_role,
            "experience_level": experience_level,
            "industry": industry,
            "role_type": role_type
        }
        
        with st.spinner("🔍 Researching role... This may take 3-5 minutes..."):
            result = call_research_api(role_input)
        
        if result:
            st.success("✅ Research completed!")
            
            # Display results
            display_research_results(result)
            
            # Skills visualization
            create_skills_visualization(result)
            
            # Download section
            st.markdown("---")
            st.markdown('<h3 class="section-header">💾 Export Results</h3>', unsafe_allow_html=True)
            
            col1, col2 = st.columns(2)
            with col1:
                json_str = json.dumps(result, indent=2, default=str)
                st.download_button(
                    label="📄 Download JSON Report",
                    data=json_str,
                    file_name=f"role_research_{job_role.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                    mime="application/json"
                )
            
            with col2:
                # Create a simple text summary
                summary = f"""
ROLE RESEARCH REPORT
===================
Role: {result['role_input']['job_role']}
Level: {result['role_input']['experience_level']}
Industry: {result['role_input']['industry']}
Type: {result['role_input']['role_type']}
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

DAY-TO-DAY TASKS:
{chr(10).join([f"• {task}" for task in result.get('day_to_day_tasks', [])[:10]])}

TECHNICAL SKILLS:
{chr(10).join([f"• {skill}" for skill in result.get('technical_skills', [])[:10]])}

SOFT SKILLS:
{chr(10).join([f"• {skill}" for skill in result.get('soft_skills', [])[:10]])}

AI AUTOMATION POTENTIAL:
{result.get('ai_automation_potential', 'Not available')}

SALARY RANGE:
{result.get('salary_range', 'Not available')}

BEST PRACTICES:
{chr(10).join([f"• {practice}" for practice in result.get('best_practices', [])[:8]])}

PORTFOLIO REQUIREMENTS:
{chr(10).join([f"• {req}" for req in result.get('portfolio_requirements', [])[:5]])}

JOB SEARCH KEYWORDS:
{', '.join(result.get('job_search_keywords', [])[:15])}

SOURCES:
{chr(10).join([f"• {source['name']} - {source['url']}" for source in result.get('sources', [])[:5]])}
                """
                
                st.download_button(
                    label="📝 Download Text Summary",
                    data=summary,
                    file_name=f"role_summary_{job_role.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                    mime="text/plain"
                )
        else:
            st.error("❌ Research failed. Please check the API connection and try again.")
    
    else:
        # Welcome screen
        st.markdown("""
        ## 👋 Welcome to the Role Research Agent!
        
        This AI-powered tool helps you understand product roles in depth by:
        
        - 🔍 **Researching** multiple online sources
        - 📊 **Analyzing** role requirements and responsibilities  
        - 💡 **Providing** actionable insights for your career
        - 📚 **Citing** all sources for transparency
        
        ### How to Use:
        1. Select your target role details in the sidebar
        2. Click "Start Research" 
        3. Wait 2-3 minutes for comprehensive analysis
        4. Review results and download reports
        
        ### Example Roles Supported:
        - Product Manager (all levels)
        - Customer Success Manager
        - Product Owner
        - AI Product Manager
        - Growth Product Manager
        - And more...
        
        **Get started by filling out the form in the sidebar! 👈**
        """)
        
        # Show recent sources
        st.markdown("---")
        st.markdown("### 📚 Recent Research Sources")
        try:
            sources_response = requests.get(f"{API_BASE_URL}/sources", timeout=5)
            if sources_response.status_code == 200:
                sources_data = sources_response.json()
                if sources_data.get('sources'):
                    for source in sources_data['sources'][:5]:
                        st.markdown(f"• **{source['name']}** - {source['writer']} - [{source['url']}]({source['url']})")
                else:
                    st.info("No sources available yet. Complete your first research to see sources here.")
            else:
                st.info("Could not load recent sources.")
        except:
            st.info("Sources unavailable - API not connected.")

if __name__ == "__main__":
    main()
