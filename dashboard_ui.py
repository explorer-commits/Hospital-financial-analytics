
import streamlit as st
import pandas as pd
import plotly.express as px


# ---------------- PAGE DESIGN ----------------

def apply_dashboard_style():
    st.markdown("""
    <style>
    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 2rem;
    }

    [data-testid="stMetric"] {
        background: #17243A;
        padding: 20px;
        border-radius: 12px;
        border: 1px solid #293B56;
    }

    [data-testid="stMetricLabel"] {
        color: #B8C7DC;
    }

    [data-testid="stMetricValue"] {
        color: #FFFFFF;
    }

    h1, h2, h3 {
        color: #EAF2FF;
    }
    </style>
    """, unsafe_allow_html=True)


# ---------------- COLUMN DETECTION ----------------

def find_column(df, candidates):
    lookup = {
        str(col).lower().replace(" ", "").replace("_", ""): col
        for col in df.columns
    }

    for candidate in candidates:
        key = candidate.lower().replace(" ", "").replace("_", "")
        if key in lookup:
            return lookup[key]

    return None


def money(value):
    return f"₹{value:,.2f}"


# ---------------- MAIN DASHBOARD ----------------

def render_dashboard(billing, expenses):

    apply_dashboard_style()

    billing = billing.copy()
    expenses = expenses.copy()

    st.title("CareFinance AI")
    st.caption("Hospital Financial Intelligence & Analytics")
    st.divider()

    # Detect billing columns
    bill_col = find_column(
        billing, ["Bill_Amount", "Amount", "Total_Bill"]
    )

    paid_col = find_column(
        billing, ["Paid_Amount", "Paid", "Amount_Paid"]
    )

    date_col = find_column(
        billing, ["Date", "Bill_Date", "Payment_Date"]
    )

    dept_col = find_column(
        billing, ["Department", "Dept"]
    )

    status_col = find_column(
        billing, ["Status", "Payment_Status"]
    )

    # Detect expense columns
    expense_col = find_column(
        expenses, ["Amount", "Expense_Amount", "Total_Expense"]
    )

    expense_date_col = find_column(
        expenses, ["Date", "Expense_Date"]
    )

    expense_dept_col = find_column(
        expenses, ["Department", "Dept"]
    )

    if bill_col is None or expense_col is None:
        st.error(
            "Required amount columns were not found. "
            "Please check your CSV column names."
        )
        st.write("Billing columns:", list(billing.columns))
        st.write("Expense columns:", list(expenses.columns))
        return

    billing[bill_col] = pd.to_numeric(
        billing[bill_col], errors="coerce"
    ).fillna(0)

    expenses[expense_col] = pd.to_numeric(
        expenses[expense_col], errors="coerce"
    ).fillna(0)

    if paid_col:
        billing[paid_col] = pd.to_numeric(
            billing[paid_col], errors="coerce"
        ).fillna(0)
        paid = billing[paid_col]
    else:
        paid = pd.Series(0, index=billing.index)

    billing["_Paid"] = paid
    billing["_Pending"] = (
        billing[bill_col] - billing["_Paid"]
    ).clip(lower=0)

    # ---------------- DATE FILTER ----------------

    st.subheader("Financial Overview")

    if date_col:
        billing[date_col] = pd.to_datetime(
            billing[date_col], errors="coerce"
        )

        valid_dates = billing[date_col].dropna()

        if not valid_dates.empty:
            start, end = st.date_input(
                "Select financial reporting period",
                value=(
                    valid_dates.min().date(),
                    valid_dates.max().date()
                )
            )

            billing = billing[
                billing[date_col].dt.date.between(start, end)
            ]

            if expense_date_col:
                expenses[expense_date_col] = pd.to_datetime(
                    expenses[expense_date_col],
                    errors="coerce"
                )

                expenses = expenses[
                    expenses[expense_date_col].dt.date.between(
                        start, end
                    )
                ]

    # ---------------- KPI CARDS ----------------

    total_bills = billing[bill_col].sum()
    total_paid = billing["_Paid"].sum()
    pending = billing["_Pending"].sum()
    total_expenses = expenses[expense_col].sum()
    net_balance = total_paid - total_expenses

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Billing", money(total_bills))
    c2.metric("Collected Revenue", money(total_paid))
    c3.metric("Pending Payments", money(pending))
    c4.metric("Total Expenses", money(total_expenses))

    c5, c6 = st.columns(2)

    c5.metric("Net Cash Balance", money(net_balance))
    c6.metric("Total Bills", f"{len(billing):,}")

    st.divider()

    # ---------------- REVENUE TREND ----------------

    st.subheader("Revenue & Expense Analysis")

    if date_col and expense_date_col:
        revenue = billing.dropna(subset=[date_col]).copy()
        expense_data = expenses.dropna(
            subset=[expense_date_col]
        ).copy()

        revenue["Month"] = (
            revenue[date_col].dt.to_period("M").astype(str)
        )

        expense_data["Month"] = (
            expense_data[expense_date_col]
            .dt.to_period("M").astype(str)
        )

        rev_monthly = revenue.groupby("Month")[
            "_Paid"
        ].sum().rename("Revenue")

        exp_monthly = expense_data.groupby("Month")[
            expense_col
        ].sum().rename("Expenses")

        monthly = pd.concat(
            [rev_monthly, exp_monthly], axis=1
        ).fillna(0).reset_index()

        monthly = monthly.sort_values("Month")

        fig = px.line(
            monthly,
            x="Month",
            y=["Revenue", "Expenses"],
            markers=True,
            title="Monthly Revenue vs Expenses",
            template="plotly_dark"
        )

        fig.update_layout(
            hovermode="x unified",
            legend_title="Financial Category"
        )

        st.plotly_chart(fig, use_container_width=True)

    # ---------------- DEPARTMENT ANALYSIS ----------------

    st.subheader("Department Performance")

    if dept_col:
        department_data = billing.groupby(
            dept_col
        )["_Paid"].sum().reset_index()

        department_data.columns = [
            "Department", "Revenue"
        ]

        fig = px.bar(
            department_data,
            x="Department",
            y="Revenue",
            color="Revenue",
            title="Revenue by Department",
            template="plotly_dark",
            text_auto=".2s"
        )

        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Department column is not available.")

    # ---------------- PAYMENT ANALYSIS ----------------

    st.subheader("Payment Status")

    if status_col:
        payment_data = billing[
            status_col
        ].fillna("Unknown").astype(str).value_counts()

        fig = px.pie(
            values=payment_data.values,
            names=payment_data.index,
            hole=0.55,
            title="Bill Payment Distribution",
            template="plotly_dark"
        )

        st.plotly_chart(fig, use_container_width=True)
    else:
        payment_data = pd.DataFrame({
            "Payment": ["Paid", "Pending"],
            "Amount": [total_paid, pending]
        })

        fig = px.pie(
            payment_data,
            values="Amount",
            names="Payment",
            hole=0.55,
            title="Paid vs Pending Amount",
            template="plotly_dark"
        )

        st.plotly_chart(fig, use_container_width=True)

    # ---------------- EXPENSE ANALYSIS ----------------

    st.subheader("Hospital Expense Breakdown")

    if expense_dept_col:
        expense_department = expenses.groupby(
            expense_dept_col
        )[expense_col].sum().reset_index()

        expense_department.columns = [
            "Department", "Expenses"
        ]

        fig = px.bar(
            expense_department,
            x="Department",
            y="Expenses",
            title="Department-wise Expenses",
            template="plotly_dark",
            color="Expenses"
        )

        st.plotly_chart(fig, use_container_width=True)

    # ---------------- RECENT BILLING ----------------

    st.subheader("Billing Records")

    display_columns = [
        col for col in [
            find_column(billing, ["Bill_ID", "BillID"]),
            find_column(billing, ["Patient_Name", "Patient"]),
            dept_col,
            bill_col,
            paid_col,
            status_col,
            date_col
        ] if col is not None
    ]

    if display_columns:
        st.dataframe(
            billing[display_columns],
            use_container_width=True,
            hide_index=True
        )

    # ---------------- EXPORT REPORT ----------------

    st.subheader("Download Financial Report")

    report = billing.copy()

    csv_data = report.to_csv(index=False).encode("utf-8")

    st.download_button(
        "Download Billing Report",
        data=csv_data,
        file_name="carefinance_billing_report.csv",
        mime="text/csv",
        use_container_width=True
    )
