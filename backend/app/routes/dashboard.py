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

@router.get("/dashboard")
def dashboard_analytics(
    current_user: dict = Depends(
        get_current_user
    )
):

    try:

        username = current_user.get(
            "email"
        )

        if not username:

            return {
                "error":
                "Invalid user token"
            }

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
                "No uploaded files found"
            }

        latest_file = os.path.join(
            user_folder,
            files[-1]
        )

       

        if latest_file.endswith(".csv"):

            df = pd.read_csv(
                latest_file
            )

        elif latest_file.endswith(".xlsx"):

            df = pd.read_excel(
                latest_file
            )

        else:

            return {
                "error":
                "Unsupported file type"
            }


        if "month" not in df.columns:

            return {
                "error":
                "month column missing"
            }

        if "demand" not in df.columns:

            return {
                "error":
                "demand column missing"
            }

      

        if "price" not in df.columns:

            df["price"] = 100

        if "cost" not in df.columns:

            df["cost"] = 70

       

        total_sales = int(
            df["demand"].sum()
        )

    

        monthly_sales = df.groupby(
            "month"
        )["demand"].sum().to_dict()

       
        df["profit"] = (

            (df["price"] - df["cost"])

            * df["demand"]
        )

        total_profit = round(

            float(df["profit"].sum()),

            2
        )

        monthly_profit = df.groupby(
            "month"
        )["profit"].sum().to_dict()

       

        top_product = "Unknown"

        if "product_id" in df.columns:

            top_product = df.groupby(
                "product_id"
            )["demand"].sum().idxmax()

        

        X = df[["month"]]

        y = df["demand"]

        model = LinearRegression()

        model.fit(X, y)

        last_month = int(
            df["month"].max()
        )

        future_months = np.array([

            [last_month + 1],

            [last_month + 2],

            [last_month + 3],

            [last_month + 4],

            [last_month + 5]
        ])

        predictions = model.predict(
            future_months
        )

        forecast_results = []

        previous_prediction = float(
            df["demand"].iloc[-1]
        )

        avg_profit_per_unit = float(

            (df["price"] - df["cost"]).mean()
        )

        for i, prediction in enumerate(
            predictions
        ):

            current_prediction = round(
                float(prediction),
                2
            )

     

            predicted_profit = round(

                current_prediction
                * avg_profit_per_unit,

                2
            )


            growth_percent = round(

                (
                    (
                        current_prediction
                        - previous_prediction
                    )

                    / previous_prediction
                ) * 100,

                2
            )

           

            if growth_percent > 0:

                status = "Gain"

            elif growth_percent < 0:

                status = "Loss"

            else:

                status = "Neutral"

            forecast_results.append({

                "month":
                int(future_months[i][0]),

                "predicted_demand":
                current_prediction,

                "predicted_profit":
                predicted_profit,

                "growth_percent":
                growth_percent,

                "status":
                status
            })

            previous_prediction = (
                current_prediction
            )

        return {

            "total_sales":
            total_sales,

            "monthly_sales":
            monthly_sales,

            "total_profit":
            total_profit,

            "monthly_profit":
            monthly_profit,

            "top_product":
            top_product,

            "forecast":
            forecast_results
        }

    except Exception as e:

        return {
            "error":
            str(e)
        }