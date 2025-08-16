import json
from typing import Dict, Any, Optional
import openai
from retry import retry
from config import *

class LLMEvaluator:
    def __init__(self):
        self.applicants_table = Table(AIRTABLE_API_KEY, BASE_ID, TABLE_APPLICANTS)
        
        # Initialize LLM client based on provider
        if LLM_PROVIDER == 'openai':
            openai.api_key = LLM_API_KEY
        else:
            raise ValueError(f"Unsupported LLM provider: {LLM_PROVIDER}")

    @retry(tries=MAX_RETRIES, delay=1, backoff=RETRY_BACKOFF)
    def evaluate_with_llm(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Send data to LLM for evaluation."""
        prompt = f"""You are a recruiting analyst. Given this JSON applicant profile, do four things:
1. Provide a concise 75-word summary.
2. Rate overall candidate quality from 1-10 (higher is better).
3. List any data gaps or inconsistencies you notice.
4. Suggest up to three follow-up questions to clarify gaps.

Profile:
{json.dumps(data, indent=2)}

Return exactly:
Summary: <text>
Score: <integer>
Issues: <comma-separated list or 'None'>
Follow-Ups: <bullet list>
"""

        if LLM_PROVIDER == 'openai':
            response = openai.ChatCompletion.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are a recruiting analyst evaluating job candidates."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=MAX_TOKENS,
                temperature=0.7
            )
            return self._parse_openai_response(response.choices[0].message.content)
        else:
            raise ValueError(f"Unsupported LLM provider: {LLM_PROVIDER}")

    def _parse_openai_response(self, response: str) -> Dict[str, Any]:
        """Parse the LLM response into structured data."""
        lines = response.split('\n')
        result = {
            'summary': '',
            'score': 0,
            'issues': [],
            'follow_ups': []
        }
        
        current_section = None
        for line in lines:
            line = line.strip()
            if line.startswith('Summary:'):
                current_section = 'summary'
                result['summary'] = line.replace('Summary:', '').strip()
            elif line.startswith('Score:'):
                current_section = None
                score_str = line.replace('Score:', '').strip()
                try:
                    result['score'] = int(score_str)
                except ValueError:
                    result['score'] = 0
            elif line.startswith('Issues:'):
                current_section = None
                issues = line.replace('Issues:', '').strip()
                if issues.lower() != 'none':
                    result['issues'] = [i.strip() for i in issues.split(',')]
            elif line.startswith('Follow-Ups:'):
                current_section = 'follow_ups'
            elif line.startswith('•') and current_section == 'follow_ups':
                result['follow_ups'].append(line.replace('•', '').strip())
            elif current_section == 'summary':
                result['summary'] += ' ' + line
        
        return result

    def evaluate_candidate(self, applicant_id: str) -> None:
        """Evaluate a candidate using LLM and update Airtable."""
        # Get compressed JSON
        records = self.applicants_table.all(formula=f"{{Applicant ID}}='{applicant_id}'")
        if not records:
            raise ValueError(f"No applicant found with ID: {applicant_id}")
        
        record = records[0]
        compressed_json = record['fields'].get(FIELD_COMPRESSED_JSON)
        if not compressed_json:
            raise ValueError(f"No compressed JSON found for applicant: {applicant_id}")
        
        # Get previous evaluation to check if we need to re-evaluate
        previous_json = record['fields'].get('Previous JSON')
        if previous_json == compressed_json:
            print(f"Skipping evaluation for {applicant_id} - JSON unchanged")
            return
        
        # Evaluate with LLM
        data = json.loads(compressed_json)
        evaluation = self.evaluate_with_llm(data)
        
        # Update Airtable
        self.applicants_table.update(record['id'], {
            FIELD_LLM_SUMMARY: evaluation['summary'],
            FIELD_LLM_SCORE: evaluation['score'],
            FIELD_LLM_FOLLOWUPS: '\n'.join(f"• {q}" for q in evaluation['follow_ups']),
            'LLM Issues': ', '.join(evaluation['issues']) if evaluation['issues'] else 'None',
            'Previous JSON': compressed_json  # Store current JSON for future comparison
        })

if __name__ == "__main__":
    # Example usage
    evaluator = LLMEvaluator()
    
    # Replace with actual applicant ID
    applicant_id = "APP123"
    evaluator.evaluate_candidate(applicant_id) 