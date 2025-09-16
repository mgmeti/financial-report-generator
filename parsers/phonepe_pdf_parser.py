import streamlit as st
import pdfplumber
import pandas as pd
from datetime import datetime
from dateutil import parser
import re
from .base_parser import BaseParser

class PhonePePDFParser(BaseParser):

    def can_handle(self, file_name: str, file_type: str) -> bool:
        return file_type == "pdf" and "phonepe" in file_name.lower()

    def parse_transaction(self, line):
        """Parse a single line transaction"""
        line = line.strip()
        MONTHS = "(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec|" \
                 "January|February|March|April|May|June|July|August|September|October|November|December)"

        # --- Date ---
        date_match = re.match(rf"{MONTHS}\s+\d{{1,2}},\s+\d{{4}}", line)
        date_obj = None
        if date_match:
            date_str = date_match.group()
            try:
                date_obj = parser.parse(date_str)
            except ValueError:
                date_obj = parser.parse(date_str)

        # --- Type ---
        type_match = re.search(r"(DEBIT|CREDIT|Debit|Credit)", line)
        txn_type = type_match.group(1) if type_match else None

        # --- Amount ---
        amount_match = re.search(r"(?:₹|INR)\s*([\d,\.]+)", line)
        amount = float(amount_match.group(1).replace(",", "")) if amount_match else None
        if txn_type and txn_type.upper() == "DEBIT"  and amount:
            amount = -amount

        # --- Description ---
        desc = line
        if date_match:
            desc = desc.replace(date_match.group(), "")
        if type_match:
            desc = desc.replace(type_match.group(), "")
        if amount_match:
            desc = desc.replace(amount_match.group(0), "")
        desc = desc.strip()

        return {
            "date": date_obj,
            "description": desc,
            "type": txn_type,
            "amount": amount
        }

    def parse(self, file_path: str) -> pd.DataFrame:
        all_rows = []

        with pdfplumber.open(file_path) as pdf:
            st.write(f"Number of pages: {len(pdf.pages)}")

            for page_num, page in enumerate(pdf.pages, start=1):
                text = page.extract_text()
                if not text:
                    continue

                lines = text.split("\n")
                # --- Look for header line ---
                start_processing = False
                for line in lines:
                    if "Date Transaction Details Type Amount" in line:
                        start_processing = True
                        continue  # skip the header itself

                    if not start_processing:
                        continue  # skip lines before header

                    line = line.strip()
                    if not line:
                        continue

                    # Parse only the first line of each transaction
                    if re.match(r"^(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)", line):
                        parsed = self.parse_transaction(line)
                        all_rows.append(parsed)
                    # else: ignore other lines (Transaction ID, UTR, Paid by, etc.)

        if all_rows:
            return pd.DataFrame(all_rows)
        else:
            return pd.DataFrame(columns=["date", "description", "type", "amount"])
