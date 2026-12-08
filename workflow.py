"""Pipeline: read CSV -> call Gemini -> validate -> retry -> write output + needs-review + audit log."""
import csv, logging
from gemini_client import classify_invoice
from validators import validate
from config import MAX_RETRIES

logging.basicConfig(filename="audit.log", level=logging.INFO,
                    format="%(asctime)s | %(levelname)s | %(message)s")


def process_row(row_id: str, text: str):
    """Call Gemini, validate, retry feeding the error back. Returns dict or None."""
    last_error = None
    for attempt in range(1, MAX_RETRIES + 1):
        prompt = text if attempt == 1 else (
            f"{text}\n\nYour previous response failed validation: {last_error}. "
            f"Return valid JSON that corrects this, with no markdown.")
        try:
            data, raw = classify_invoice(prompt)
            passed, error = validate(data)
            logging.info(f"row={row_id} attempt={attempt} passed={passed} "
                         f"error={error} raw={raw[:120]!r}")
            if passed:
                return data
            last_error = error
        except Exception as e:
            last_error = f"{type(e).__name__}: {e}"
            logging.info(f"row={row_id} attempt={attempt} passed=False error={last_error}")
    logging.warning(f"row={row_id} FAILED after {MAX_RETRIES} attempts: {last_error}")
    return None


def run(inp: str, out: str, failed: str):
    with open(inp, newline="") as f:
        rows = list(csv.DictReader(f))

    ok, bad = [], []
    for r in rows:
        res = process_row(r["id"], r["description"])
        if res:
            res["source_id"] = r["id"]
            ok.append(res)
        else:
            bad.append({"source_id": r["id"], "description": r["description"],
                        "reason": "validation failed after retries"})

    fields = ["source_id", "product_code", "product_name", "category", "quantity", "unit_price"]
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader(); w.writerows(ok)
    with open(failed, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["source_id", "description", "reason"])
        w.writeheader(); w.writerows(bad)

    print(f"Processed {len(rows)} rows: {len(ok)} passed validation, {len(bad)} need review.")
    print(f"Output: {out}  |  Needs review: {failed}  |  Audit log: audit.log")