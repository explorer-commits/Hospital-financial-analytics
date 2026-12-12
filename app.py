

import streamlit as st
import pandas as pd
from pathlib import Path

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="CareFinance AI",
    page_icon="🏥",
    layout="wide"
)

# --------------------------------------------------
# CUSTOM DESIGN
# --------------------------------------------------

st.markdown("""
<style>
.stApp {
    background-color: #f3f7fc;
}
[data-testid="stSidebar"] {
    background-color: #10243b;
}
[data-testid="stSidebar"] * {
    color: white !important;
}
.metric-card {
    background: white;
    padding: 20px;
    border-radius: 12px;
    border: 1px solid #dce5f0;
    margin-bottom: 10px;
}
.metric-title {
    color: #64748b;
    font-size: 14px;
}
.metric-value {
    color: #10243b;
    font-size: 25px;
    font-weight: bold;
}
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

DATA_FOLDER = Path("data")

BILLING_FILE = DATA_FOLDER / "hospital_billing.csv"
EXPENSE_FILE = DATA_FOLDER / "hospital_expenses.csv"


def load_data(file_path):
    if file_path.exists():
        try:
            return pd.read_csv(file_path)
        except Exception as error:
            st.error(f"Could not read {file_path.name}: {error}")

    return pd.DataFrame()


billing_data = load_data(BILLING_FILE)
expense_data = load_data(EXPENSE_FILE)


# --------------------------------------------------
# COLUMN DETECTION
# --------------------------------------------------

def find_column(df, possible_names):
    if df.empty:
        return None

    columns = {
        str(col).strip().lower(): col
        for col in df.columns
    }

    for name in possible_names:
        if name.lower() in columns:
            return columns[name.lower()]

    return None


HOSPITAL_NAMES = [
    "Hospital_Name",
    "Hospital Name",
    "hospital_name",
    "Hospital",
    "hospital"
]

BILL_AMOUNT_NAMES = [
    "Bill_Amount", "Bill Amount", "Amount", "Total_Bill"
]

PAID_AMOUNT_NAMES = [
    "Paid_Amount", "Paid Amount", "Amount_Paid"
]

EXPENSE_AMOUNT_NAMES = [
    "Amount", "Expense_Amount", "Expense Amount", "Total_Expense"
]

DEPARTMENT_NAMES = [
    "Department", "Department_Name"
]

PATIENT_NAMES = [
    "Patient_Name", "Patient Name", "Patient"
]


# --------------------------------------------------
# HOSPITAL SEARCH
# --------------------------------------------------

st.sidebar.title("🏥 CareFinance AI")
st.sidebar.caption("Hospital Financial Intelligence")

hospital_column = find_column(
    billing_data, HOSPITAL_NAMES
)

expense_hospital_column = find_column(
    expense_data, HOSPITAL_NAMES
)

hospital_names = set()

if hospital_column:
    hospital_names.update(
        billing_data[hospital_column]
        .dropna().astype(str).str.strip()
    )

if expense_hospital_column:
    hospital_names.update(
        expense_data[expense_hospital_column]
        .dropna().astype(str).str.strip()
    )

hospital_names = sorted(
    name for name in hospital_names if name
)

st.sidebar.subheader("Search Hospital")

if hospital_names:

    search_text = st.sidebar.text_input(
        "Enter hospital name",
        placeholder="Search hospital..."
    )

    matches = [
        name for name in hospital_names
        if search_text.lower() in name.lower()
    ] if search_text else hospital_names

    if matches:
        selected_hospital = st.sidebar.selectbox(
            "Select hospital",
            matches
        )
    else:
        selected_hospital = None
        st.sidebar.warning("No matching hospital found.")

else:
    selected_hospital = None
    st.sidebar.error(
        "Add a Hospital_Name column to your CSV files "
        "to enable hospital-wise search."
    )


# --------------------------------------------------
# FILTER DATA
# --------------------------------------------------

if selected_hospital:

    if hospital_column:
        billing = billing_data[
            billing_data[hospital_column]
            .fillna("").astype(str).str.strip().str.lower()
            == selected_hospital.lower()
        ].copy()
    else:
        billing = pd.DataFrame()

    if expense_hospital_column:
        expenses = expense_data[
            expense_data[expense_hospital_column]
            .fillna("").astype(str).str.strip().str.lower()
            == selected_hospital.lower()
        ].copy()
    else:
        expenses = pd.DataFrame()

else:
    billing = pd.DataFrame()
    expenses = pd.DataFrame()


# --------------------------------------------------
# FINANCIAL CALCULATIONS
# --------------------------------------------------

bill_column = find_column(billing, BILL_AMOUNT_NAMES)
paid_column = find_column(billing, PAID_AMOUNT_NAMES)
expense_column = find_column(expenses, EXPENSE_AMOUNT_NAMES)

total_billing = (
    pd.to_numeric(billing[bill_column], errors="coerce").fillna(0).sum()
    if bill_column else 0
)

revenue = (
    pd.to_numeric(billing[paid_column], errors="coerce").fillna(0).sum()
    if paid_column else 0
)

if not paid_column and bill_column:
    revenue = 0

pending = max(total_billing - revenue, 0)

total_expenses = (
    pd.to_numeric(expenses[expense_column], errors="coerce").fillna(0).sum()
    if expense_column else 0
)

cash_balance = revenue - total_expenses

total_bills = len(billing)


# --------------------------------------------------
# METRIC CARD
# --------------------------------------------------

def metric_card(title, value):
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-title">{title}</div>
            <div class="metric-value">{value}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


# --------------------------------------------------
# NAVIGATION
# --------------------------------------------------

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Analytics",
        "Billing Management",
        "Expense Management",
        "AI Financial Advisor",
        "Hospital Intelligence",
        "Reports"
    ]
)


# --------------------------------------------------
# CHECK HOSPITAL SELECTION
# --------------------------------------------------

st.title("CareFinance AI")

if not selected_hospital:
    st.info(
        "Search and select a hospital from the sidebar "
        "to view its financial information."
    )
    st.stop()

st.caption(f"Currently viewing: {selected_hospital}")


# --------------------------------------------------
# DASHBOARD
# --------------------------------------------------

if page == "Dashboard":

    st.header("Hospital Financial Dashboard")

    c1, c2, c3 = st.columns(3)

    with c1:
        metric_card("Total Billing", f"₹{total_billing:,.2f}")

    with c2:
        metric_card("Revenue Collected", f"₹{revenue:,.2f}")

    with c3:
        metric_card("Pending Payments", f"₹{pending:,.2f}")

    c4, c5, c6 = st.columns(3)

    with c4:
        metric_card("Total Expenses", f"₹{total_expenses:,.2f}")

    with c5:
        metric_card("Estimated Cash Balance", f"₹{cash_balance:,.2f}")

    with c6:
        metric_card("Total Bills", str(total_bills))

    st.subheader("Financial Summary")

    chart_data = pd.DataFrame({
        "Category": ["Revenue", "Expenses", "Pending"],
        "Amount": [revenue, total_expenses, pending]
    })

    st.bar_chart(
        chart_data.set_index("Category")
    )

    st.caption(
        "Estimated cash balance = collected payments "
        "minus recorded expenses. It is not accounting profit."
    )


# --------------------------------------------------
# ANALYTICS
# --------------------------------------------------

elif page == "Analytics":

    st.header("Hospital Analytics")

    st.subheader("Revenue and Expenses")

    chart_data = pd.DataFrame({
        "Category": ["Revenue", "Expenses"],
        "Amount": [revenue, total_expenses]
    })

    st.bar_chart(chart_data.set_index("Category"))

    department_column = find_column(
        expenses, DEPARTMENT_NAMES
    )

    if department_column and expense_column:

        st.subheader("Department-wise Expenses")

        department_data = expenses.copy()

        department_data[expense_column] = pd.to_numeric(
            department_data[expense_column],
            errors="coerce"
        ).fillna(0)

        department_summary = department_data.groupby(
            department_column
        )[expense_column].sum()

        st.bar_chart(department_summary)

    st.subheader("Billing Records")
    st.dataframe(billing, use_container_width=True)


# --------------------------------------------------
# BILLING MANAGEMENT
# --------------------------------------------------

elif page == "Billing Management":

    st.header("Billing Management")

    st.metric("Total Billing", f"₹{total_billing:,.2f}")
    st.metric("Revenue Collected", f"₹{revenue:,.2f}")
    st.metric("Pending Payments", f"₹{pending:,.2f}")

    st.subheader("Patient Billing Records")

    patient_column = find_column(
        billing, PATIENT_NAMES
    )

    if patient_column:
        search_patient = st.text_input("Search patient")

        if search_patient:
            billing = billing[
                billing[patient_column]
                .astype(str).str.contains(
                    search_patient,
                    case=False,
                    na=False
                )
            ]

    st.dataframe(billing, use_container_width=True)


# --------------------------------------------------
# EXPENSE MANAGEMENT
# --------------------------------------------------

elif page == "Expense Management":

    st.header("Expense Management")

    st.metric("Total Hospital Expenses", f"₹{total_expenses:,.2f}")

    department_column = find_column(
        expenses, DEPARTMENT_NAMES
    )

    if department_column and expense_column:

        expense_copy = expenses.copy()

        expense_copy[expense_column] = pd.to_numeric(
            expense_copy[expense_column],
            errors="coerce"
        ).fillna(0)

        department_summary = expense_copy.groupby(
            department_column
        )[expense_column].sum()

        st.subheader("Department-wise Spending")
        st.bar_chart(department_summary)

    st.subheader("Expense Records")
    st.dataframe(expenses, use_container_width=True)


# --------------------------------------------------
# AI FINANCIAL ADVISOR
# --------------------------------------------------

elif page == "AI Financial Advisor":

    st.header("AI Financial Advisor")

    st.subheader("Financial Overview")

    if revenue > total_expenses:
        st.success(
            "Recorded collections are higher than recorded expenses."
        )
    elif revenue < total_expenses:
        st.warning(
            "Recorded expenses are higher than collected revenue."
        )
    else:
        st.info(
            "Recorded collections and expenses are equal."
        )

    st.subheader("Financial Suggestions")

    if pending > 0:
        st.write(
            f"• Follow up on pending payments of ₹{pending:,.2f}."
        )

    if total_expenses > 0:
        st.write(
            "• Review department-wise expenses to identify "
            "possible cost-saving opportunities."
        )

    if revenue == 0:
        st.write(
            "• Add paid-payment information to your billing "
            "records to calculate collected revenue."
        )

    if total_billing == 0:
        st.info("No billing records are available for this hospital.")

    st.caption(
        "These are rule-based financial observations, "
        "not predictions or professional financial advice."
    )


# --------------------------------------------------
# HOSPITAL INTELLIGENCE
# --------------------------------------------------

elif page == "Hospital Intelligence":

    st.header("Hospital Intelligence")

    st.write(
        f"Financial records available in your project "
        f"for {selected_hospital}."
    )

    st.subheader("Financial Information")

    st.write(f"Total Billing: ₹{total_billing:,.2f}")
    st.write(f"Revenue Collected: ₹{revenue:,.2f}")
    st.write(f"Pending Payments: ₹{pending:,.2f}")
    st.write(f"Total Expenses: ₹{total_expenses:,.2f}")
    st.write(f"Estimated Cash Balance: ₹{cash_balance:,.2f}")

    st.subheader("Available Billing Data")
    st.dataframe(billing, use_container_width=True)

    st.subheader("Available Expense Data")
    st.dataframe(expenses, use_container_width=True)

    st.info(
        "These figures come from your uploaded CSV records. "
        "They are not independently verified public financial data."
    )


# --------------------------------------------------
# REPORTS
# --------------------------------------------------

elif page == "Reports":

    st.header("Hospital Financial Reports")

    st.subheader(selected_hospital)

    report = pd.DataFrame({
        "Financial Metric": [
            "Total Billing",
            "Revenue Collected",
            "Pending Payments",
            "Total Expenses",
            "Estimated Cash Balance",
            "Total Bills"
        ],
        "Value": [
            total_billing,
            revenue,
            pending,
            total_expenses,
            cash_balance,
            total_bills
        ]
    })

    st.dataframe(report, use_container_width=True)

    csv_report = report.to_csv(index=False).encode("utf-8")

    st.download_button(
        "Download Financial Report (CSV)",
        data=csv_report,
        file_name=f"{selected_hospital}_financial_report.csv",
        mime="text/csv"
    )

    billing_csv = billing.to_csv(index=False).encode("utf-8")

    st.download_button(
        "Download Billing Records",
        data=billing_csv,
        file_name=f"{selected_hospital}_billing.csv",
        mime="text/csv"
    )

    expenses_csv = expenses.to_csv(index=False).encode("utf-8")

    st.download_button(
        "Download Expense Records",
        data=expenses_csv,
        file_name=f"{selected_hospital}_expenses.csv",
        mime="text/csv"
    )

