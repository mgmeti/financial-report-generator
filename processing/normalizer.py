import pandas as pd
import re
import streamlit as st

CATEGORY_RULES = {
    "Food": ["zomato", "swiggy", "dominos", "kitchen", "restaurant", "cafe"],
    "Travel": ["uber", "ola", "irctc", "air", "bus", "train", "redbus"],
    "Shopping": ["amazon", "flipkart", "myntra", "store", "supermart"],
    "Bills": ["electricity", "gas", "phone", "dth", "water", "bills"],
    "Income": ["salary", "credited", "refund", "payout"],
}

def categorize(description: str) -> str:
    """Return category based on description keywords."""
    desc = str(description).lower()
    for category, keywords in CATEGORY_RULES.items():
        if any(re.search(k, desc) for k in keywords):
            return category
    return "Other"

def normalize_transactions(df: pd.DataFrame) -> pd.DataFrame:
    """Normalize a transactions DataFrame."""
    # Standardize column names
    df.columns = [c.lower().strip() for c in df.columns]

    # Compute 'amount'
    if "credit" in df.columns and "debit" in df.columns:
        df["amount"] = df["credit"].fillna(0).astype(float) - df["debit"].fillna(0).astype(float)
    elif "amount" in df.columns:
        df["amount"] = df["amount"].astype(float)
    else:
        raise ValueError("File must contain 'Amount' or 'Credit/Debit' columns")
    
    # Parse 'date'
    if "date" in df.columns:
        df["date"] = pd.to_datetime(df["date"], errors="coerce")

    # Categorize
    if "description" in df.columns:
        df["category"] = df["description"].apply(categorize)
    else:
        df["category"] = "Other"

    # Ensure 'balance' column exists
    if "balance" not in df.columns:
        df["balance"] = None

    # Return only relevant columns
    return df[["date", "description", "amount", "category", "balance"]]
