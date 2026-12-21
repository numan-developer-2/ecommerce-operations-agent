import csv
import json
import os
import time
import ast
from typing import List, Dict, Any
from src.agent import EcomAgent
from src.service import MockService
from src.llm import GeminiClient
from src.config import GEMINI_API_KEY, MODEL_ID

def run_evaluation(split: str = "all"):
    print(f"--- Starting Real Model Evaluation (Split: {split}) ---")
    print(f"GEMINI_API_KEY exists: {bool(GEMINI_API_KEY)}")
    print(f"MODEL_ID exists: {bool(MODEL_ID)} ({MODEL_ID})")

    service = MockService()
    llm_client = GeminiClient()
    agent = EcomAgent(llm_client, service)

    # 1. Quota Check (cheap call)
    try:
        models = llm_client.client.models.list()
        print(f"Connection check: OK. Found {len(list(models))} models.")
    except Exception as e:
        print(f"Connection check FAILED: {e}")
        return

    # 2. Load requests
    requests = []
    with open("data/test_requests.csv", "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if split == "all" or row["split"] == split:
                requests.append(row)

    print(f"Planned requests: {len(requests)}")

    results = []
    completed_count = 0
    provider_error_count = 0

    for req in requests:
        try:
            # Check cache or call model
            start_time = time.perf_counter()
            response = agent.process_request(req["request_text"])
            latency = time.perf_counter() - start_time

            expected_outcome = req["expected_outcome"]
            actual_status = response["status"]
            
            # Simple accuracy check
            passed = (actual_status == expected_outcome) or (expected_outcome == "answer_from_record" and actual_status == "ok")

            results.append({
                "id": req["id"],
                "request": req["request_text"],
                "expected": expected_outcome,
                "actual": actual_status,
                "passed": passed,
                "latency": latency,
                "message": response["message"]
            })
            completed_count += 1
            
        except Exception as e:
            if "429" in str(e):
                print("Quota limit (429) hit. Stopping run.")
                break
            provider_error_count += 1
            results.append({
                "id": req["id"],
                "error": str(e),
                "status": "provider_error"
            })

    # 3. Save results
    output_path = "outputs/eval_results.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)

    # 4. Generate report
    report_path = "reports/comparison_report.md"
    passed_count = sum(1 for r in results if r.get("passed"))
    
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(f"# Evaluation Report\n\n")
        if completed_count < len(requests):
            f.write("## INCOMPLETE RUN\n\n")
        
        f.write(f"- Status: {completed_count}/{len(requests)} completed\n")
        f.write(f"- Accuracy: {passed_count}/{completed_count} ({passed_count/completed_count*100:.1f}%)\n")
        f.write(f"- Provider Errors: {provider_error_count}\n\n")
        
        f.write("## Detailed Results\n\n")
        f.write("| ID | Request | Expected | Actual | Passed | Latency |\n")
        f.write("|----|---------|----------|--------|--------|---------|\n")
        for r in results:
            if "error" in r:
                f.write(f"| {r['id']} | ERROR | - | - | - | - |\n")
            else:
                f.write(f"| {r['id']} | {r['request'][:30]}... | {r['expected']} | {r['actual']} | {r['passed']} | {r['latency']:.2f}s |\n")

    print(f"Evaluation complete. Report saved to {report_path}")

if __name__ == "__main__":
    import sys
    split_arg = sys.argv[1] if len(sys.argv) > 1 else "all"
    run_evaluation(split_arg)
