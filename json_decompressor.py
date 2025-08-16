import json
from typing import Dict, List, Any
from pyairtable import Table
from config import *

class JsonDecompressor:
    def __init__(self):
        self.applicants_table = Table(AIRTABLE_API_KEY, BASE_ID, TABLE_APPLICANTS)
        self.personal_table = Table(AIRTABLE_API_KEY, BASE_ID, TABLE_PERSONAL)
        self.experience_table = Table(AIRTABLE_API_KEY, BASE_ID, TABLE_EXPERIENCE)
        self.salary_table = Table(AIRTABLE_API_KEY, BASE_ID, TABLE_SALARY)

    def get_compressed_json(self, applicant_id: str) -> Dict[str, Any]:
        """Fetch compressed JSON for an applicant."""
        records = self.applicants_table.all(formula=f"{{Applicant ID}}='{applicant_id}'")
        if not records:
            raise ValueError(f"No applicant found with ID: {applicant_id}")
        
        compressed_json = records[0]['fields'].get(FIELD_COMPRESSED_JSON)
        if not compressed_json:
            raise ValueError(f"No compressed JSON found for applicant: {applicant_id}")
        
        return json.loads(compressed_json)

    def update_personal_details(self, applicant_id: str, personal_data: Dict[str, Any]) -> None:
        """Update personal details table."""
        records = self.personal_table.all(formula=f"{{Applicant ID}}='{applicant_id}'")
        
        fields = {
            'Full Name': personal_data.get('name'),
            'Email': personal_data.get('email'),
            'Location': personal_data.get('location'),
            'LinkedIn': personal_data.get('linkedin'),
            'Applicant ID': applicant_id
        }
        
        if records:
            # Update existing record
            self.personal_table.update(records[0]['id'], fields)
        else:
            # Create new record
            self.personal_table.create(fields)

    def update_work_experience(self, applicant_id: str, experience_data: List[Dict[str, Any]]) -> None:
        """Update work experience table."""
        # First, get existing records
        existing_records = self.experience_table.all(formula=f"{{Applicant ID}}='{applicant_id}'")
        existing_map = {
            self._experience_key(record['fields']): record['id']
            for record in existing_records
        }
        
        # Process each experience entry
        for exp in experience_data:
            fields = {
                'Company': exp.get('company'),
                'Title': exp.get('title'),
                'Start': exp.get('start'),
                'End': exp.get('end'),
                'Technologies': exp.get('technologies', []),
                'Applicant ID': applicant_id
            }
            
            exp_key = self._experience_key(exp)
            if exp_key in existing_map:
                # Update existing record
                self.experience_table.update(existing_map[exp_key], fields)
                del existing_map[exp_key]
            else:
                # Create new record
                self.experience_table.create(fields)
        
        # Delete any remaining old records
        for record_id in existing_map.values():
            self.experience_table.delete(record_id)

    def update_salary_preferences(self, applicant_id: str, salary_data: Dict[str, Any]) -> None:
        """Update salary preferences table."""
        records = self.salary_table.all(formula=f"{{Applicant ID}}='{applicant_id}'")
        
        fields = {
            'Preferred Rate': salary_data.get('preferred_rate'),
            'Minimum Rate': salary_data.get('minimum_rate'),
            'Currency': salary_data.get('currency'),
            'Availability': salary_data.get('availability'),
            'Applicant ID': applicant_id
        }
        
        if records:
            # Update existing record
            self.salary_table.update(records[0]['id'], fields)
        else:
            # Create new record
            self.salary_table.create(fields)

    def _experience_key(self, exp: Dict[str, Any]) -> str:
        """Create a unique key for an experience record."""
        company = exp.get('company', '')
        title = exp.get('title', '')
        start = exp.get('start', '')
        return f"{company}|{title}|{start}"

    def decompress_and_update(self, applicant_id: str) -> None:
        """Decompress JSON and update all child tables."""
        data = self.get_compressed_json(applicant_id)
        
        # Update each child table
        self.update_personal_details(applicant_id, data['personal'])
        self.update_work_experience(applicant_id, data['experience'])
        self.update_salary_preferences(applicant_id, data['salary'])

if __name__ == "__main__":
    # Example usage
    decompressor = JsonDecompressor()
    
    # Replace with actual applicant ID
    applicant_id = "APP123"
    decompressor.decompress_and_update(applicant_id) 