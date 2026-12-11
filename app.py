
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path
from datetime import date, timedelta
from io import BytesIO

# =====================================================
# CAREFINANCE-AI | HOSPITAL FINANCIAL MANAGEMENT SYSTEM
# =====================================================

st.set_page_config(
    page_title="CareFinance-AI",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# -------------------- PATHS --------------------

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"

DATA_DIR.mkdir(exist_ok=True)

BILLING_FILE = DATA_DIR / "hospital_billing.csv"
EXPENSE_FILE = DATA_DIR / "hospital_expenses.csv"


# -------------------- PROFESSIONAL UI --------------------

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.block-container {
    padding-top: 1.5rem;
    padding-bottom: 2rem;
    max-width: 1500px;
}

[data-testid="stMetric"] {
    background: #17243A;
    border: 1px solid #293B56;
    padding: 20px;
    border-radius: 14px;
}

[data-testid="stMetricLabel"] {
    color: #AFC0D8;
}

[data-testid="stMetricValue"] {
    color: #FFFFFF;
    font-weight: 700;
}

.stButton button {
    border-radius: 9px;
    font-weight: 600;
}

div[data-testid="stForm"] {
    border: 1px solid #34445B;
    padding: 20px;
    border-radius: 12px;
}

[data-testid="stSidebar"] {
    background-color: #111D30;
}

.small-note {
    color: #91A4BE;
    font-size: 13px;
}
</style>
""", unsafe_allow_html=True)


# -------------------- SAMPLE DATA --------------------

def create_sample_data():

    if not BILLING_FILE.exists():

        billing = pd.DataFrame({
            "Bill_ID": ["B001", "B002", "B003", "B004", "B005"],
            "Patient_Name": [
                "Patient A", "Patient B", "Patient C",
                "Patient D", "Patient E"
            ],
            "Department": [
                "Cardiology", "Neurology", "Orthopedics",
                "General Medicine", "Cardiology"
            ],
            "Date": [
                "2026-12-01", "2026-12-03", "2026-12-04",
                "2026-12-05", "2026-12-08"
            ],
            "Bill_Amount": [25000, 18000, 12000, 8000, 30000],
            "Paid_Amount": [25000, 10000, 5000, 8000, 15000]
        })

        billing.to_csv(BILLING_FILE, index=False)

    if not EXPENSE_FILE.exists():

        expenses = pd.DataFrame({
            "Expense_ID": ["E001", "E002", "E003", "E004", "E005"],
            "Date": [
                "2026-12-01", "2026-12-02", "2026-12-04",
                "2026-12-06", "2026-12-08"
            ],
            "Department": [
                "Cardiology", "Laboratory", "Neurology",
                "Administration", "Orthopedics"
            ],
            "Category": [
                "Equipment", "Supplies", "Medicines",
                "Salary", "Maintenance"
            ],
            "Description": [
                "Medical equipment", "Lab materials",
                "Medicine purchase", "Staff salary",
                "Equipment maintenance"
            ],
            "Amount": [10000, 5000, 7000, 20000, 3000]
        })

        expenses.to_csv(EXPENSE_FILE, index=False)


# -------------------- LOAD DATA --------------------

create_sample_data()


def load_data():

    billing = pd.read_csv(BILLING_FILE)
    expenses = pd.read_csv(EXPENSE_FILE)

    billing["Date"] = pd.to_datetime(
        billing["Date"], errors="coerce"
    )

    expenses["Date"] = pd.to_datetime(
        expenses["Date"], errors="coerce"
    )

    for col in ["Bill_Amount", "Paid_Amount"]:
        billing[col] = pd.to_numeric(
            billing[col], errors="coerce"
        ).fillna(0)

    expenses["Amount"] = pd.to_numeric(
        expenses["Amount"], errors="coerce"
    ).fillna(0)

    billing["Pending_Amount"] = (
        billing["Bill_Amount"] - billing["Paid_Amount"]
    ).clip(lower=0)

    billing["Status"] = billing["Pending_Amount"].apply(
        lambda x: "Paid" if x == 0 else "Pending"
    )

    return billing, expenses


def save_data(billing, expenses):

    billing.drop(
        columns=["Pending_Amount", "Status"],
        errors="ignore"
    ).to_csv(BILLING_FILE, index=False)

    expenses.to_csv(EXPENSE_FILE, index=False)


# -------------------- LOAD CURRENT DATA --------------------

billing_df, expenses_df = load_data()


# -------------------- SIDEBAR --------------------

st.sidebar.title("🏥 CareFinance AI")
st.sidebar.caption("Hospital Financial Intelligence")

st.sidebar.divider()

page = st.sidebar.radio(
    "NAVIGATION",
    [
        "Dashboard",
        "Analytics",
        "Billing Management",
        "Expense Management",
        "AI Financial Advisor",
        "Reports"
    ]
)

st.sidebar.divider()

st.sidebar.caption("Hospital Finance Management")
st.sidebar.caption("Version 1.0")


# -------------------- COMMON FUNCTIONS --------------------

def money(value):
    return f"₹{value:,.2f}"


def filter_by_date(df, date_column="Date"):

    if df.empty or df[date_column].dropna().empty:
        return df.copy()

    min_date = df[date_column].min().date()
    max_date = df[date_column].max().date()

    selected = st.date_input(
        "Select date range",
        value=(min_date, max_date),
        key="date_filter"
    )

    if not isinstance(selected, (tuple, list)) or len(selected) != 2:
        return df.copy()

    start_date, end_date = selected

    return df[
        df[date_column].dt.date.between(
            start_date, end_date
        )
    ].copy()


def create_excel(billing, expenses):

    output = BytesIO()

    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        billing.to_excel(
            writer, sheet_name="Billing", index=False
        )

        expenses.to_excel(
            writer, sheet_name="Expenses", index=False
        )

    return output.getvalue()


# =====================================================
# PAGE 1: DASHBOARD
# =====================================================

if page == "Dashboard":

    st.title("Hospital Financial Dashboard")

    st.caption(
        "Monitor revenue, expenses and hospital financial performance."
    )

    filtered_billing = filter_by_date(billing_df)
    filtered_expenses = expenses_df.copy()

    if not filtered_billing.empty:
        start = filtered_billing["Date"].min()
        end = filtered_billing["Date"].max()

        filtered_expenses = filtered_expenses[
            filtered_expenses["Date"].between(start, end)
        ]

    total_billing = filtered_billing["Bill_Amount"].sum()
    total_revenue = filtered_billing["Paid_Amount"].sum()
    total_pending = filtered_billing["Pending_Amount"].sum()
    total_expenses = filtered_expenses["Amount"].sum()

    cash_balance = total_revenue - total_expenses

    st.subheader("Financial Overview")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Billing", money(total_billing))
    c2.metric("Revenue Collected", money(total_revenue))
    c3.metric("Pending Payments", money(total_pending))
    c4.metric("Total Expenses", money(total_expenses))

    c1, c2 = st.columns(2)

    c1.metric("Estimated Cash Balance", money(cash_balance))
    c2.metric("Total Bills", len(filtered_billing))

    st.caption(
        "Estimated cash balance = collected payments minus recorded expenses. "
        "It is not the same as accounting profit."
    )

    st.divider()

    st.subheader("Monthly Financial Performance")

    revenue_monthly = (
        filtered_billing.dropna(subset=["Date"])
        .assign(Month=lambda x: x["Date"].dt.to_period("M").astype(str))
        .groupby("Month")["Paid_Amount"]
        .sum()
        .rename("Revenue")
    )

    expenses_monthly = (
        filtered_expenses.dropna(subset=["Date"])
        .assign(Month=lambda x: x["Date"].dt.to_period("M").astype(str))
        .groupby("Month")["Amount"]
        .sum()
        .rename("Expenses")
    )

    monthly_data = pd.concat(
        [revenue_monthly, expenses_monthly], axis=1
    ).fillna(0).reset_index()

    if not monthly_data.empty:

        fig = px.line(
            monthly_data,
            x="Month",
            y=["Revenue", "Expenses"],
            markers=True,
            template="plotly_dark",
            title="Revenue vs Expenses"
        )

        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Recent Billing Records")

    st.dataframe(
        filtered_billing.sort_values(
            "Date", ascending=False
        ).head(10),
        use_container_width=True,
        hide_index=True
    )


# =====================================================
# PAGE 2: ANALYTICS
# =====================================================

elif page == "Analytics":

    st.title("Financial Analytics")
    st.caption("Explore hospital financial performance.")

    col1, col2 = st.columns(2)

    with col1:

        st.subheader("Department-wise Revenue")

        department_data = (
            billing_df.groupby("Department")["Paid_Amount"]
            .sum()
            .reset_index()
        )

        fig = px.bar(
            department_data,
            x="Department",
            y="Paid_Amount",
            color="Department",
            template="plotly_dark",
            title="Revenue by Department"
        )

        st.plotly_chart(fig, use_container_width=True)

    with col2:

        st.subheader("Expense Distribution")

        category_data = (
            expenses_df.groupby("Category")["Amount"]
            .sum()
            .reset_index()
        )

        fig = px.pie(
            category_data,
            names="Category",
            values="Amount",
            hole=0.5,
            template="plotly_dark",
            title="Expenses by Category"
        )

        st.plotly_chart(fig, use_container_width=True)

    st.divider()

    st.subheader("Payment Analysis")

    payment_data = pd.DataFrame({
        "Payment Status": ["Paid", "Pending"],
        "Amount": [
            billing_df["Paid_Amount"].sum(),
            billing_df["Pending_Amount"].sum()
        ]
    })

    fig = px.pie(
        payment_data,
        names="Payment Status",
        values="Amount",
        hole=0.5,
        template="plotly_dark",
        title="Paid vs Pending Amount"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Department-wise Expenses")

    expense_dept = (
        expenses_df.groupby("Department")["Amount"]
        .sum()
        .reset_index()
    )

    fig = px.bar(
        expense_dept,
        x="Department",
        y="Amount",
        color="Department",
        template="plotly_dark",
        title="Department Expenses"
    )

    st.plotly_chart(fig, use_container_width=True)


# =====================================================
# PAGE 3: BILLING MANAGEMENT
# =====================================================

elif page == "Billing Management":

    st.title("Patient Billing Management")

    st.subheader("Add New Patient Bill")

    with st.form("billing_form", clear_on_submit=True):

        patient = st.text_input("Patient Name")

        department = st.selectbox(
            "Department",
            [
                "Cardiology",
                "Neurology",
                "Orthopedics",
                "General Medicine",
                "Pediatrics",
                "Laboratory",
                "Other"
            ]
        )

        bill_date = st.date_input(
            "Billing Date", value=date.today()
        )

        amount = st.number_input(
            "Bill Amount (₹)", min_value=0.0, step=500.0
        )

        paid = st.number_input(
            "Paid Amount (₹)", min_value=0.0, step=500.0
        )

        submitted = st.form_submit_button(
            "Add Patient Bill", use_container_width=True
        )

        if submitted:

            if not patient.strip():
                st.error("Please enter the patient name.")

            elif amount <= 0:
                st.error("Bill amount must be greater than zero.")

            elif paid > amount:
                st.error("Paid amount cannot exceed bill amount.")

            else:

                new_bill = pd.DataFrame([{
                    "Bill_ID": f"B{int(pd.Timestamp.now().timestamp())}",
                    "Patient_Name": patient.strip(),
                    "Department": department,
                    "Date": pd.Timestamp(bill_date),
                    "Bill_Amount": amount,
                    "Paid_Amount": paid
                }])

                billing_df = pd.concat(
                    [billing_df, new_bill], ignore_index=True
                )

                save_data(billing_df, expenses_df)

                st.success("Patient bill added successfully!")
                st.rerun()

    st.divider()

    st.subheader("Update Patient Payment")

    if not billing_df.empty:

        selected_bill = st.selectbox(
            "Select Bill ID",
            billing_df["Bill_ID"].astype(str).tolist()
        )

        selected_record = billing_df[
            billing_df["Bill_ID"].astype(str) == selected_bill
        ].iloc[0]

        with st.form("payment_form"):

            st.write(
                f"Patient: {selected_record['Patient_Name']}"
            )

            new_paid = st.number_input(
                "Updated Total Paid Amount (₹)",
                min_value=0.0,
                max_value=float(selected_record["Bill_Amount"]),
                value=float(selected_record["Paid_Amount"])
            )

            update = st.form_submit_button(
                "Update Payment", use_container_width=True
            )

            if update:

                billing_df.loc[
                    billing_df["Bill_ID"].astype(str) == selected_bill,
                    "Paid_Amount"
                ] = new_paid

                save_data(billing_df, expenses_df)

                st.success("Payment updated successfully!")
                st.rerun()

    st.divider()

    st.subheader("Search Billing Records")

    search = st.text_input(
        "Search by patient name or bill ID"
    )

    display_billing = billing_df.copy()

    if search:
        display_billing = display_billing[
            display_billing["Patient_Name"].str.contains(
                search, case=False, na=False
            )
            |
            display_billing["Bill_ID"].astype(str).str.contains(
                search, case=False, na=False
            )
        ]

    st.dataframe(
        display_billing,
        use_container_width=True,
        hide_index=True
    )

    if not display_billing.empty:

        delete_id = st.selectbox(
            "Select a bill to delete",
            ["None"] + display_billing["Bill_ID"].astype(str).tolist()
        )

        if delete_id != "None":

            if st.button("Delete Selected Bill", type="secondary"):

                billing_df = billing_df[
                    billing_df["Bill_ID"].astype(str) != delete_id
                ]

                save_data(billing_df, expenses_df)

                st.success("Bill deleted.")
                st.rerun()


# =====================================================
# PAGE 4: EXPENSE MANAGEMENT
# =====================================================

elif page == "Expense Management":

    st.title("Hospital Expense Management")

    st.subheader("Add New Expense")

    with st.form("expense_form", clear_on_submit=True):

        department = st.selectbox(
            "Department",
            [
                "Cardiology",
                "Neurology",
                "Orthopedics",
                "Administration",
                "Laboratory",
                "General Medicine",
                "Other"
            ]
        )

        category = st.selectbox(
            "Expense Category",
            [
                "Equipment",
                "Medicines",
                "Salary",
                "Maintenance",
                "Supplies",
                "Utilities",
                "Other"
            ]
        )

        description = st.text_input("Expense Description")

        expense_date = st.date_input(
            "Expense Date", value=date.today()
        )

        amount = st.number_input(
            "Expense Amount (₹)",
            min_value=0.0,
            step=500.0
        )

        submitted = st.form_submit_button(
            "Add Expense", use_container_width=True
        )

        if submitted:

            if amount <= 0:
                st.error("Enter an expense amount greater than zero.")

            else:

                new_expense = pd.DataFrame([{
                    "Expense_ID": f"E{int(pd.Timestamp.now().timestamp())}",
                    "Date": pd.Timestamp(expense_date),
                    "Department": department,
                    "Category": category,
                    "Description": description,
                    "Amount": amount
                }])

                expenses_df = pd.concat(
                    [expenses_df, new_expense],
                    ignore_index=True
                )

                save_data(billing_df, expenses_df)

                st.success("Expense added successfully!")
                st.rerun()

    st.divider()

    st.subheader("Expense Records")

    st.dataframe(
        expenses_df.sort_values(
            "Date", ascending=False
        ),
        use_container_width=True,
        hide_index=True
    )

    if not expenses_df.empty:

        expense_id = st.selectbox(
            "Select Expense to delete",
            ["None"] + expenses_df["Expense_ID"].astype(str).tolist()
        )

        if expense_id != "None":

            if st.button("Delete Selected Expense"):

                expenses_df = expenses_df[
                    expenses_df["Expense_ID"].astype(str) != expense_id
                ]

                save_data(billing_df, expenses_df)

                st.success("Expense deleted.")
                st.rerun()


# =====================================================
# PAGE 5: AI FINANCIAL ADVISOR
# =====================================================

elif page == "AI Financial Advisor":

    st.title("AI Financial Advisor")
    st.caption("Basic financial insights from your hospital data.")

    revenue = billing_df["Paid_Amount"].sum()
    expenses = expenses_df["Amount"].sum()
    pending = billing_df["Pending_Amount"].sum()

    st.subheader("Financial Summary")

    c1, c2, c3 = st.columns(3)

    c1.metric("Collected Revenue", money(revenue))
    c2.metric("Total Expenses", money(expenses))
    c3.metric("Pending Payments", money(pending))

    st.divider()

    st.subheader("Automated Financial Insights")

    balance = revenue - expenses

    if balance > 0:
        st.success(
            f"Your recorded cash balance is positive by {money(balance)}."
        )

    elif balance < 0:
        st.warning(
            f"Recorded expenses exceed collections by {money(abs(balance))}."
        )

    else:
        st.info("Recorded collections and expenses are equal.")

    if pending > 0:
        st.warning(
            f"You have {money(pending)} in outstanding patient bills. "
            "Review pending payments and follow up through appropriate channels."
        )

    if expenses > 0 and revenue > 0:

        expense_ratio = (expenses / revenue) * 100

        st.write(
            f"Recorded expenses are {expense_ratio:.1f}% "
            "of collected revenue."
        )

    st.info(
        "These are rule-based insights, not a connected AI model. "
        "They are not professional accounting or financial advice. "
        "Patient-specific savings estimates require verified cost and "
        "payment information."
    )


# =====================================================
# PAGE 6: REPORTS
# =====================================================

elif page == "Reports":

    st.title("Financial Reports")

    st.caption(
        "Download hospital billing and expense reports."
    )

    total_revenue = billing_df["Paid_Amount"].sum()
    total_expenses = expenses_df["Amount"].sum()
    total_pending = billing_df["Pending_Amount"].sum()

    report_summary = pd.DataFrame({
        "Metric": [
            "Total Billing",
            "Collected Revenue",
            "Pending Payments",
            "Total Expenses",
            "Estimated Cash Balance"
        ],
        "Amount": [
            billing_df["Bill_Amount"].sum(),
            total_revenue,
            total_pending,
            total_expenses,
            total_revenue - total_expenses
        ]
    })

    st.subheader("Financial Summary")
    st.dataframe(
        report_summary,
        use_container_width=True,
        hide_index=True
    )

    st.divider()

    st.subheader("Download Reports")

    c1, c2 = st.columns(2)

    with c1:

        billing_csv = billing_df.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            "Download Billing CSV",
            data=billing_csv,
            file_name="hospital_billing_report.csv",
            mime="text/csv",
            use_container_width=True
        )

    with c2:

        expenses_csv = expenses_df.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            "Download Expenses CSV",
            data=expenses_csv,
            file_name="hospital_expenses_report.csv",
            mime="text/csv",
            use_container_width=True
        )

    excel_file = create_excel(
        billing_df, expenses_df
    )

    st.download_button(
        "Download Complete Excel Report",
        data=excel_file,
        file_name="CareFinance_AI_Report.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        use_container_width=True
    )

    st.divider()

    st.subheader("Billing Report")
    st.dataframe(
        billing_df,
        use_container_width=True,
        hide_index=True
    )

    st.subheader("Expense Report")
    st.dataframe(
        expenses_df,
        use_container_width=True,
        hide_index=True
    )


# -------------------- FOOTER --------------------

st.sidebar.divider()

st.sidebar.caption(
    "CareFinance-AI | Financial Management"
)

st.sidebar.caption(
    "For demonstration and development purposes."
)

