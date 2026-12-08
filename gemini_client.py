"""Wrapper around the Gemini API call (new google-genai SDK)."""
import os, json
from google import genai
from google.genai import types
from dotenv import load_dotenv
from config import MODEL_NAME

load_dotenv()
client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY"),
    http_options={"api_version": "v1beta"},
)

SYSTEM_PROMPT = """You are a data extraction assistant for a hardware wholesaler.
Given a free-text invoice line, extract structured fields and return ONLY valid JSON.
Fields:
- product_code: string (e.g. "SB-1042")
- product_name: string
- category: one of [Tools, Fasteners, Paint, Plumbing, Electrical, Hardware, Other]
- quantity: integer
- unit_price: float (ZAR)
Return only the JSON object. No explanation. No markdown fences."""


def extract_json(raw: str) -> dict:
    """Grab the first JSON object in the response — handles fences, preamble, trailing text."""
    raw = raw.strip()
    start = raw.find("{")
    end = raw.rfind("}")
    if start == -1 or end == -1 or end < start:
        raise ValueError(f"No JSON object found in response: {raw[:120]!r}")
    return json.loads(raw[start:end + 1])


def classify_invoice(text: str):
    """Call Gemini. Returns (parsed_dict, raw_text). Raises on parse/API failure."""
    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=text,
        config=types.GenerateContentConfig(system_instruction=SYSTEM_PROMPT),
    )
    raw = response.text.strip()
    data = extract_json(raw)
    return data, raw