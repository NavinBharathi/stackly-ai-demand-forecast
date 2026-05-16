from fastapi import (

    APIRouter,

    Depends
)

from reportlab.platypus import (

    SimpleDocTemplate,

    Paragraph,

    Spacer,

    Table,

    TableStyle
)

from reportlab.lib import colors

from reportlab.lib.styles import (
    getSampleStyleSheet
)

from fastapi.responses import FileResponse

import pandas as pd

import numpy as np

import os

from sklearn.linear_model import (
    LinearRegression
)

from reportlab.platypus import (

    SimpleDocTemplate,

    Paragraph,

    Spacer
)

from reportlab.lib.styles import (
    getSampleStyleSheet
)

from app.utils.security import (
    get_current_user
)

router = APIRouter()

UPLOAD_FOLDER = "app/uploads"

REPORT_FOLDER = "app/reports"

os.makedirs(

    REPORT_FOLDER,

    exist_ok=True
)


@router.get("/export/excel")

def export_excel(

    current_user: dict = Depends(
        get_current_user
    )
):

    try:

        username = current_user["email"]

        user_folder = os.path.join(

            UPLOAD_FOLDER,

            username
        )

       

        if not os.path.exists(user_folder):

            return {

                "error":
                "No uploaded dataset found"
            }

        files = os.listdir(user_folder)

        if not files:

            return {

                "error":
                "No dataset uploaded"
            }

        latest_file = os.path.join(

            user_folder,

            files[-1]
        )

      

        if latest_file.endswith(".csv"):

            df = pd.read_csv(
                latest_file
            )

        else:

            df = pd.read_excel(
                latest_file
            )

        

        X = df[["month"]]

        y = df["demand"]

        model = LinearRegression()

        model.fit(X, y)

        last_month = df["month"].max()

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

        forecast_df = pd.DataFrame({

            "future_month": [

                last_month + 1,

                last_month + 2,

                last_month + 3,

                last_month + 4,

                last_month + 5
            ],

            "predicted_demand":
            predictions
        })

       

        os.makedirs(

            REPORT_FOLDER,

            exist_ok=True
        )

        output_path = os.path.join(

            REPORT_FOLDER,

            f"{username}_forecast_report.xlsx"
        )

      

        with pd.ExcelWriter(

            output_path,

            engine="openpyxl"
        ) as writer:

           

            df.to_excel(

                writer,

                sheet_name="Historical_Data",

                index=False
            )

          

            forecast_df.to_excel(

                writer,

                sheet_name="AI_Forecast",

                index=False
            )


        return FileResponse(

            path=output_path,

            filename="stackly_ai_report.xlsx",

            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

    except Exception as e:

        return {

            "error":
            str(e)
        }



@router.get("/export/pdf")

def export_pdf(

    current_user: dict = Depends(
        get_current_user
    )
):

    try:

        username = current_user["email"]

        user_folder = os.path.join(

            UPLOAD_FOLDER,

            username
        )

      

        if not os.path.exists(user_folder):

            return {

                "error":
                "No uploaded dataset found"
            }

        files = os.listdir(user_folder)

        if not files:

            return {

                "error":
                "No dataset uploaded"
            }

        latest_file = os.path.join(

            user_folder,

            files[-1]
        )

        

        if latest_file.endswith(".csv"):

            df = pd.read_csv(
                latest_file
            )

        else:

            df = pd.read_excel(
                latest_file
            )

      

        X = df[["month"]]

        y = df["demand"]

        model = LinearRegression()

        model.fit(X, y)

        last_month = df["month"].max()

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

        forecast_df = pd.DataFrame({

            "Future Month": [

                last_month + 1,

                last_month + 2,

                last_month + 3,

                last_month + 4,

                last_month + 5
            ],

            "Predicted Demand":
            predictions.round(2)
        })

   

        os.makedirs(

            REPORT_FOLDER,

            exist_ok=True
        )

        output_path = os.path.join(

            REPORT_FOLDER,

            f"{username}_forecast_report.pdf"
        )

        doc = SimpleDocTemplate(
            output_path
        )

        styles = getSampleStyleSheet()

        elements = []

        title = Paragraph(

            "Stackly AI Forecast Report",

            styles["Title"]
        )

        elements.append(title)

        elements.append(
            Spacer(1, 20)
        )

    

        history_title = Paragraph(

            "Historical Dataset",

            styles["Heading2"]
        )

        elements.append(history_title)

        elements.append(
            Spacer(1, 12)
        )

     

        historical_data = [

            list(df.columns)
        ]

        for _, row in df.iterrows():

            historical_data.append(

                list(row)
            )

        historical_table = Table(
            historical_data
        )

        historical_table.setStyle(

            TableStyle([

                ('BACKGROUND', (0,0), (-1,0), colors.grey),

                ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),

                ('GRID', (0,0), (-1,-1), 1, colors.black),

                ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),

                ('BOTTOMPADDING', (0,0), (-1,0), 12),
            ])
        )

        elements.append(
            historical_table
        )

        elements.append(
            Spacer(1, 30)
        )


        forecast_title = Paragraph(

            "AI Forecast Predictions",

            styles["Heading2"]
        )

        elements.append(forecast_title)

        elements.append(
            Spacer(1, 12)
        )

       

        forecast_data = [

            list(forecast_df.columns)
        ]

        for _, row in forecast_df.iterrows():

            forecast_data.append(

                list(row)
            )

        forecast_table = Table(
            forecast_data
        )

        forecast_table.setStyle(

            TableStyle([

                ('BACKGROUND', (0,0), (-1,0), colors.blue),

                ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),

                ('GRID', (0,0), (-1,-1), 1, colors.black),

                ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),

                ('BOTTOMPADDING', (0,0), (-1,0), 12),
            ])
        )

        elements.append(
            forecast_table
        )

       

        doc.build(elements)

        return FileResponse(

            path=output_path,

            filename="stackly_ai_report.pdf",

            media_type="application/pdf"
        )

    except Exception as e:

        return {

            "error":
            str(e)
        }