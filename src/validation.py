import json
import logging
from typing import Any, Dict, Optional
from pydantic import ValidationError
from src.schemas import OrderCheckArgs, StockCheckArgs, DraftTicketArgs, ToolResult
from src.config import AUDIT_LOG_PATH

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger("agent_audit")

def audit_log(event_type: str, data: Dict[str, Any]):
    """Append a log entry to the audit log file."""
    entry = {
        "timestamp": logging.Formatter().formatTime(logging.LogRecord("audit", logging.INFO, "", 0, "", (), None)),
        "event": event_type,
        **data
    }
    with open(AUDIT_LOG_PATH, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")
    logger.info(f"Audit: {event_type} - {data}")

def validate_tool_args(tool_name: str, args: Dict[str, Any]) -> Optional[ToolResult]:
    """Validate tool arguments against Pydantic schemas."""
    try:
        if tool_name == "check_order":
            OrderCheckArgs(**args)
        elif tool_name == "check_stock":
            StockCheckArgs(**args)
        elif tool_name == "draft_ticket":
            DraftTicketArgs(**args)
        else:
            return ToolResult(success=False, error=f"Unknown tool: {tool_name}", status="violation_blocked")
        return None # Valid
    except ValidationError as e:
        return ToolResult(
            success=False, 
            error=f"Validation failed: {str(e)}", 
            status="validation_error"
        )
    except Exception as e:
        return ToolResult(
            success=False, 
            error=f"Unexpected error during validation: {str(e)}", 
            status="validation_error"
        )

def validate_user_input(text: str, max_chars: int) -> Optional[str]:
    """Returns an error message if input is invalid, else None."""
    if not text or not text.strip():
        return "Empty input is not allowed."
    if len(text) > max_chars:
        return f"Input exceeds maximum length of {max_chars} characters."
    return None
