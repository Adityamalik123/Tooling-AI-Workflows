# Mercor Mini-Interview Task: Airtable Multi-Table Form + JSON Automation

## Airtable Base Setup

### Base Link
[Contractor Application Tracking Base](https://airtable.com/invite/xxxxx)  // Replace with your actual share link

### Tables Structure

1. **Applicants (Parent Table)**
   | Field Name | Type | Description |
   |------------|------|-------------|
   | Applicant ID | Single Line Text | Primary key - Auto-generated unique identifier |
   | Compressed JSON | Long Text | Stores the compressed data from child tables |
   | Shortlist Status | Single Select | Options: Pending, Shortlisted, Rejected |
   | LLM Summary | Long Text | AI-generated summary of the candidate |
   | LLM Score | Number | AI-assigned score (1-10) |
   | LLM Follow-Ups | Long Text | AI-suggested follow-up questions |

2. **Personal Details (One-to-One)**
   | Field Name | Type | Description |
   |------------|------|-------------|
   | ID | AutoNumber | Primary key |
   | Applicant ID | Link to Applicants | Foreign key with UNIQUE constraint |
   | Full Name | Single Line Text | Applicant's full name |
   | Email | Email | Contact email |
   | Location | Single Line Text | Current location |
   | LinkedIn | URL | LinkedIn profile link |

3. **Work Experience (One-to-Many)**
   | Field Name | Type | Description |
   |------------|------|-------------|
   | ID | AutoNumber | Primary key |
   | Applicant ID | Link to Applicants | Foreign key |
   | Company | Single Line Text | Company name |
   | Title | Single Line Text | Job title |
   | Start | Date | Start date |
   | End | Date | End date (empty if current) |
   | Technologies | Multiple Select | Tech stack used |

4. **Salary Preferences (One-to-One)**
   | Field Name | Type | Description |
   |------------|------|-------------|
   | ID | AutoNumber | Primary key |
   | Applicant ID | Link to Applicants | Foreign key with UNIQUE constraint |
   | Preferred Rate | Currency | Desired hourly rate |
   | Minimum Rate | Currency | Minimum acceptable rate |
   | Currency | Single Select | Rate currency (USD, EUR, etc.) |
   | Availability | Number | Hours available per week |

5. **Shortlisted Leads**
   | Field Name | Type | Description |
   |------------|------|-------------|
   | ID | AutoNumber | Primary key |
   | Applicant | Link to Applicants | Foreign key |
   | Compressed JSON | Long Text | Copy of data at time of shortlisting |
   | Score Reason | Long Text | Explanation of shortlist decision |
   | Created At | DateTime | When the lead was created |

### Forms

1. **Personal Details Form**
   [Personal Details Entry Form](https://airtable.com/xxxxx)  // Replace with your form link
   - First form to be filled out
   - Creates new Applicant record
   - One submission per applicant

2. **Work Experience Form**
   [Work Experience Entry Form](https://airtable.com/xxxxx)  // Replace with your form link
   - Multiple submissions allowed per applicant
   - Links to existing Applicant ID
   - Required fields: Company, Title, Start Date

3. **Salary Preferences Form**
   [Salary Preferences Entry Form](https://airtable.com/xxxxx)  // Replace with your form link
   - One submission per applicant
   - Links to existing Applicant ID
   - Required fields: Preferred Rate, Currency, Availability

## Technical Implementation

### Repository Structure
```
airtable_automation/
├── config.py              # Configuration and constants
├── json_compressor.py     # Compresses child table data
├── json_decompressor.py   # Expands JSON back to tables
├── shortlist_automation.py # Evaluates candidates
├── llm_evaluation.py      # AI-based assessment
├── main.py               # CLI interface
└── README.md             # Setup instructions
```

### Installation
```bash
# Clone the repository
git clone https://github.com/yourusername/airtable-automation.git
cd airtable-automation

# Set up virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your API keys
```

### Usage Examples

1. **Process New Applicant**
   ```bash
   python main.py process APP123
   ```

2. **Update Existing Data**
   ```bash
   python main.py decompress APP123
   # Make changes in Airtable
   python main.py process APP123
   ```

3. **Compress Data Only**
   ```bash
   python main.py compress APP123
   ```

### JSON Data Structure
```json
{
  "personal": {
    "name": "Jane Doe",
    "email": "jane@example.com",
    "location": "New York, US",
    "linkedin": "https://linkedin.com/in/janedoe"
  },
  "experience": [
    {
      "company": "Google",
      "title": "Senior Software Engineer",
      "start": "2020-01",
      "end": "2023-06",
      "technologies": ["Python", "React", "AWS"]
    }
  ],
  "salary": {
    "preferred_rate": 95,
    "minimum_rate": 85,
    "currency": "USD",
    "availability": 30
  }
}
```

### Shortlisting Logic

```python
def meets_criteria(data):
    return (
        (experience_years >= 4 or worked_at_tier1) and
        (preferred_rate <= 100 and availability >= 20) and
        (location in eligible_countries)
    )
```

### LLM Integration

The system uses OpenAI's GPT-4 with the following prompt structure:
```
You are a recruiting analyst. Given this JSON applicant profile:
{profile_json}

Provide:
1. 75-word summary
2. Quality score (1-10)
3. Data gaps/inconsistencies
4. Follow-up questions
```

### Error Handling

1. **Data Validation**
   - Required field checks
   - Date format validation
   - Currency normalization

2. **API Resilience**
   - Exponential backoff
   - Rate limiting
   - Error logging

3. **Data Consistency**
   - Transaction-like updates
   - Backup of previous state
   - Validation before commits

## Customization Guide

### Adding New Fields
1. Add field in Airtable
2. Update JSON structure
3. Modify compression/decompression logic
4. Update evaluation criteria if needed

### Modifying Criteria
1. Edit `config.py` constants
2. Update `ShortlistAutomation` class
3. Adjust scoring logic

### Adding LLM Providers
1. Add provider config
2. Implement provider interface
3. Update response parsing

## Security Considerations

1. **API Keys**
   - Stored in environment variables
   - Never committed to code
   - Rotated regularly

2. **Data Privacy**
   - PII handling compliance
   - Data minimization
   - Secure transmission

3. **Access Control**
   - Role-based permissions
   - Audit logging
   - Session management

## Testing

1. **Unit Tests**
   - JSON compression/decompression
   - Evaluation logic
   - LLM integration

2. **Integration Tests**
   - End-to-end workflows
   - API interactions
   - Error scenarios

3. **Manual Testing**
   - Form submissions
   - Data validation
   - UI/UX verification

## Maintenance

1. **Monitoring**
   - API usage tracking
   - Error rate monitoring
   - Performance metrics

2. **Updates**
   - Dependency management
   - Security patches
   - Feature enhancements

3. **Backup**
   - Regular data exports
   - Version control
   - Rollback procedures