from fastapi import FastAPI

from fastapi.middleware.cors import CORSMiddleware

from app.routes.auth import router as auth_router

from app.routes.dataset import router as dataset_router

from app.routes.forecast import router as forecast_router

from app.routes.dashboard import router as dashboard_router

from app.routes.report import router as report_router

app = FastAPI()



app.add_middleware(

    CORSMiddleware,

    allow_origins=["*"],

    allow_credentials=True,

    allow_methods=["*"],

    allow_headers=["*"],
)



app.include_router(auth_router)

app.include_router(dataset_router)

app.include_router(forecast_router)

app.include_router(dashboard_router)

app.include_router(report_router)

@app.get("/")

def root():

    return {

        "message":
        "Stackly Backend Running"
    }