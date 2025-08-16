# Airtable Contractor Application Automation

This system automates the process of collecting, evaluating, and managing contractor applications through Airtable. It includes data compression, shortlisting, and LLM-based evaluation features.

## Table Structure

The system uses five interconnected tables in Airtable:

1. **Applicants (Parent Table)**
   - Applicant ID (Primary Key)
   - Compressed JSON
   - Shortlist Status
   - LLM Summary
   - LLM Score
   - LLM Follow-Ups

2. **Personal Details**
   - Full Name
   - Email
   - Location
   - LinkedIn
   - Applicant ID (Link to Parent)

3. **Work Experience**
   - Company
   - Title
   - Start Date
   - End Date
   - Technologies
   - Applicant ID (Link to Parent)

4. **Salary Preferences**
   - Preferred Rate
   - Minimum Rate
   - Currency
   - Availability (hrs/week)
   - Applicant ID (Link to Parent)

5. **Shortlisted Leads**
   - Applicant (Link to Parent)
   - Compressed JSON
   - Score Reason
   - Created At

## Setup Instructions

1. **Environment Setup**
   ```bash
   # Create and activate virtual environment
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   
   # Install dependencies
   pip install -r requirements.txt
   ```

2. **Environment Variables**
   Create a `.env` file with the following variables:
   ```
   AIRTABLE_API_KEY=your_api_key
   AIRTABLE_BASE_ID=your_base_id
   LLM_PROVIDER=openai  # or anthropic or gemini
   LLM_API_KEY=your_llm_api_key
   ```

3. **Airtable Base Setup**
   - Create a new base with the five tables described above
   - Set up the field types and links as specified
   - Create forms for Personal Details, Work Experience, and Salary Preferences

## Usage

The system provides three main operations:

1. **Process an Applicant**
   ```bash
   python main.py process APP123
   ```
   This will:
   - Compress data from child tables into JSON
   - Evaluate for shortlisting
   - Run LLM evaluation

2. **Compress Data Only**
   ```bash
   python main.py compress APP123
   ```
   This will only compress the data without running evaluations.

3. **Decompress Data**
   ```bash
   python main.py decompress APP123
   ```
   This will expand compressed JSON back into the child tables.

## Shortlisting Criteria

Candidates are automatically shortlisted if they meet ALL of the following criteria:

1. **Experience**
   - ≥ 4 years total experience OR
   - Worked at a Tier-1 company (Google, Meta, OpenAI, etc.)

2. **Compensation**
   - Preferred Rate ≤ $100 USD/hour AND
   - Availability ≥ 20 hours/week

3. **Location**
   - Based in: US, Canada, UK, Germany, or India

## LLM Evaluation

The system uses OpenAI's GPT-4 (configurable) to:
1. Generate a 75-word summary of the candidate
2. Assign a quality score (1-10)
3. Identify missing or contradictory information
4. Suggest follow-up questions

Features:
- Automatic retry with exponential backoff
- Token usage limits
- Caching to prevent duplicate evaluations
- Multi-provider support (OpenAI, Anthropic, Google)

## Extending the System

### Adding New Shortlist Criteria

1. Add new constants to `config.py`
2. Create new evaluation method in `ShortlistAutomation` class
3. Update `evaluate_candidate()` to include new criteria

### Supporting New LLM Providers

1. Add provider configuration to `config.py`
2. Create new provider-specific method in `LLMEvaluator`
3. Update response parsing as needed

### Customizing the Form Flow

1. Create new child tables in Airtable
2. Update JSON compression/decompression logic
3. Modify the evaluation criteria as needed

## Security Notes

- API keys are stored in environment variables
- LLM calls have rate limiting and token caps
- Sensitive data is handled within your infrastructure
- No external services beyond Airtable and LLM provider

## Troubleshooting

Common issues and solutions:

1. **Missing Data**
   - Verify all required forms are submitted
   - Check Applicant ID links are correct
   - Ensure date formats are consistent

2. **API Errors**
   - Verify API keys are valid
   - Check rate limits
   - Confirm network connectivity

3. **Evaluation Issues**
   - Review shortlist criteria in config
   - Check currency conversion settings
   - Verify LLM provider status 