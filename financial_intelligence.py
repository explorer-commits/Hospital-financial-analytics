
import pandas as pd


def generate_financial_insights(billing, expenses):
    insights = []

    total_billed = billing["Bill_Amount"].sum()
    total_paid = billing["Paid_Amount"].sum()
    pending = total_billed - total_paid
    total_expenses = expenses["Amount"].sum()

    if total_billed > 0:
        collection_rate = (total_paid / total_billed) * 100
    else:
        collection_rate = 0

    balance = total_paid - total_expenses

    insights.append(
        f"Total revenue billed: ₹{total_billed:,.2f}"
    )
    insights.append(
        f"Revenue collected: ₹{total_paid:,.2f}"
    )
    insights.append(
        f"Pending payments: ₹{pending:,.2f}"
    )
    insights.append(
        f"Total expenses: ₹{total_expenses:,.2f}"
    )

    if collection_rate < 70:
        insights.append(
            "Payment collection is low. "
            "Consider following up on pending bills."
        )

    if pending > 0:
        insights.append(
            f"Review pending payments worth ₹{pending:,.2f}."
        )

    if total_expenses > total_paid:
        insights.append(
            "Expenses exceed collected revenue. "
            "Review department spending."
        )
    else:
        insights.append(
            "Collected revenue currently exceeds recorded expenses."
        )

    if not expenses.empty:
        department_costs = expenses.groupby(
            "Department"
        )["Amount"].sum()

        highest = department_costs.idxmax()
        insights.append(
            f"{highest} has the highest recorded expenses."
        )

    return {
        "collection_rate": collection_rate,
        "balance": balance,
        "insights": insights
    }


def suggest_cost_savings(expenses):
    suggestions = []

    if expenses.empty:
        return ["Add expense records to receive cost-saving suggestions."]

    category_costs = expenses.groupby("Category")["Amount"].sum()

    highest_category = category_costs.idxmax()
    highest_amount = category_costs.max()

    suggestions.append(
        f"Review {highest_category} expenses, "
        f"which total ₹{highest_amount:,.2f}."
    )

    suggestions.append(
        "Compare supplier prices before purchasing hospital supplies."
    )

    suggestions.append(
        "Review recurring expenses and identify unnecessary spending."
    )

    suggestions.append(
        "Monitor department budgets regularly."
    )

    return suggestions
