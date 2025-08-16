import argparse
from json_compressor import JsonCompressor
from json_decompressor import JsonDecompressor
from shortlist_automation import ShortlistAutomation
from llm_evaluation import LLMEvaluator
from config import *

def process_applicant(applicant_id: str, compress_only: bool = False) -> None:
    """Process a single applicant through the entire workflow."""
    print(f"Processing applicant {applicant_id}...")
    
    # Step 1: Compress data
    print("Compressing data...")
    compressor = JsonCompressor()
    compressor.update_compressed_json(applicant_id)
    
    if compress_only:
        print("Compression complete. Skipping other steps as requested.")
        return
    
    # Step 2: Evaluate for shortlisting
    print("Evaluating for shortlist...")
    shortlister = ShortlistAutomation()
    shortlister.process_candidate(applicant_id)
    
    # Step 3: LLM evaluation
    print("Running LLM evaluation...")
    evaluator = LLMEvaluator()
    evaluator.evaluate_candidate(applicant_id)
    
    print("Processing complete!")

def decompress_applicant(applicant_id: str) -> None:
    """Decompress data for a single applicant."""
    print(f"Decompressing data for applicant {applicant_id}...")
    decompressor = JsonDecompressor()
    decompressor.decompress_and_update(applicant_id)
    print("Decompression complete!")

def main():
    parser = argparse.ArgumentParser(description='Process applicant data in Airtable')
    parser.add_argument('action', choices=['process', 'compress', 'decompress'],
                      help='Action to perform')
    parser.add_argument('applicant_id', help='Applicant ID to process')
    
    args = parser.parse_args()
    
    try:
        if args.action == 'process':
            process_applicant(args.applicant_id)
        elif args.action == 'compress':
            process_applicant(args.applicant_id, compress_only=True)
        elif args.action == 'decompress':
            decompress_applicant(args.applicant_id)
    except Exception as e:
        print(f"Error processing applicant {args.applicant_id}: {str(e)}")
        raise

if __name__ == "__main__":
    main() 