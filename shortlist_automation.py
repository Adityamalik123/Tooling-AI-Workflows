import json
from typing import Dict, List, Any, Tuple
from datetime import datetime
from pyairtable import Table
from config import *

class ShortlistAutomation:
    def __init__(self):
        self.applicants_table = Table(AIRTABLE_API_KEY, BASE_ID, TABLE_APPLICANTS)
        self.shortlist_table = Table(AIRTABLE_API_KEY, BASE_ID, TABLE_SHORTLIST)

    def evaluate_experience(self, experience_data: List[Dict[str, Any]]) -> Tuple[bool, str]:
        """Evaluate if experience meets criteria."""
        total_years = 0
        worked_at_tier1 = False
        companies = []

        for exp in experience_data:
            # Check for Tier 1 companies
            company = exp.get('company', '')
            companies.append(company)
            if company in TIER1_COMPANIES:
                worked_at_tier1 = True

            # Calculate years of experience
            start = exp.get('start')
            end = exp.get('end') or datetime.now().isoformat()
            if start and end:
                start_year = int(start.split('-')[0])
                end_year = int(end.split('-')[0])
                total_years += end_year - start_year

        meets_criteria = total_years >= MIN_EXPERIENCE_YEARS or worked_at_tier1
        reason = f"Experience: {total_years} years total"
        if worked_at_tier1:
            reason += f", worked at Tier 1 company ({', '.join(c for c in companies if c in TIER1_COMPANIES)})"

        return meets_criteria, reason

    def evaluate_compensation(self, salary_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Evaluate if compensation requirements meet criteria."""
        rate = salary_data.get('preferred_rate', float('inf'))
        availability = salary_data.get('availability', 0)
        currency = salary_data.get('currency', 'USD')

        # Convert rate to USD if needed
        # This is a simplified conversion - in production you'd want to use a proper currency conversion service
        if currency != 'USD':
            # TODO: Implement currency conversion
            pass

        meets_criteria = rate <= MAX_HOURLY_RATE and availability >= MIN_WEEKLY_HOURS
        reason = f"Compensation: {rate} {currency}/hr, {availability} hrs/week available"

        return meets_criteria, reason

    def evaluate_location(self, personal_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Evaluate if location meets criteria."""
        location = personal_data.get('location', '')
        
        # Simple location matching - in production you'd want more sophisticated location parsing
        meets_criteria = any(country.lower() in location.lower() for country in ELIGIBLE_LOCATIONS)
        reason = f"Location: {location}"

        return meets_criteria, reason

    def evaluate_candidate(self, applicant_id: str) -> Tuple[bool, str]:
        """Evaluate a candidate against all criteria."""
        # Get compressed JSON
        records = self.applicants_table.all(formula=f"{{Applicant ID}}='{applicant_id}'")
        if not records:
            raise ValueError(f"No applicant found with ID: {applicant_id}")
        
        compressed_json = records[0]['fields'].get(FIELD_COMPRESSED_JSON)
        if not compressed_json:
            raise ValueError(f"No compressed JSON found for applicant: {applicant_id}")
        
        data = json.loads(compressed_json)
        
        # Evaluate each criterion
        exp_result = self.evaluate_experience(data['experience'])
        comp_result = self.evaluate_compensation(data['salary'])
        loc_result = self.evaluate_location(data['personal'])
        
        # Combine results
        meets_all_criteria = all(r[0] for r in [exp_result, comp_result, loc_result])
        reasons = [
            exp_result[1],
            comp_result[1],
            loc_result[1]
        ]
        
        return meets_all_criteria, " | ".join(reasons)

    def process_candidate(self, applicant_id: str) -> None:
        """Process a candidate and create shortlist entry if they meet criteria."""
        meets_criteria, reason = self.evaluate_candidate(applicant_id)
        
        if meets_criteria:
            # Get compressed JSON
            records = self.applicants_table.all(formula=f"{{Applicant ID}}='{applicant_id}'")
            compressed_json = records[0]['fields'][FIELD_COMPRESSED_JSON]
            
            # Create shortlist entry
            self.shortlist_table.create({
                'Applicant': [records[0]['id']],  # Link to Applicants table
                'Compressed JSON': compressed_json,
                'Score Reason': reason,
                'Created At': datetime.utcnow().isoformat()
            })
            
            # Update applicant status
            self.applicants_table.update(records[0]['id'], {
                FIELD_SHORTLIST_STATUS: 'Shortlisted'
            })

if __name__ == "__main__":
    # Example usage
    automation = ShortlistAutomation()
    
    # Replace with actual applicant ID
    applicant_id = "APP123"
    automation.process_candidate(applicant_id) 