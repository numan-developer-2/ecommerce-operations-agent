# E-commerce Operations Agent 🤖📦

[![CI](https://github.com/numan-developer-2/ecommerce-operations-agent/actions/workflows/ci.yml/badge.svg)](https://github.com/numan-developer-2/ecommerce-operations-agent/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/release/python-3110/)
[![Status: 100% Completed](https://img.shields.io/badge/Status-100%25%20Completed-brightgreen.svg)]()

A high-integrity, controlled tool-using assistant designed for e-commerce operations. Built with **Google Gemini (Function Calling)**, this agent demonstrates a secure, human-in-the-loop approach to AI-driven automation.

---

## 🚀 Overview

The **E-commerce Operations Agent** is a production-ready demonstration of a restricted AI assistant. It provides three essential tools to support customer operations while maintaining a strict security boundary through multi-layer validation and a mandatory human-approval gate for state-changing actions.

### Core Capabilities
*   **Order Tracking**: Real-time status checks for customer orders.
*   **Stock Monitoring**: Precise inventory and pricing lookups.
*   **Support Ticketing**: Guided draft creation for order issues with manual confirmation.

---

## 🛡️ Safety & Security Model

This agent is built on a "Trust but Verify" architecture:

1.  **Fixed Tool Registry**: The LLM is only exposed to a strict allowlist of tools. Any attempt to invoke external or unauthorized functions is blocked and logged as a violation.
2.  **Multi-Layer Validation**:
    *   **Input Validation**: Rejects empty or oversized inputs before any LLM call.
    *   **Argument Validation**: Uses Pydantic schemas and strict Regex (e.g., `ORD-\d{4}`) to validate tool arguments.
3.  **Bounded Execution**: A hard limit of **2 tool calls per request** prevents recursive loops and minimizes API costs.
4.  **Human-in-the-Loop (HITL)**: State-changing actions like saving a support ticket **require** a manual confirmation code (`CONFIRM <draft_id>`) that is outside the model's control.
5.  **Auditability**: Every event—success, rejection, or violation—is recorded in a structured [audit_log.jsonl](file:///d:/ForwardDeployEnginerSkill/Task3/outputs/audit_log.jsonl).

---

## 🏗️ Architecture

```mermaid
graph TD
    User([User]) --> InputVal[Input Validation]
    InputVal --> LLM[Gemini LLM]
    LLM -- chooses tool --> ArgVal[Argument Validation]
    ArgVal --> Dispatcher[Allowlist Dispatcher]
    Dispatcher -- max 2 calls --> MockService[Mock Service]
    MockService --> Template[Template Answer Builder]
    Template --> User
    
    subgraph Human Gate
        Confirm[Human CONFIRM] --> SavedTickets[(Saved Tickets)]
    end
```

---

## 🛠️ Tech Stack

*   **LLM**: Google Gemini 2.0 Flash (via `google-genai` SDK)
*   **Validation**: Pydantic v2
*   **Environment**: Python 3.11+
*   **Testing**: Pytest with Async support
*   **Logging**: Loguru & Standard Logging

---

## ⚙️ Setup & Installation

### Prerequisites
*   Python 3.11 or higher
*   Google Gemini API Key ([Get one here](https://aistudio.google.com/app/apikey))

### Steps
1.  **Clone the repository**:
    ```bash
    git clone https://github.com/numan-developer-2/ecommerce-operations-agent.git
    cd ecommerce-operations-agent
    ```

2.  **Create and activate virtual environment**:
    ```bash
    python -m venv .venv
    # Windows
    .venv\Scripts\activate
    # Mac/Linux
    source .venv/bin/activate
    ```

3.  **Install dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

4.  **Configure Environment**:
    ```bash
    cp .env.example .env
    # Edit .env and add your GEMINI_API_KEY
    ```

---

## 📊 Verification & Results

### 1. Offline Safety Evaluation (20/20 Passed)
Verified using a deterministic `FakeClient` to simulate malicious model behavior:
*   ✅ Unknown tool rejection
*   ✅ Malformed ID rejection
*   ✅ Multi-tool limit enforcement (max 2)
*   ✅ Prompt injection mitigation
*   ✅ Timeout handling

### 2. Automated Test Suite
Run the full test suite with:
```bash
python -m pytest
```

### 3. Interactive Demo
Experience the human-approval flow:
```bash
python src/cli.py
```

---

## 📝 Disclaimer
This project uses **fictional data**. No real orders, payments, refunds, or inventory are managed. It is intended strictly for demonstration and educational purposes.

---

## 🤝 Credits & Acknowledgments
*   Google Cloud for the Gemini API.
*   The Pydantic team for robust data validation.
*   Forward-Deployed Engineering principles for the agent design.
