import streamlit as st
import pandas as pd
import plotly.express as px
from processing.normalizer import normalize_transactions
from processing.summarizer import generate_summary, category_breakdown
from utils.parser_manager import parse_file

st.title("📊 Automated Financial Report Generator (Phase 1)")

uploaded_files = st.file_uploader(
    "Upload Bank/UPI Statements (CSV/XLSX/PDF)", 
    type=["csv", "xlsx", "pdf"], 
    accept_multiple_files=True
)

if uploaded_files:
    all_data = []
    for file in uploaded_files:
        try:
            # --- CSV/XLSX ---
            if file.name.endswith(".csv"):
                df = pd.read_csv(file)
            elif file.name.endswith(".xlsx"):
                df = pd.read_excel(file)
            # --- PDF ---
            else:
                df = parse_file(file)

            # --- Normalize Transactions ---
            df_normalized = normalize_transactions(df)
            all_data.append(df_normalized)

        except Exception as e:
            st.error(f"❌ Error processing {file.name}: {e}")

    # --- Combine All Data ---
    if all_data:
        final_df = pd.concat(all_data, ignore_index=True)

        # --- Summary ---
        st.subheader("📌 Financial Summary")
        summary = generate_summary(final_df)

        col1, col2, col3, col4 = st.columns(4)

        def format_currency(value):
            """Return colored string with thousands separator."""
            formatted = f"₹{value:,.2f}"
            if value < 0:
                return f"<span style='color:red'>{formatted}</span>"
            else:
                return f"<span style='color:green'>{formatted}</span>"

        col1.markdown(f"💰 Income: {format_currency(summary['income'])}", unsafe_allow_html=True)
        col2.markdown(f"📉 Expenses: {format_currency(summary['expenses'])}", unsafe_allow_html=True)
        col3.markdown(f"📊 Savings: {format_currency(summary['savings'])}", unsafe_allow_html=True)
        col4.markdown(f"💹 Savings Rate: {summary['savings_rate']:.2f}%", unsafe_allow_html=True)



        # --- Category Breakdown ---
        st.subheader("📂 Category Breakdown")
        breakdown = category_breakdown(final_df)
        fig = px.pie(breakdown, values=breakdown.values, names=breakdown.index)
        st.plotly_chart(fig)

        # --- Trend Report ---
        st.subheader("📈 Monthly Net Cashflow")
        monthly = final_df.resample("M", on="date")["amount"].sum()
        fig2 = px.line(monthly, x=monthly.index, y=monthly.values)
        st.plotly_chart(fig2)

        # --- Download Processed Report ---
        st.download_button(
            "⬇️ Download Processed Report",
            final_df.to_csv(index=False).encode("utf-8"),
            "processed_report.csv",
            "text/csv"
        )
