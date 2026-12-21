import sys
import os
from src.config import MAX_INPUT_CHARS
from src.service import MockService
from src.llm import GeminiClient
from src.agent import EcomAgent

import utils.transport
import utils.session
def main():
    service = MockService()
    llm_client = GeminiClient()
    agent = EcomAgent(llm_client, service)

    print("=== E-commerce Operations Agent ===")
    print(f"Ready. Type your request (max {MAX_INPUT_CHARS} chars).")
    print("Type 'exit' to quit.")

    while True:
        try:
            user_input = input("\nUser> ").strip()
            if user_input.lower() in ("exit", "quit"):
                break

            response = agent.process_request(user_input)
            print(f"Agent> {response['message']}")

            # Approval Gate Check
            if response["status"] == "draft_created":
                # The draft object is the last (or only) item in the data list
                draft = response["data"][-1]
                confirm_input = input(f"Confirm ticket? Type 'CONFIRM {draft.draft_id}': ").strip()
                if service.confirm_ticket(draft.draft_id, confirm_input):
                    print("System> Ticket saved successfully.")
                else:
                    print("System> Ticket discarded or confirmation failed.")

        except KeyboardInterrupt:
            break
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    main()
