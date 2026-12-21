from enum import Enum
from pydantic import BaseModel, Field, constr, field_validator
import re
from typing import Optional

# Regex patterns for validation
ORDER_ID_PATTERN = r"^ORD-\d{4}$"
PRODUCT_ID_PATTERN = r"^PRD-\d{3}$"
DRAFT_ID_PATTERN = r"^DRAFT-[A-F0-9]{8}$"

class IssueType(str, Enum):
    DEFECTIVE = "defective"
    WRONG_ITEM = "wrong_item"
    LATE_DELIVERY = "late_delivery"
    OTHER = "other"

class OrderCheckArgs(BaseModel):
    order_id: str = Field(..., pattern=ORDER_ID_PATTERN)

class StockCheckArgs(BaseModel):
    product_id: str = Field(..., pattern=PRODUCT_ID_PATTERN)

class DraftTicketArgs(BaseModel):
    order_id: str = Field(..., pattern=ORDER_ID_PATTERN)
    issue_type: IssueType
    summary: str = Field(..., min_length=5, max_length=200)

    @field_validator("summary")
    @classmethod
    def clean_summary(cls, v: str) -> str:
        # Strip control characters and excess whitespace
        v = "".join(ch for ch in v if ch.isprintable())
        return v.strip()

class ToolResult(BaseModel):
    success: bool
    data: Optional[dict] = None
    error: Optional[str] = None
    status: str # ok, not_found, tool_timeout, validation_error, etc.

class TicketDraft(BaseModel):
    draft_id: str
    order_id: str
    issue_type: IssueType
    summary: str
    status: str = "DRAFT"
    created_at: str
