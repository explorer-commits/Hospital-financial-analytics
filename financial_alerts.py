
import pandas as pd


def generate_alerts(billing, expenses):
    alerts = []

    if not billing.empty:
        billing = billing.copy()

        billing["Pending_Amount"] = (
            billing["Bill_Amount"] - billing["Paid_Amount"]
        ).clip(lower=0)

        pending = billing[
            billing["Pending_Amount"] > 0
        ]

        if not pending.empty:
            alerts.append({
                "type": "Payment Alert",
                "message": (
                    f"{len(pending)} bills have pending payments."
                ),
                "amount": pending["Pending_Amount"].sum()
            })

    if not expenses.empty:
        average = expenses["Amount"].mean()

        high_expenses = expenses[
            expenses["Amount"] > average * 2
        ]

        if not high_expenses.empty:
            alerts.append({
                "type": "High Expense Alert",
                "message": (
                    f"{len(high_expenses)} expenses are "
                    "more than twice the average expense."
                ),
                "amount": high_expenses["Amount"].sum()
            })

        department_costs = expenses.groupby(
            "Department"
        )["Amount"].sum()

        if not department_costs.empty:
            highest_department = department_costs.idxmax()

            alerts.append({
                "type": "Department Alert",
                "message": (
                    f"{highest_department} has the highest "
                    "recorded expenses."
                ),
                "amount": department_costs.max()
            })

    return alerts
