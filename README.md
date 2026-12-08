# Invoice-Classifier

**AI-Assisted Invoice Data Extraction & Validation Pipeline**

An AI-assisted data extraction workflow that transforms unstructured invoice descriptions into structured, validated business data using Google's Gemini API and Python.

The system extracts product information from free-text invoice descriptions, validates every AI-generated response against predefined data rules, retries invalid responses with corrective feedback, and routes unresolved records for human review.

**Core principle: Every AI-generated output is validated before it touches business data.**

---

## 1. Project Overview

Businesses frequently receive invoice descriptions in inconsistent, unstructured formats. Manually extracting product information from these descriptions can be time-consuming and introduces opportunities for human error.

This project demonstrates how an AI-powered extraction pipeline can automate this process while maintaining data quality and traceability.

Using the Gemini API, the system extracts structured information from invoice descriptions and applies multiple validation checks before accepting the results.

### Example

**Input:**
```text
Box of 200 M8 bolts from BOLTCo ref BC-M8-200 at R450 per box
```

**Expected structured output:**
```json
{
  "product_code": "BC-M8-200",
  "product_name": "M8 bolts",
  "category": "Fasteners",
  "quantity": 200,
  "unit_price": 450.00
}
```

The extracted information is only accepted if it passes all validation checks.

---

## 2. Key Features

- **AI-powered extraction:** Uses Google's Gemini API to extract structured product information from free-text invoice descriptions.
- **JSON parsing:** Converts the model's response into a Python dictionary for further processing.
- **Schema validation:** Checks that all required fields are present.
- **Allowed-value validation:** Ensures product categories belong to a predefined list.
- **Type validation:** Checks that quantities and prices contain valid numeric values.
- **Range validation:** Ensures quantities and prices are positive.
- **Automatic retry mechanism:** Retries failed responses up to three times, providing the model with specific validation errors.
- **Human-in-the-loop processing:** Routes records that remain invalid to a separate review file.
- **Audit logging:** Records processing attempts, validation results, errors and model responses.
- **Secure API configuration:** Loads API credentials from environment variables rather than hardcoding secrets.

---

## 3. System Architecture

The pipeline follows a structured extraction and validation workflow.

```text
       Invoice CSV
            |
            v
    Read Invoice Records
            |
            v
       Gemini API
            |
            v
     Extract JSON Response
            |
            v
       JSON Parsing
            |
            v
    Data Validation Checks
            |
       +----+----+
       |         |
     PASS       FAIL
       |         |
       v         v
  Save Valid   Retry with
    Record     Error Feedback
       |         |
       |     Retry Limit?
       |         |
       |     +---+---+
       |     |       |
       |   Retry   Exhausted
       |     |       |
       |     v       v
       |   Gemini  Human Review
       |             |
       +------+------+
              |
              v
       Output CSV Files
              |
              v
          Audit Log
```

---

## 4. Validation Strategy

Every Gemini response passes through a validation layer before being accepted.

| Validation | Description |
|---|---|
| JSON parsing | Confirms the response contains parseable JSON. |
| Schema validation | Checks that all required fields exist. |
| Allowed values | Ensures categories match predefined values. |
| Type validation | Checks that quantity is an integer and unit price is numeric. |
| Range validation | Rejects zero or negative quantities and prices. |

### Allowed product categories

- Tools
- Fasteners
- Paint
- Plumbing
- Electrical
- Hardware
- Other

### Retry mechanism

When a response fails validation, the system captures the specific error and sends it back to Gemini as part of the next prompt.

For example:

```text
Your previous response failed validation:
quantity must be a positive integer.

Return valid JSON that corrects this error.
```

This allows the model to correct its previous response rather than repeating the same extraction without feedback.

The system allows a maximum of three attempts per invoice record.

Records that still fail validation are routed to `needs_review.csv` instead of being silently discarded or accepted.

---

## 5. Audit Logging

An audit log is maintained throughout execution.

It captures:

- Invoice record ID
- Processing attempt number
- Validation status
- Error messages
- A sample of the raw Gemini response
- Failed processing attempts

