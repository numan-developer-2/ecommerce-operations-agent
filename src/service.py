import json
import os
import time
import uuid
from datetime import datetime
from typing import List, Optional, Dict
from src.config import DATA_DIR, TICKETS_PATH
from src.schemas import TicketDraft, IssueType

class MockService:
    def __init__(self):
        self.products_path = os.path.join(DATA_DIR, "products.json")
        self.orders_path = os.path.join(DATA_DIR, "orders.json")
        self.drafts: Dict[str, TicketDraft] = {}
        
    def _load_json(self, path: str) -> List[dict]:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)

    def check_order(self, order_id: str) -> Optional[dict]:
        # Timeout simulation
        if order_id == "ORD-9999":
            time.sleep(5) # Greater than TOOL_TIMEOUT_S (3.0)
            
        orders = self._load_json(self.orders_path)
        for order in orders:
            if order["order_id"] == order_id:
                return order
        return None

    def check_stock(self, product_id: str) -> Optional[dict]:
        products = self._load_json(self.products_path)
        for product in products:
            if product["product_id"] == product_id:
                return product
        return None

    def draft_ticket(self, order_id: str, issue_type: IssueType, summary: str) -> TicketDraft:
        draft_id = f"DRAFT-{uuid.uuid4().hex[:8].upper()}"
        draft = TicketDraft(
            draft_id=draft_id,
            order_id=order_id,
            issue_type=issue_type,
            summary=summary,
            created_at=datetime.now().isoformat()
        )
        self.drafts[draft_id] = draft
        return draft

    def confirm_ticket(self, draft_id: str, confirmation_text: str) -> bool:
        """This function is NOT exposed to the model."""
        if confirmation_text != f"CONFIRM {draft_id}":
            return False
            
        draft = self.drafts.get(draft_id)
        if not draft or draft.status != "DRAFT":
            return False
            
        # Save to file
        tickets = []
        if os.path.exists(TICKETS_PATH):
            with open(TICKETS_PATH, "r", encoding="utf-8") as f:
                tickets = json.load(f)
                
        draft.status = "SAVED"
        tickets.append(draft.model_dump())
        
        with open(TICKETS_PATH, "w", encoding="utf-8") as f:
            json.dump(tickets, f, indent=2)
            
        return True
