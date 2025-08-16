import json
from typing import Dict, List, Any
from pyairtable import Table
from datetime import datetime
from dateutil.parser import parse
from config import *

class JsonCompressor:
    def __init__(self):
        self.applicants_table = Table(AIRTABLE_API_KEY, BASE_ID, TABLE_APPLICANTS)
        self.personal_table = Table(AIRTABLE_API_KEY, BASE_ID, TABLE_PERSONAL)
        self.experience_table = Table(AIRTABLE_API_KEY, BASE_ID, TABLE_EXPERIENCE)
        self.salary_table = Table(AIRTABLE_API_KEY, BASE_ID, TABLE_SALARY)

    def get_personal_details(self, applicant_id: str) -> Dict[str, Any]:
        """Fetch personal details for an applicant."""
        records = self.personal_table.all(formula=f"{{Applicant ID}}='{applicant_id}'")
        if not records:
            return {}
        
        record = records[0]['fields']
        return {
            "name": record.get('Full Name'),
            "email": record.get('Email'),
            "location": record.get('Location'),
            "linkedin": record.get('LinkedIn')
        }

    def get_work_experience(self, applicant_id: str) -> List[Dict[str, Any]]:
        """Fetch work experience records for an applicant."""
        records = self.experience_table.all(formula=f"{{Applicant ID}}='{applicant_id}'")
        experiences = []
        
        for record in records:
            fields = record['fields']
            experience = {
                "company": fields.get('Company'),
                "title": fields.get('Title'),
                "start": fields.get('Start'),
                "end": fields.get('End'),
                "technologies": fields.get('Technologies', [])
            }
            experiences.append(experience)
        
        return experiences

    def get_salary_preferences(self, applicant_id: str) -> Dict[str, Any]:
        """Fetch salary preferences for an applicant."""
        records = self.salary_table.all(formula=f"{{Applicant ID}}='{applicant_id}'")
        if not records:
            return {}
        
        record = records[0]['fields']
        return {
            "preferred_rate": record.get('Preferred Rate'),
            "minimum_rate": record.get('Minimum Rate'),
            "currency": record.get('Currency'),
            "availability": record.get('Availability')
        }

    def compress_applicant_data(self, applicant_id: str) -> str:
        """Compress all applicant data into a single JSON string."""
        compressed_data = {
            "personal": self.get_personal_details(applicant_id),
            "experience": self.get_work_experience(applicant_id),
            "salary": self.get_salary_preferences(applicant_id),
            "metadata": {
                "compressed_at": datetime.utcnow().isoformat(),
                "applicant_id": applicant_id
            }
        }
        
        return json.dumps(compressed_data)

    def update_compressed_json(self, applicant_id: str) -> None:
        """Update the Compressed JSON field for an applicant."""
        compressed_json = self.compress_applicant_data(applicant_id)
        
        # Find the record ID for this applicant
        records = self.applicants_table.all(formula=f"{{Applicant ID}}='{applicant_id}'")
        if not records:
            raise ValueError(f"No applicant found with ID: {applicant_id}")
        
        record_id = records[0]['id']
        
        # Update the record with compressed JSON
        self.applicants_table.update(record_id, {
            FIELD_COMPRESSED_JSON: compressed_json
        })

if __name__ == "__main__":
    # Example usage
    compressor = JsonCompressor()
    
    # Replace with actual applicant ID
    applicant_id = "APP123"
    compressor.update_compressed_json(applicant_id) 