This provides traceability and makes it easier to investigate extraction failures and understand why a record was rejected.

---

## 6. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application and workflow orchestration |
| Google Gemini API | AI-powered information extraction |
| Google Gen AI SDK | Communication with the Gemini API |
| Pandas | Potential future extension for larger data processing workflows |
| CSV | Input and output data storage |
| python-dotenv | Environment variable and API key management |
| Logging | Audit trail and error tracking |
| Git & GitHub | Version control and project management |

---

## 7. Project Structure

```text
Invoice-Classifier/
│
├── sample_data/
│   └── invoices.csv
│
├── output/
│   ├── classified.csv
│   └── needs_review.csv
│
├── .venv/
│
├── .env
├── .env.example
├── .gitignore
│
├── requirements.txt
├── config.py
├── gemini_client.py
├── validators.py
├── workflow.py
└── run.py
```

### Main components

| File | Responsibility |
|---|---|
| `config.py` | Defines model configuration, allowed categories and retry limits. |
| `gemini_client.py` | Handles communication with Gemini and JSON extraction. |
| `validators.py` | Implements data validation rules. |
| `workflow.py` | Orchestrates extraction, validation, retries and output generation. |
| `run.py` | Application entry point. |
| `sample_data/invoices.csv` | Contains sample invoice descriptions. |

---

## 8. Installation & Setup

### Prerequisites

- Python 3.10+
- Google AI Studio API key
- Git

### Step 1: Clone the repository

```bash
git clone <repository-url>
cd Invoice-Classifier
```

### Step 2: Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

**Command Prompt:**
```bash
.venv\Scripts\activate
```

**PowerShell:**
```powershell
.venv\Scripts\Activate.ps1
```

### Step 3: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure API credentials

Create a `.env` file in the project root.

Add your Gemini API key:

```env
GEMINI_API_KEY=your_actual_api_key
```

You can obtain an API key from [Google AI Studio](https://aistudio.google.com/).

Never commit your `.env` file or expose your API key publicly.

### Step 5: Run the application

```bash
python run.py
```

---

## 9. Output

The application generates three main outputs.

**1. `classified.csv`**

Contains invoice records that successfully passed validation.

**2. `needs_review.csv`**

Contains records that could not pass validation after the maximum retry attempts, together with their failure reasons.

**3. `audit.log`**

Contains the processing history and validation outcomes.

### Example terminal output

```text
Processing 15 rows (up to 3 retries each)...

row  1: PASS
row  2: PASS
row  3: PASS
row  4: PASS
row  5: PASS
row  6: PASS
row  7: FAIL - [validation error]
...

Processed 15 rows: [X] passed, [X] need review.

Output: output/classified.csv
Needs review: output/needs_review.csv
Audit log: audit.log
```

*The figures above are illustrative. Actual results depend on the Gemini model response and validation outcomes.*

---

## 10. Engineering Considerations

The project demonstrates several important principles for integrating generative AI into business workflows:

- **Separation of concerns:** API communication, validation and workflow orchestration are handled independently.
- **Data quality:** AI-generated information is not automatically trusted.
- **Error handling:** Invalid responses trigger targeted retries.
- **Traceability:** Processing attempts and failures are recorded.
- **Human oversight:** Unresolvable records are separated for manual review.
- **Configuration management:** Model configuration and API credentials are kept outside the core processing logic.

---

## 11. Potential Improvements

Future development could include:

- Pydantic-based schema validation.
- Native JSON response mode and structured output enforcement.
- Exponential backoff and API rate-limit handling.
- Integration with PostgreSQL or SQL Server.
- Batch processing and asynchronous API requests.
- Automated data quality reporting.
- Dashboard integration using Power BI.
- Persistent audit storage and monitoring.
- Human review interface for failed records.

---

## 12. Project Objective

This project explores how generative AI can be integrated into practical business data workflows without compromising data quality.

Rather than treating an AI model as a source of guaranteed structured information, the system introduces a validation and error-handling layer between AI-generated responses and downstream business data.

**The objective is to demonstrate a reliable, auditable and extensible approach to AI-assisted data extraction.**
