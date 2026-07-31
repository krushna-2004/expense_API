# Personal Expense Tracker API

A small REST API for tracking personal expenses, built with **FastAPI**.

Expenses are stored in memory and mirrored to a local JSON file (`data.json`) so data survives a server restart. No database is required.

## Requirements

* Python 3.10+
* pip

## Installation

### 1. Clone the repository

```bash
git clone <your-repository-url>
cd expense-api
```

### 2. Create a virtual environment

#### Windows PowerShell

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

#### Windows Command Prompt

```cmd
python -m venv venv
venv\Scripts\activate
```

#### Linux / macOS

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

## Run the Server

From the repository root, with the virtual environment activated:

```bash
uvicorn src.app:app --reload
```

The API will be available at:

```text
http://127.0.0.1:8000
```

### Swagger UI

FastAPI automatically provides interactive API documentation at:

```text
http://127.0.0.1:8000/docs
```

### ReDoc

Alternative API documentation is available at:

```text
http://127.0.0.1:8000/redoc
```

## Data Persistence

Expenses are stored in memory and mirrored to:

```text
data.json
```

The data survives server restarts.

To start with a clean dataset, delete:

```text
data.json
```

You can also specify a different data file using the `EXPENSES_DATA_FILE` environment variable.

### Windows PowerShell

```powershell
$env:EXPENSES_DATA_FILE="my_expenses.json"
```

### Linux / macOS

```bash
export EXPENSES_DATA_FILE="my_expenses.json"
```

## API Reference

### 1. Add an Expense

**POST**

```text
/expenses
```

#### Request

```json
{
  "title": "Groceries",
  "amount": 42.50,
  "category": "Food",
  "date": "2026-01-15"
}
```

#### Response

**201 Created**

```json
{
  "id": "9a886bf0-cb66-433f-9def-bf7928e7908b",
  "title": "Groceries",
  "amount": 42.5,
  "category": "Food",
  "date": "2026-01-15"
}
```

#### Validation

* `amount` must be a positive number
* `title` cannot be blank
* `category` cannot be blank
* `date` must be a valid `YYYY-MM-DD` date
* Invalid input returns `422 Unprocessable Entity`

---

### 2. Get All Expenses

**GET**

```text
/expenses
```

Returns all stored expenses.

#### Example

```http
GET /expenses
```

You can filter expenses by category using the optional `category` query parameter.

```http
GET /expenses?category=Food
```

Category filtering is **case-insensitive**.

---

### 3. Calculate Total Expenses

**GET**

```text
/expenses/total
```

Returns the total amount of all expenses.

#### Example Response

```json
{
  "total": 1242.5,
  "category": null,
  "count": 2
}
```

You can calculate the total for a specific category:

```http
GET /expenses/total?category=Food
```

#### Example Response

```json
{
  "total": 42.5,
  "category": "Food",
  "count": 1
}
```

---

### 4. Get Totals by Category

**GET**

```text
/expenses/total/by-category
```

Returns the total amount for every category.

#### Example

```json
{
  "Food": 42.5,
  "Housing": 1200.0
}
```

---

### 5. Delete an Expense

**DELETE**

```text
/expenses/{expense_id}
```

#### Example

```http
DELETE /expenses/9a886bf0-cb66-433f-9def-bf7928e7908b
```

#### Response

```json
{
  "deleted": true,
  "id": "9a886bf0-cb66-433f-9def-bf7928e7908b"
}
```

If the expense ID does not exist:

```text
404 Not Found
```

## Running Tests

The project uses **Pytest** and FastAPI's `TestClient`.

Run all tests with:

```bash
pytest tests/ -v
```

Tests use a temporary isolated data file for each test, so running the test suite does not modify your actual `data.json`.

## Example Workflow

Start the server:

```bash
uvicorn src.app:app --reload
```

Add an expense:

```http
POST /expenses
```

```json
{
  "title": "Lunch",
  "amount": 250,
  "category": "Food",
  "date": "2026-01-15"
}
```

View expenses:

```http
GET /expenses
```

Filter by category:

```http
GET /expenses?category=Food
```

Calculate total:

```http
GET /expenses/total
```

View category totals:

```http
GET /expenses/total/by-category
```

Delete an expense:

```http
DELETE /expenses/{expense_id}
```



## Technologies Used

* **Python**
* **FastAPI**
* **Pydantic**
* **Uvicorn**
* **Pytest**
* **JSON**
* **REST API**

