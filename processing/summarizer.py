
def generate_summary(df):
    total_income = df[df["amount"] > 0]["amount"].sum()
    total_expense = abs(df[df["amount"] < 0]["amount"].sum())
    net_savings = total_income - total_expense
    savings_rate = (net_savings / total_income * 100) if total_income else 0

    return {
        "income": round(total_income, 2),
        "expenses": round(total_expense, 2),
        "savings": round(net_savings, 2),
        "savings_rate": round(savings_rate, 2)
    }

def category_breakdown(df):
    return df.groupby("category")["amount"].sum().sort_values(ascending=False)
