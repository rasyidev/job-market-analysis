import asyncio
import json
import logging
import argparse
from pathlib import Path
from tqdm import tqdm
from src.domain.schemas import JobPosting
from src.application.analyzer import JobAnalyzer

# Configure Logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

async def process_job(sem: asyncio.Semaphore, analyzer: JobAnalyzer, line: str, output_file: Path):
    """
    Process a single line (job posting) with semaphore concurrency control.
    """
    async with sem:
        try:
            data = json.loads(line)
            posting = JobPosting(**data)
            
            analysis = await analyzer.analyze(posting)
            
            if analysis:
                result = {
                    **posting.model_dump(),
                    **analysis.model_dump()
                }
                
                # Append result to output file immediately (thread-safe enough for append mode in most OS for small writes, but using lock is better practice strictly speaking)
                # For simplicity in this script, we'll just write line by line.
                with open(output_file, 'a') as f:
                    f.write(json.dumps(result) + '\n')
                    
        except json.JSONDecodeError:
            logger.error(f"Skipping invalid JSON line: {line[:50]}...")
        except Exception as e:
            logger.error(f"Error processing job: {e}")

async def main():
    parser = argparse.ArgumentParser(description="Analyze job market data using Ollama.")
    parser.add_argument("--input", "-i", type=str, default="data/raw_jobs.jsonl", help="Path to input JSONL file")
    parser.add_argument("--output", "-o", type=str, default="data/analyzed_jobs.jsonl", help="Path to output JSONL file")
    parser.add_argument("--concurrency", "-c", type=int, default=5, help="Number of concurrent LLM requests")
    
    args = parser.parse_args()
    
    input_path = Path(args.input)
    output_path = Path(args.output)
    
    if not input_path.exists():
        logger.error(f"Input file not found: {input_path}")
        return

    # Clear output file if it exists (or maybe we want to append? Let's clear for a fresh run)
    if output_path.exists():
        logger.info(f"Clearing existing output file: {output_path}")
        output_path.unlink()
    
    analyzer = JobAnalyzer()
    sem = asyncio.Semaphore(args.concurrency)
    tasks = []

    logger.info(f"Starting analysis on {input_path} with {args.concurrency} concurrent workers...")

    # precise line counting for progress bar
    total_lines = sum(1 for _ in open(input_path))

    with open(input_path, 'r') as f:
        for line in f:
            if line.strip():
                tasks.append(process_job(sem, analyzer, line, output_path))

    # Run tasks with progress bar
    for f in tqdm(asyncio.as_completed(tasks), total=len(tasks), desc="Analyzing Jobs"):
        await f

    logger.info(f"Analysis complete. Results saved to {output_path}")

if __name__ == "__main__":
    asyncio.run(main())
