
import streamlit as st
import pandas as pd
import plotly.express as px


def find_column(df, possible_names):
    """Find a column using possible column names."""
    for name in possible_names:
        for col in df.columns:
            if col.lower().strip() == name.lower():
                return col
    return None


def prepare_data(df):
    """Clean a copy of the dataframe."""
    df = df.copy()
    df.columns = df.columns.str.strip()
    return df


def render_analytics(billing_df, expenses_df):

    st.header("📊 Hospital Financial Analytics")
    st.write("Explore hospital revenue, expenses and billing performance.")

    billing = prepare_data(billing_df)
    expenses = prepare_data(expenses_df)

    # Find billing columns
    bill_amount = find_column(
        billing, ["Bill_Amount", "Amount", "Total_Bill"]
    )
    paid_amount = find_column(
        billing, ["Paid_Amount", "Amount_Paid"]
    )
    department = find_column(
        billing, ["Department", "Dept"]
    )
    bill_date = find_column(
        billing, ["Date", "Bill_Date"]
    )
    status = find_column(
        billing, ["Status", "Payment_Status"]
    )

    # Find expense columns
    expense_amount = find_column(
        expenses, ["Expense_Amount", "Amount", "Expense", "Cost"]
    )
    expense_date = find_column(
        expenses, ["Date", "Expense_Date"]
    )
    expense_category = find_column(
        expenses, ["Category", "Expense_Category", "Department"]
    )

    # Convert numeric columns
    if bill_amount:
        billing[bill_amount] = pd.to_numeric(
            billing[bill_amount], errors="coerce"
        ).fillna(0)

    if paid_amount:
        billing[paid_amount] = pd.to_numeric(
            billing[paid_amount], errors="coerce"
        ).fillna(0)

    if expense_amount:
        expenses[expense_amount] = pd.to_numeric(
            expenses[expense_amount], errors="coerce"
        ).fillna(0)

    # Calculate financial totals
    total_revenue = (
        billing[bill_amount].sum() if bill_amount else 0
    )

    total_collected = (
        billing[paid_amount].sum() if paid_amount else 0
    )

    total_pending = max(total_revenue - total_collected, 0)

    total_expenses = (
        expenses[expense_amount].sum()
        if expense_amount else 0
    )

    estimated_balance = total_collected - total_expenses

    # KPI cards
    st.subheader("Financial Overview")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Revenue", f"₹{total_revenue:,.0f}")
    c2.metric("Amount Collected", f"₹{total_collected:,.0f}")
    c3.metric("Pending Bills", f"₹{total_pending:,.0f}")
    c4.metric("Total Expenses", f"₹{total_expenses:,.0f}")

    st.metric(
        "Estimated Cash Balance",
        f"₹{estimated_balance:,.0f}"
    )

    st.caption(
        "Estimated cash balance = collected payments − recorded expenses. "
        "This is not necessarily accounting profit."
    )

    st.divider()

    # Monthly revenue vs expenses
    st.subheader("Monthly Revenue vs Expenses")

    if bill_date and bill_amount and expense_date and expense_amount:

        billing[bill_date] = pd.to_datetime(
            billing[bill_date], errors="coerce"
        )

        expenses[expense_date] = pd.to_datetime(
            expenses[expense_date], errors="coerce"
        )

        revenue_monthly = (
            billing.dropna(subset=[bill_date])
            .assign(Month=lambda x: x[bill_date].dt.to_period("M").astype(str))
            .groupby("Month")[bill_amount]
            .sum()
            .rename("Revenue")
        )

        expense_monthly = (
            expenses.dropna(subset=[expense_date])
            .assign(Month=lambda x: x[expense_date].dt.to_period("M").astype(str))
            .groupby("Month")[expense_amount]
            .sum()
            .rename("Expenses")
        )

        monthly = pd.concat(
            [revenue_monthly, expense_monthly], axis=1
        ).fillna(0).reset_index()

        if not monthly.empty:
            fig = px.line(
                monthly,
                x="Month",
                y=["Revenue", "Expenses"],
                markers=True,
                title="Monthly Financial Performance"
            )

            st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Monthly comparison needs date and amount columns in both CSV files.")

    st.divider()

    # Department-wise revenue
    st.subheader("Department-wise Revenue")

    if department and bill_amount:
        dept_data = (
            billing.groupby(department)[bill_amount]
            .sum()
            .reset_index()
            .sort_values(by=bill_amount, ascending=False)
        )

        fig = px.bar(
            dept_data,
            x=department,
            y=bill_amount,
            color=department,
            title="Revenue by Department",
            labels={bill_amount: "Revenue (₹)"}
        )

        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Department analysis requires Department and Bill_Amount columns.")

    st.divider()

    # Expense category analysis
    st.subheader("Expense Distribution")

    if expense_category and expense_amount:
        category_data = (
            expenses.groupby(expense_category)[expense_amount]
            .sum()
            .reset_index()
        )

        fig = px.pie(
            category_data,
            names=expense_category,
            values=expense_amount,
            hole=0.45,
            title="Hospital Expense Breakdown"
        )

        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Expense distribution requires a category and amount column.")

    st.divider()

    # Billing status analysis
    st.subheader("Billing Status")

    if status:
        status_data = billing[status].value_counts().reset_index()
        status_data.columns = ["Status", "Number of Bills"]

        fig = px.pie(
            status_data,
            names="Status",
            values="Number of Bills",
            hole=0.45,
            title="Paid and Pending Bills"
        )

        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Billing status chart requires a Status column.")
