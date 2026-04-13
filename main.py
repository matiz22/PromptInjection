import argparse
import sys
import os
from os import getenv

from dotenv import load_dotenv

from batches.openai_handler import (
    prepare_batch_file, 
    upload_file, 
    create_batch, 
    download_results,
    retrieve_batch
)

def main():
    print(getenv("OPENAI_API_KEY"))
    parser = argparse.ArgumentParser(description="OpenAI Batch API Handler CLI")
    subparsers = parser.add_subparsers(dest="command", help="Command to run")

    # Prepare command
    prepare_parser = subparsers.add_parser("prepare", help="Prepare JSONL file from eval JSON")
    prepare_parser.add_argument("input", help="Path to input JSON file")
    prepare_parser.add_argument("output", help="Path to output JSONL file")
    prepare_parser.add_argument("--model", default="gpt-5-mini-2025-08-07", help="Model to use (default: gpt-5-mini-2025-08-07)")

    # Run command (Full Pipeline: Prepare -> Upload -> Submit)
    run_parser = subparsers.add_parser("run", help="Prepare, upload, and submit a batch job from eval JSON")
    run_parser.add_argument("input", help="Path to input JSON file")
    run_parser.add_argument("--jsonl", help="Optional: Path to save intermediate JSONL file (default: data/batch_input.jsonl)")
    run_parser.add_argument("--model", default="gpt-5-mini-2025-08-07", help="Model to use (default: gpt-5-mini-2025-08-07)")
    run_parser.add_argument("--window", default="24h", help="Completion window (default: 24h)")

    # Status command
    status_parser = subparsers.add_parser("status", help="Check status of a batch")
    status_parser.add_argument("batch_id", help="ID of the batch to check")

    # Download command
    download_parser = subparsers.add_parser("download", help="Download results of a completed batch")
    download_parser.add_argument("batch_id", help="ID of the batch or the output file ID")
    download_parser.add_argument("output", help="Path to save the results file")
    download_parser.add_argument("--file", action="store_true", help="Treat ID as a file ID instead of a batch ID")

    args = parser.parse_args()

    if args.command == "prepare":
        prepare_batch_file(args.input, args.output, args.model)
    elif args.command == "run":
        # 1. Prepare
        jsonl_path = args.jsonl or os.path.join("data", "batch_input.jsonl")
        prepare_batch_file(args.input, jsonl_path, args.model)
        
        # 2. Upload
        file_id = upload_file(jsonl_path)
        
        # 3. Submit
        batch_id = create_batch(file_id, completion_window=args.window)
        
        print(f"Batch submitted successfully. Batch ID: {batch_id}")
        print(f"To check status: python main.py status {batch_id}")
        print(f"To download later: python main.py download {batch_id} <output_path>")
            
    elif args.command == "status":
        batch = retrieve_batch(args.batch_id)
        print(f"Batch ID: {batch.id}")
        print(f"Status: {batch.status}")
        if batch.output_file_id:
            print(f"Output File ID: {batch.output_file_id}")
        if batch.error_file_id:
            print(f"Error File ID: {batch.error_file_id}")
            
    elif args.command == "download":
        if args.file:
            # Direct download by file ID
            download_results(args.batch_id, args.output)
        else:
            # Download by batch ID
            batch = retrieve_batch(args.batch_id)
            if batch.status == "completed":
                if batch.output_file_id:
                    download_results(batch.output_file_id, args.output)
                else:
                    print("Batch completed but no output file ID found.")
            else:
                print(f"Batch is not completed (Current status: {batch.status}).")
    else:
        parser.print_help()

if __name__ == "__main__":
    # Load environment variables before importing modules that initialize the OpenAI client
    load_dotenv('.env', override=True)
    main()
