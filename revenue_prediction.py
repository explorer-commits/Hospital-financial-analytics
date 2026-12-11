
import pandas as pd
import numpy as np


def forecast_next_month(data, date_column, value_column):
    if data.empty:
        return None

    df = data.copy()

    df[date_column] = pd.to_datetime(
        df[date_column], errors="coerce"
    )

    df[value_column] = pd.to_numeric(
        df[value_column], errors="coerce"
    )

    df = df.dropna(subset=[date_column, value_column])

    if df.empty:
        return None

    monthly = (
        df.set_index(date_column)[value_column]
        .resample("MS")
        .sum()
    )

    if len(monthly) < 2:
        return None

    x = np.arange(len(monthly))
    y = monthly.values

    slope, intercept = np.polyfit(x, y, 1)

    prediction = slope * len(monthly) + intercept

    return max(0, float(prediction))


def forecast_financials(billing, expenses):
    revenue = forecast_next_month(
        billing,
        "Date",
        "Bill_Amount"
    )

    expense = forecast_next_month(
        expenses,
        "Date",
        "Amount"
    )

    return {
        "predicted_revenue": revenue,
        "predicted_expenses": expense,
        "predicted_difference": (
            revenue - expense
            if revenue is not None and expense is not None
            else None
        )
    }
