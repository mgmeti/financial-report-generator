import tempfile, os
import pandas as pd
from parsers import ALL_PARSERS

def parse_file(uploaded_file) -> pd.DataFrame:
    file_name = uploaded_file.name
    file_type = file_name.split(".")[-1].lower()

    # Save upload to temp file (needed for pdfplumber/openpyxl)
    with tempfile.NamedTemporaryFile(delete=False, suffix=f".{file_type}") as tmp:
        tmp.write(uploaded_file.read())
        tmp_path = tmp.name

    try:
        for parser in ALL_PARSERS:
            if parser.can_handle(file_name, file_type):
                return parser.parse(tmp_path)  # delegate to correct parser
        raise ValueError(f"No parser available for {file_name}")
    finally:
        os.remove(tmp_path)
