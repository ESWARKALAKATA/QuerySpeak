# QuerySpeak (NL2SQL FastAPI with SQLite + Ollama)

Convert natural language to safe SQLite queries using Ollama (phi3:3.8b), execute them, and return results.

## Prerequisites

1) **Install and run Ollama**:
   - Ensure Ollama is installed on your system. You can download it from [Ollama's official website](https://ollama.ai/).
   - Pull the required model:
     ```bash
     ollama pull phi3:3.8b
     ```
     Ollama exposes an OpenAI-compatible API at `http://localhost:11434/v1` by default.

2) **Clone the repository**:
   ```bash
   git clone https://github.com/ESWARKALAKATA/QuerySpeak.git
   cd QuerySpeak
   ```

3) **Create and activate a virtual environment**:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\activate
   ```

4) **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

## Quick start

1) **Run the API**:
   ```powershell
   uvicorn app.main:app --reload --log-level debug
   ```

2) **Test the API with `curl`**:
   ```bash
   curl -X POST http://127.0.0.1:8000/api/query \
     -H "Content-Type: application/json" \
     -d "{\"question\":\"Get total number of Orders for each Customer\"}"
   ```
   You’ll get JSON with the generated SQL, columns, and rows.

3) **Access the FastAPI documentation**:
   Open your browser and navigate to [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs) to explore the API interactively.

4) **Test the UI**:
   - Open the `index.html` file by double-clicking it in your file explorer.
   - Use the UI to list tables, ask questions, and view results.

## Supported Tables

The application supports querying two tables:
1. **SalesData**: Contains sales-related data such as customer details, product information, and order details.
2. **WorkshopData**: Contains workshop-related data such as customer vehicle details, service types, mechanics, and costs.

## Sample Queries

### **SalesData Queries**
- "List all customer names in the South America region."
- "Find the total number of customers in each region."
- "Search for customers with a credit limit greater than 3000."
- "Get the email addresses of all customers in Texas."
- "Find all customers whose status is 'Shipped'."

### **WorkshopData Queries**
- "List all customers who have visited the workshop."
- "Find the total number of customers who are first-time visitors."
- "Search for customers who have requested towing services."
- "Get the phone numbers of all customers who visited the VIP section."
- "Find all customers who have insurance cover."
- "List all service types performed in the workshop."
- "Find the most common service type requested by customers."
- "Get the total number of completed services."
- "Find the average service cost for all services."
- "List all services that were marked as 'Urgent'."
- "Find the total service cost for all completed services."
- "List all services where the payment mode was 'POS'."
- "Find the average parts cost for all services."
- "Search for services where a discount was given."
- "Get the total labor cost for all services."
- "Find the top 5 most expensive services performed in the workshop."
- "Get the total number of services performed for each vehicle type."
- "Find the average wait time for services in the workshop."
- "List all services where spare parts were unavailable."
- "Find the total service cost for each customer."

## Architecture

- API: [app/main.py](app/main.py), router [src/interfaces/api/routers/query_router.py](src/interfaces/api/routers/query_router.py)
- Application service: [src/application/services/query_service.py](src/application/services/query_service.py)
- LLM client and prompt: [src/infrastructure/llm/openai_client.py](src/infrastructure/llm/openai_client.py), [src/infrastructure/llm/prompt.py](src/infrastructure/llm/prompt.py)
- DB and schema introspection: [src/infrastructure/db/sqlite.py](src/infrastructure/db/sqlite.py), [src/infrastructure/db/schema_introspector.py](src/infrastructure/db/schema_introspector.py)
- Config: [src/common/settings.py](src/common/settings.py)

On startup, we create/seed SQLite tables: `SalesData` and `WorkshopData`.

## Configuration

- `OLLAMA_BASE_URL` (default: `http://localhost:11434/v1`)
- `OLLAMA_MODEL` (default: `phi3:3.8b`)

Set via environment or `.env`.

## Safety

- Only `SELECT` is allowed (WITH ... SELECT supported).
- Forbidden keywords blocked (`INSERT`, `UPDATE`, `DELETE`, `CREATE`, `ALTER`, `DROP`, etc.).
- Single-statement only.
- `LIMIT` enforced with a hard cap.
