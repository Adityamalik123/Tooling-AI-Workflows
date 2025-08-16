from typing import List, Dict, Any
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Airtable Configuration
AIRTABLE_API_KEY = os.getenv('AIRTABLE_API_KEY')
BASE_ID = os.getenv('AIRTABLE_BASE_ID')

# Table Names
TABLE_APPLICANTS = 'Applicants'
TABLE_PERSONAL = 'Personal Details'
TABLE_EXPERIENCE = 'Work Experience'
TABLE_SALARY = 'Salary Preferences'
TABLE_SHORTLIST = 'Shortlisted Leads'

# Field Names
FIELD_APPLICANT_ID = 'Applicant ID'
FIELD_COMPRESSED_JSON = 'Compressed JSON'
FIELD_SHORTLIST_STATUS = 'Shortlist Status'
FIELD_LLM_SUMMARY = 'LLM Summary'
FIELD_LLM_SCORE = 'LLM Score'
FIELD_LLM_FOLLOWUPS = 'LLM Follow-Ups'

# Shortlisting Criteria
TIER1_COMPANIES = [
    'Google',
    'Meta',
    'OpenAI',
    'Microsoft',
    'Apple',
    'Amazon',
    'Netflix'
]

ELIGIBLE_LOCATIONS = [
    'US',
    'Canada',
    'UK',
    'Germany',
    'India'
]

MIN_EXPERIENCE_YEARS = 4
MAX_HOURLY_RATE = 100
MIN_WEEKLY_HOURS = 20

# LLM Configuration
LLM_PROVIDER = os.getenv('LLM_PROVIDER', 'openai')  # or 'anthropic' or 'gemini'
LLM_API_KEY = os.getenv('LLM_API_KEY')
MAX_TOKENS = 1000
MAX_RETRIES = 3
RETRY_BACKOFF = 2  # exponential backoff multiplier 