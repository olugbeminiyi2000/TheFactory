# AI-Native ERP Builder - Implementation Plan

## Goal
To build an **"ERP Factory"**: A platform where a user describes a business need ("I need to track inventory"), and the system autonomously designs, codes, and deploys a fully functional, integrated ERP module without manual configuration.

## Core Philosophy: "The Blueprint"
AI models forget. To solve this, we introduce **The Blueprint**—a persistent JSON/YAML file that represents the *exact* current state of the user's ERP.
*   The AI never just "writes code."
*   First, it updates the **Blueprint** (The Design Phase).
*   Then, a separate process generates code *from* the Blueprint (The Build Phase).
*   This ensures the "Users" module created today is perfectly compatible with the "Inventory" module created next week.

## User Review Required
> [!IMPORTANT]
> **Tech Stack Decision:** We are standardizing the *Generated* Apps to:
> - **Backend:** Python (FastAPI) - Connects easily with AI logic if needed later.
> - **Frontend:** React (Next.js) - Industry standard, modular components.
> - **Database:** SQLite (Initial MVP) -> easy upgrade to PostgreSQL later.
>
> *Decision needed:* Are you happy with Python/React as the hidden engine for the user's apps? **(APPROVED)**

## Proposed Architecture

### 1. The "Factory" (Our Builder System)
This is the software *we* are building. It manages the workpaces.

#### `spec/blueprint_schema.json`
The strict definition of what an ERP looks like. It tracks:
- **Data Models:** (e.g., `User`, `Product`, `Order`)
- **Relationships:** (`Order.one` -> `User.many`)
- **API Endpoints:** (`GET /products`, `POST /orders`)
- **UI Components:** (Dashboard Widgets, Forms)

#### `src/ai_engine.py` (The Brain)
*   **Problem:** User's PC cannot run local LLMs.
*   **Solution:** We will use the **Hugging Face Inference API** (or Gemini/OpenAI if available).
*   **Mechanism:**
    1.  `read_file(blueprint)`
    2.  Prommpt = "Given this blueprint, create a FastAPI route for..."
    3.  Send to API -> Receive Code String.
    4.  `write_file(code_string)`
    *   *This acts exactly like an "AI Editor" but logically scriptable.*

#### `src/architect.py` (The Designer Agent)
- **Input:** User Prompt ("Add a way to track shipments") + Current Blueprint.
- **Action:** Uses `ai_engine` to smartly modify the Blueprint JSON.
- **Output:** Updated Blueprint.

#### `src/engineer.py` (The Coder Agent - Loop) [IMPLEMENTED - SELF HEALING]
*   **The Problem:** AI often writes massive, unmaintainable single files if not controlled.
*   **The Solution:** The Engineer does not just "write code." It follows a strict **Generation Loop**:
    1.  **Read Blueprint Module:** e.g., "CRM".
    2.  **Generate & Validate:** Generates Models/Schemas/routers.
    3.  **Runtime Integrity Check:** Imports the code. If it crashes (Syntax/Import/Type Error), it recurses to fix itself.
    4.  **Frontend Generation (Dynamic):** Reads `module['pages']` from Blueprint.
        -   Uses `page['route']` to determine `app/.../page.tsx`.
        -   Injects **Full Context** (Schema/Router) so Forms match Backend.
    5.  **Result:** Highly modular, validated code.

### 2. The "Workspace" (The User's Generated App)
Each user gets a dedicated folder (e.g., `workspaces/customer_A/`) containing their custom ERP.

- `database.db` (auto-created SQLite)
- `backend/` (Auto-generated FastAPI)
- `frontend/` (Auto-generated React)
    - `package.json`, `tsconfig.json`, `tailwind.config.ts` (Auto-scaffolded)
    - `app/{module}/{page}/` (Modular Routes)
- `docker-compose.yaml` (For one-click run)

## Automation Strategy
We will use **"Turbo-Workflows"**:
1.  User types: "I need a CRM."
2.  **Architect** updates Blueprint -> adds `Customer` table, `Lead` table.
3.  **Engineer** detects change -> Generates `backend/routers/crm.py`.
4.  **System** auto-restarts the Docker container (if running) to load new code.
