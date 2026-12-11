
import pandas as pd


def get_patient_summary(billing, patient_name):
    patient_data = billing[
        billing["Patient_Name"].astype(str).str.contains(
            patient_name,
            case=False,
            na=False
        )
    ].copy()

    if patient_data.empty:
        return None

    total_billed = patient_data["Bill_Amount"].sum()
    total_paid = patient_data["Paid_Amount"].sum()

    return {
        "records": patient_data,
        "total_billed": total_billed,
        "total_paid": total_paid,
        "pending": max(0, total_billed - total_paid)
    }


def get_department_billing(billing):
    if billing.empty:
        return pd.DataFrame()

    result = billing.groupby(
        "Department"
    ).agg(
        Total_Billed=("Bill_Amount", "sum"),
        Total_Collected=("Paid_Amount", "sum"),
        Number_Of_Bills=("Bill_ID", "count")
    ).reset_index()

    result["Pending_Amount"] = (
        result["Total_Billed"] - result["Total_Collected"]
    ).clip(lower=0)

    return result


def get_payment_statistics(billing):
    if billing.empty:
        return {}

    total_billed = billing["Bill_Amount"].sum()
    total_paid = billing["Paid_Amount"].sum()

    return {
        "total_bills": len(billing),
        "total_billed": total_billed,
        "total_paid": total_paid,
        "pending": max(0, total_billed - total_paid),
        "average_bill": billing["Bill_Amount"].mean()
    }
