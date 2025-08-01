#!/usr/bin/env python3
"""
Simple test script for the Role Research Agent API
"""

import requests
import json
import time

def test_health():
    """Test the health endpoint"""
    try:
        response = requests.get("http://localhost:8000/health", timeout=5)
        print(f"Health check status: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"API Status: {data.get('status')}")
            if data.get('api_issues'):
                print("API Issues:", data['api_issues'])
            else:
                print("✅ API is healthy")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Health check failed: {e}")
        return False

def test_research():
    """Test the research endpoint with a simple query"""
    test_data = {
        "job_role": "Product Manager",
        "experience_level": "Entry",
        "industry": "SaaS",
        "role_type": "B2B"
    }
    
    try:
        print("🚀 Starting research test...")
        start_time = time.time()
        
        response = requests.post(
            "http://localhost:8000/research", 
            json=test_data, 
            timeout=600  # 10 minutes
        )
        
        end_time = time.time()
        duration = end_time - start_time
        
        print(f"Research completed in {duration:.2f} seconds")
        print(f"Response status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Research successful!")
            print(f"Found {len(result.get('day_to_day_tasks', []))} tasks")
            print(f"Found {len(result.get('technical_skills', []))} technical skills")
            print(f"Found {len(result.get('sources', []))} sources")
            return True
        else:
            print(f"❌ Research failed: {response.text}")
            return False
            
    except requests.exceptions.Timeout:
        print("❌ Research timed out (took longer than 10 minutes)")
        return False
    except Exception as e:
        print(f"❌ Research error: {e}")
        return False

if __name__ == "__main__":
    print("🔍 Testing Role Research Agent API")
    print("=" * 40)
    
    # Test health first
    if test_health():
        print("\n" + "=" * 40)
        # Test research
        test_research()
    else:
        print("\n❌ API is not healthy, skipping research test")
        print("Make sure to:")
        print("1. Run 'python main.py' first")
        print("2. Set your OpenAI API key in .env file") 