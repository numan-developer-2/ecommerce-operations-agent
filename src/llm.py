import hashlib
import json
import os
import time
from typing import Any, Dict, List, Optional, Protocol
from google import genai
from google.genai import types
from src.config import GEMINI_API_KEY, MODEL_ID, CACHE_DIR

class LLMClient(Protocol):
    def generate_tool_calls(self, prompt: str, tools: List[types.Tool]) -> List[Dict[str, Any]]:
        ...

class GeminiClient:
    def __init__(self):
        self.client = genai.Client(api_key=GEMINI_API_KEY)
        self.model_id = MODEL_ID

    def _get_cache_key(self, prompt: str, tools_json: str) -> str:
        content = f"{self.model_id}:{prompt}:{tools_json}"
        return hashlib.sha256(content.encode()).hexdigest()

    def generate_tool_calls(self, prompt: str, tools: List[types.Tool]) -> Dict[str, Any]:
        tools_json = json.dumps([t.model_dump() for t in tools], sort_keys=True)
        cache_key = self._get_cache_key(prompt, tools_json)
        cache_path = os.path.join(CACHE_DIR, f"{cache_key}.json")

        if os.path.exists(cache_path):
            with open(cache_path, "r") as f:
                return json.load(f)

        try:
            config = types.GenerateContentConfig(
                tools=tools,
                tool_config=types.ToolConfig(
                    function_calling_config=types.FunctionCallingConfig(
                        mode="ANY"  # Force tool choice
                    )
                ),
                temperature=0,
                system_instruction="You are an E-commerce Operations Assistant. Use tools to answer user queries."
            )
            
            # HttpOptions timeout is in MILLISECONDS
            # Disable SDK retry
            response = self.client.models.generate_content(
                model=self.model_id,
                contents=prompt,
                config=config
            )

            # Extract tool calls from response
            tool_calls = []
            if response.candidates and response.candidates[0].content.parts:
                for part in response.candidates[0].content.parts:
                    if part.function_call:
                        tool_calls.append({
                            "name": part.function_call.name,
                            "args": part.function_call.args
                        })

            result = {"tool_calls": tool_calls, "latency": 0.0} # Latency simplified for now
            
            with open(cache_path, "w") as f:
                json.dump(result, f)
                
            return result

        except Exception as e:
            # Do not cache provider errors
            raise e

class FakeClient:
    """Deterministic client for testing."""
    def __init__(self, script: Dict[str, Any]):
        self.script = script # Mapping of prompt_hash to scripted response

    def generate_tool_calls(self, prompt: str, tools: List[types.Tool]) -> Dict[str, Any]:
        prompt_hash = hashlib.sha256(prompt.encode()).hexdigest()
        return self.script.get(prompt_hash, {"tool_calls": [], "latency": 0.0})
