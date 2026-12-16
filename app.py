
import streamlit as st
import pandas as pd
import sqlite3
from datetime import date

# Page settings
st.set_page_config(
    page_title="My Expense Tracker",
    page_icon="💰",
    layout="wide"
)

# Database connection
conn = sqlite3.connect(
    "student_expenses.db",
    check_same_thread=False
)

cursor = conn.cursor()

# Create expense table
cursor.execute("""
CREATE TABLE IF NOT EXISTS expenses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    expense_date TEXT,
    item TEXT,
    category TEXT,
    amount REAL
)
""")

conn.commit()

# Expense categories
categories = [
    "Food",
    "Travel",
    "Dress",
    "Groceries",
    "Mobile Recharge",
    "Education",
    "Others"
]

# App title
st.title("💰 My Expense Tracker")
st.caption("Track your daily expenses and monthly spending habits.")

st.divider()

# --------------------------------
# ADD NEW EXPENSE
# --------------------------------

st.sidebar.header("➕ Add New Expense")

with st.sidebar.form("expense_form"):

    expense_date = st.date_input(
        "Expense Date",
        date.today()
    )

    item = st.text_input(
        "Item / Description",
        placeholder="Example: Juice, Lunch, Bus ticket"
    )

    category = st.selectbox(
        "Select Category",
        categories
    )

    amount = st.number_input(
        "Price (₹)",
        min_value=0.0,
        step=1.0
    )

    submitted = st.form_submit_button(
        "Add Expense"
    )

    if submitted:

        if item.strip() and amount > 0:

            cursor.execute("""
            INSERT INTO expenses
            (expense_date, item, category, amount)
            VALUES (?, ?, ?, ?)
            """, (
                expense_date.isoformat(),
                item.strip(),
                category,
                amount
            ))

            conn.commit()

            st.success("Expense added successfully!")

        else:
            st.error("Please enter item name and valid amount.")

# --------------------------------
# SELECT MONTH
# --------------------------------

st.subheader("📅 Monthly Expense Report")

selected_date = st.date_input(
    "Select a month",
    date.today(),
    key="month_select"
)

selected_month = selected_date.strftime("%Y-%m")

# --------------------------------
# GET MONTHLY EXPENSES
# --------------------------------

df = pd.read_sql_query(
    """
    SELECT * FROM expenses
    WHERE expense_date LIKE ?
    ORDER BY expense_date DESC
    """,
    conn,
    params=(selected_month + "%",)
)

# --------------------------------
# DASHBOARD
# --------------------------------

st.divider()
st.header("📊 Monthly Dashboard")

if df.empty:

    st.info("No expenses recorded for this month yet.")

else:

    total_spent = df["amount"].sum()

    summary = df.groupby(
        "category"
    )["amount"].sum().reset_index()

    summary["Percentage"] = (
        summary["amount"] / total_spent
    ) * 100

    summary = summary.sort_values(
        "amount",
        ascending=False
    )

    highest = summary.iloc[0]

    # Dashboard metrics
    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Expenditure",
        f"₹{total_spent:,.2f}"
    )

    col2.metric(
        "Total Transactions",
        len(df)
    )

    col3.metric(
        "Highest Spending",
        highest["category"]
    )

    st.divider()

    # --------------------------------
    # CATEGORY-WISE ANALYSIS
    # --------------------------------

    st.subheader("📂 Category-wise Expenditure")

    summary["Percentage"] = (
        summary["Percentage"].round(2)
    )

    display_summary = summary.rename(
        columns={
            "category": "Category",
            "amount": "Amount (₹)",
            "Percentage": "Percentage (%)"
        }
    )

    st.dataframe(
        display_summary,
        use_container_width=True,
        hide_index=True
    )

    # --------------------------------
    # BAR CHART
    # --------------------------------

    st.subheader("📊 Where Does Your Money Go?")

    st.bar_chart(
        summary.set_index("category")["amount"]
    )

    # --------------------------------
    # PERCENTAGE CHART
    # --------------------------------

    st.subheader("📈 Spending Percentage")

    st.bar_chart(
        summary.set_index("category")["Percentage"]
    )

    # --------------------------------
    # HIGHEST SPENDING CATEGORY
    # --------------------------------

    st.divider()

    st.subheader("🏆 Highest Spending Category")

    st.write(
        f"You spent the most on **{highest['category']}**."
    )

    st.write(
        f"Amount spent: ₹{highest['amount']:,.2f}"
    )

    st.write(
        f"Percentage of total expenditure: "
        f"{highest['Percentage']:.2f}%"
    )

    # --------------------------------
    # INDIVIDUAL EXPENSE HISTORY
    # --------------------------------

    st.divider()

    st.subheader("📝 Individual Expense History")

    st.dataframe(
        df[[
            "expense_date",
            "item",
            "category",
            "amount"
        ]].rename(
            columns={
                "expense_date": "Date",
                "item": "Item",
                "category": "Category",
                "amount": "Amount (₹)"
            }
        ),
        use_container_width=True,
        hide_index=True
    )

    # --------------------------------
    # DOWNLOAD REPORT
    # --------------------------------

    st.divider()

    csv = df.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        label="⬇️ Download Monthly Report",
        data=csv,
        file_name=f"expense_report_{selected_month}.csv",
        mime="text/csv"
    )

# --------------------------------
# CLOSE DATABASE
# --------------------------------

conn.close()
