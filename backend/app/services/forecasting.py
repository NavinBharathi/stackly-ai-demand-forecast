import pandas as pd

from sklearn.linear_model import LinearRegression


def train_model(df):

   
    df["month_number"] = range(
        1,
        len(df) + 1
    )

    X = df[["month_number"]]

    y = df["demand"]

    model = LinearRegression()

    model.fit(X, y)

    return model