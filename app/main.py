import os
from pathlib import Path

from fastapi import FastAPI, Path as PathParam, Query
from fastapi.staticfiles import StaticFiles

from .repository import SymptomRepository
from .schemas import SymptomIn

STATIC_DIR = Path(__file__).resolve().parent.parent / "static"

# create_app is a function that builds and returns the FastAPI app, 
# rather than an app object that already exists. --factory tells uvicorn to call that function to get the app, 
# instead of looking for a ready-made app variable.

def create_app(db_path: str | None = None) -> FastAPI:
    repo = SymptomRepository(db_path or os.getenv("HEALTHTRACK_DB", "healthtrack.db"))
    app = FastAPI(title="HealthTrack")

    @app.post("/api/symptoms", status_code=201)
    def log_symptom(payload: SymptomIn):
        record = repo.add(payload.patient_id, payload.description,
                        payload.severity, payload.timestamp)
        return {"message": "Symptom logged successfully", "symptom": record}

    @app.get("/api/patients/{patient_id}/symptoms")
    def list_symptoms(patient_id: int = PathParam(ge=1)):
        return repo.list_for_patient(patient_id)

    @app.get("/api/patients/{patient_id}/trend")
    def trend(patient_id: int = PathParam(ge=1), days: int = Query(30, ge=1, le=365)):
        return repo.daily_average(patient_id, days)

    app.mount("/", StaticFiles(directory=STATIC_DIR, html=True), name="static")

    return app
