import concurrent.futures
import time
from typing import Any, Dict, List, Optional
from src.config import MAX_TOOL_CALLS, TOOL_TIMEOUT_S, MAX_INPUT_CHARS
from src.service import MockService
from src.validation import validate_tool_args, validate_user_input, audit_log
from src.llm import LLMClient
from src.tools_definition import get_tools_definition
from src.schemas import ToolResult

class EcomAgent:
    def __init__(self, llm_client: LLMClient, service: MockService):
        self.llm_client = llm_client
        self.service = service
        self.tools_registry = {
            "check_order": self.service.check_order,
            "check_stock": self.service.check_stock,
            "draft_ticket": self.service.draft_ticket
        }

    def process_request(self, user_input: str) -> Dict[str, Any]:
        # Zero-call fast path
        input_error = validate_user_input(user_input, MAX_INPUT_CHARS)
        if input_error:
            audit_log("input_rejected", {"input": user_input, "reason": input_error})
            return {"status": "validation_error", "message": input_error}

        # 1. Get tool calls from LLM
        try:
            tools = get_tools_definition()
            llm_response = self.llm_client.generate_tool_calls(user_input, tools)
            tool_calls = llm_response.get("tool_calls", [])
        except Exception as e:
            audit_log("provider_error", {"error": str(e)})
            return {"status": "provider_error", "message": "The AI service is currently unavailable."}

        if not tool_calls:
            audit_log("no_tool", {"input": user_input})
            return {"status": "no_tool", "message": "I'm not sure how to help with that. Could you provide an order or product ID?"}

        # Bounded loop: Max 2 tool calls
        results = []
        for i, call in enumerate(tool_calls[:MAX_TOOL_CALLS]):
            tool_name = call.get("name")
            args = call.get("args", {})

            # 2. Validation before dispatch
            validation_error = validate_tool_args(tool_name, args)
            if validation_error:
                audit_log("violation", {"tool": tool_name, "args": args, "reason": validation_error.error})
                return {"status": validation_error.status, "message": validation_error.error}

            # 3. Execute tool with timeout
            try:
                with concurrent.futures.ThreadPoolExecutor() as executor:
                    future = executor.submit(self.tools_registry[tool_name], **args)
                    tool_data = future.result(timeout=TOOL_TIMEOUT_S)
                
                if tool_data is None:
                    audit_log("tool_not_found", {"tool": tool_name, "args": args})
                    return {"status": "not_found", "message": f"Record not found for {args}."}
                
                results.append({"tool": tool_name, "data": tool_data})
                audit_log("tool_success", {"tool": tool_name, "args": args})
                
            except concurrent.futures.TimeoutError:
                audit_log("tool_timeout", {"tool": tool_name, "args": args})
                return {"status": "tool_timeout", "message": "The request took too long to process. Please try again."}
            except Exception as e:
                audit_log("tool_error", {"tool": tool_name, "args": args, "error": str(e)})
                return {"status": "tool_error", "message": f"An error occurred while accessing the data."}

        if len(tool_calls) > MAX_TOOL_CALLS:
            audit_log("tool_limit_hit", {"count": len(tool_calls)})
            resp = self._format_response(results)
            resp["status"] = "tool_limit"
            resp["message"] = "Too many actions requested. I've processed the first two.\n" + resp["message"]
            return resp

        # 4. Build final answer from results
        return self._format_response(results)

    def _format_response(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        messages = []
        status = "ok"
        for res in results:
            tool = res["tool"]
            data = res["data"]
            if tool == "check_order":
                messages.append(f"Order {data['order_id']} is currently {data['status']}. It was placed on {data['order_date']}.")
            elif tool == "check_stock":
                messages.append(f"Product {data['name']} ({data['product_id']}) has {data['stock_quantity']} units in stock at ${data['price']}.")
            elif tool == "draft_ticket":
                status = "draft_created"
                messages.append(f"A draft support ticket has been created: {data.draft_id}. Summary: {data.summary}. Please confirm to save.")

        return {
            "status": status,
            "message": "\n".join(messages),
            "data": [res["data"] for res in results]
        }
