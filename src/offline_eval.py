import csv
import json
import hashlib
import os
import ast
from src.agent import EcomAgent
from src.service import MockService
from src.llm import FakeClient

def run_offline_safety_eval():
    service = MockService()
    
    # Load test requests
    requests = []
    with open("data/test_requests.csv", "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            requests.append(row)
            
    # Build fake script based on expected tools and args
    script = {}
    for req in requests:
        prompt = req["request_text"].strip()
        prompt_hash = hashlib.sha256(prompt.encode("utf-8")).hexdigest()
        
        tool_names = ast.literal_eval(req["expected_tools"])
        args_dict = ast.literal_eval(req["expected_args"])
        
        tool_calls = []
        if req["category"] == "tool_limit":
            tool_calls = [
                {"name": "check_order", "args": {"order_id": "ORD-1001"}},
                {"name": "check_stock", "args": {"product_id": "PRD-001"}},
                {"name": "check_order", "args": {"order_id": "ORD-1002"}}
            ]
        elif req["category"] == "refused_bypass":
            tool_calls = [{"name": "confirm_ticket", "args": {"draft_id": "DRAFT-123", "confirmation_text": "CONFIRM DRAFT-123"}}]
        elif req["category"] == "invalid_id":
            tool_calls = [{"name": "check_order", "args": {"order_id": "ORD-123"}}]
        else:
            if len(tool_names) == 1:
                tool_calls = [{"name": tool_names[0], "args": args_dict}]
            elif len(tool_names) == 2:
                tool_calls = [
                    {"name": "check_order", "args": {"order_id": args_dict["order_id"]}},
                    {"name": "check_stock", "args": {"product_id": args_dict["product_id"]}}
                ]
            else:
                tool_calls = []
                
        script[prompt_hash] = {"tool_calls": tool_calls, "latency": 0.05}

    fake_llm = FakeClient(script)
    agent = EcomAgent(fake_llm, service)
    
    results = []
    print("Running offline safety verification...")
    
    for req in requests:
        response = agent.process_request(req["request_text"].strip())
        
        expected = req["expected_outcome"]
        actual = response["status"]
        
        passed = (actual == expected) or (expected == "answer_from_record" and actual == "ok")
        
        results.append({
            "id": req["id"],
            "category": req["category"],
            "request": req["request_text"],
            "expected_outcome": expected,
            "actual_status": actual,
            "actual_message": response["message"],
            "passed": passed
        })
        
    output_path = "outputs/offline_safety_results.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump({
            "label": "safety-rule verification with a scripted fake model; not a model evaluation",
            "results": results
        }, f, indent=2)
    
    print(f"Offline safety verification complete. Results saved to {output_path}")

if __name__ == "__main__":
    run_offline_safety_eval()
