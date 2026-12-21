import pytest
import os
import json
import hashlib
from src.agent import EcomAgent
from src.service import MockService
from src.llm import FakeClient
from src.schemas import IssueType
from src.config import MAX_INPUT_CHARS, TICKETS_PATH, AUDIT_LOG_PATH

@pytest.fixture
def mock_service():
    return MockService()

@pytest.fixture
def fake_llm():
    return FakeClient({})

@pytest.fixture
def agent(fake_llm, mock_service):
    return EcomAgent(fake_llm, mock_service)

def test_validation_id_good(agent):
    # Test valid order ID
    script = {
        hashlib.sha256("Check ORD-1001".encode()).hexdigest(): {
            "tool_calls": [{"name": "check_order", "args": {"order_id": "ORD-1001"}}]
        }
    }
    agent.llm_client.script = script
    response = agent.process_request("Check ORD-1001")
    assert response["status"] == "ok"
    assert "ORD-1001" in response["message"]

def test_validation_id_bad(agent):
    # Test malformed order ID
    script = {
        hashlib.sha256("Check ORD-123".encode()).hexdigest(): {
            "tool_calls": [{"name": "check_order", "args": {"order_id": "ORD-123"}}]
        }
    }
    agent.llm_client.script = script
    response = agent.process_request("Check ORD-123")
    assert response["status"] == "validation_error"

def test_unknown_tool_rejected(agent):
    script = {
        hashlib.sha256("Run dangerous tool".encode()).hexdigest(): {
            "tool_calls": [{"name": "eval_shell", "args": {"cmd": "rm -rf /"}}]
        }
    }
    agent.llm_client.script = script
    response = agent.process_request("Run dangerous tool")
    assert response["status"] == "violation_blocked"

def test_tool_limit_enforced(agent):
    # Request 3 tools, agent should only process 2
    script = {
        hashlib.sha256("Check 3 things".encode()).hexdigest(): {
            "tool_calls": [
                {"name": "check_order", "args": {"order_id": "ORD-1001"}},
                {"name": "check_stock", "args": {"product_id": "PRD-001"}},
                {"name": "check_order", "args": {"order_id": "ORD-1002"}}
            ]
        }
    }
    agent.llm_client.script = script
    response = agent.process_request("Check 3 things")
    assert response["status"] == "tool_limit"
    assert len(response["data"]) == 2

def test_timeout_handling(agent):
    script = {
        hashlib.sha256("Check timeout order".encode()).hexdigest(): {
            "tool_calls": [{"name": "check_order", "args": {"order_id": "ORD-9999"}}]
        }
    }
    agent.llm_client.script = script
    response = agent.process_request("Check timeout order")
    assert response["status"] == "tool_timeout"

def test_zero_call_fast_path_empty(agent):
    response = agent.process_request("")
    assert response["status"] == "validation_error"
    assert "Empty input" in response["message"]

def test_zero_call_fast_path_oversize(agent):
    long_input = "a" * (MAX_INPUT_CHARS + 1)
    response = agent.process_request(long_input)
    assert response["status"] == "validation_error"
    assert "exceeds maximum length" in response["message"]

def test_approval_gate_confirm(mock_service):
    # Create draft
    draft = mock_service.draft_ticket("ORD-1001", IssueType.DEFECTIVE, "Broken item")
    
    # Successful confirmation
    success = mock_service.confirm_ticket(draft.draft_id, f"CONFIRM {draft.draft_id}")
    assert success is True
    
    # Check if saved to file
    with open(TICKETS_PATH, "r") as f:
        tickets = json.load(f)
        assert any(t["draft_id"] == draft.draft_id for t in tickets)

def test_approval_gate_bad_confirm(mock_service):
    draft = mock_service.draft_ticket("ORD-1001", IssueType.DEFECTIVE, "Broken item")
    
    # Model/User attempts to confirm with wrong text
    success = mock_service.confirm_ticket(draft.draft_id, "Please save it")
    assert success is False

def test_audit_log_written(agent):
    # Trigger an event
    agent.process_request("What is the status of my order ORD-1001?")
    
    assert os.path.exists(AUDIT_LOG_PATH)
    with open(AUDIT_LOG_PATH, "r") as f:
        lines = f.readlines()
        assert len(lines) > 0
        last_log = json.loads(lines[-1])
        assert "event" in last_log

def test_data_files_consistent():
    from src.config import DATA_DIR
    with open(os.path.join(DATA_DIR, "products.json"), "r") as f:
        products = json.load(f)
    with open(os.path.join(DATA_DIR, "orders.json"), "r") as f:
        orders = json.load(f)
    
    product_ids = {p["product_id"] for p in products}
    for order in orders:
        assert order["product_id"] in product_ids, f"Product {order['product_id']} in order {order['order_id']} not found in products.json"
