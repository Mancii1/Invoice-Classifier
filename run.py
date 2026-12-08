"""Entry point. Run: python run.py"""
import os
os.makedirs("output", exist_ok=True)
from workflow import run
run("sample_data/invoices.csv", "output/classified.csv", "output/needs_review.csv")