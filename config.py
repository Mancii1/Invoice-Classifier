"""Configuration: schema, allowed values, retry settings."""

ALLOWED_CATEGORIES = ["Tools", "Fasteners", "Paint", "Plumbing",
                      "Electrical", "Hardware", "Other"]
REQUIRED_FIELDS = ["product_code", "product_name", "category",
                   "quantity", "unit_price"]
MAX_RETRIES = 3
MODEL_NAME = "gemini-2.5-flash"