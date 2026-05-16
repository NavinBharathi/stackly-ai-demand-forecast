from fastapi import (

    APIRouter,

    Depends
)

import pandas as pd

import numpy as np

import os

from sklearn.linear_model import (
    LinearRegression
)

from app.utils.security import (
    get_current_user
)

router = APIRouter()

UPLOAD_FOLDER = "app/uploads"

@router.post("/forecast")

def generate_forecast(

    current_user: dict = Depends(
        get_current_user
    )
):

    username = current_user["email"]

    user_folder = os.path.join(

        UPLOAD_FOLDER,

        username
    )


    if not os.path.exists(user_folder):

        return {

            "error":
            "No dataset uploaded"
        }

    files = os.listdir(user_folder)

    if not files:

        return {

            "error":
            "No dataset found"
        }

    latest_file = os.path.join(

        user_folder,

        files[-1]
    )


    if latest_file.endswith(".csv"):

        df = pd.read_csv(latest_file)

    else:

        df = pd.read_excel(latest_file)
    

    X = df[["month"]]

    y = df["demand"]

    model = LinearRegression()

    model.fit(X, y)

    future_months = np.array([

        [1],

        [2],

        [3],

        [4],

        [5],

        [6]
    ])

    predictions = model.predict(
        future_months
    )

    results = []

    for i, prediction in enumerate(
        predictions
    ):

        results.append({

            "future_month":
            int(future_months[i][0]),

            "predicted_demand":
            round(float(prediction), 2)
        })

    return {

        "forecast":
        results
    }