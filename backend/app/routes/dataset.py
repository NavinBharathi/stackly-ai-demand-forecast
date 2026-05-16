from fastapi import (
    APIRouter,
    UploadFile,
    File,
    Depends
)

import pandas as pd
import shutil
import os

from app.utils.security import (
    get_current_user
)

router = APIRouter()

UPLOAD_FOLDER = "app/uploads"

os.makedirs(
    UPLOAD_FOLDER,
    exist_ok=True
)

@router.post("/upload")

async def upload_dataset(

    file: UploadFile = File(...),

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
                "Invalid user"
            }

        user_folder = os.path.join(
            UPLOAD_FOLDER,
            username
        )

        os.makedirs(
            user_folder,
            exist_ok=True
        )

        file_path = os.path.join(
            user_folder,
            file.filename
        )

        with open(
            file_path,
            "wb"
        ) as buffer:

            shutil.copyfileobj(
                file.file,
                buffer
            )

        if file.filename.endswith(".csv"):

            df = pd.read_csv(
                file_path
            )

        elif file.filename.endswith(".xlsx"):

            df = pd.read_excel(
                file_path
            )

        else:

            return {
                "error":
                "Only CSV and XLSX supported"
            }

        df = df.dropna()

        df = df.drop_duplicates()

        return {

            "message":
            "Dataset uploaded successfully",

            "filename":
            file.filename,

            "preview":
            df.head(20).to_dict(
                orient="records"
            )
        }

    except Exception as e:

        return {
            "error":
            str(e)
        }