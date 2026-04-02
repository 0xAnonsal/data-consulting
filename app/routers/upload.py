from fastapi import APIRouter, UploadFile, File, HTTPException
from app.services.profiler import load_dataframe, profile_dataframe
from app.models.schemas import DataProfile

router = APIRouter(prefix="/upload", tags=["Upload"])


@router.post("/profile", response_model=DataProfile)
async def upload_and_profile(file: UploadFile = File(...)):
    """Upload a CSV or Excel file and receive a full data profile."""
    if not file.filename.endswith((".csv", ".xlsx", ".xls")):
        raise HTTPException(status_code=400, detail="Only CSV and Excel files are supported.")

    content = await file.read()
    if len(content) > 50 * 1024 * 1024:  # 50 MB limit
        raise HTTPException(status_code=413, detail="File too large. Maximum size is 50 MB.")

    try:
        df = load_dataframe(content, file.filename)
    except Exception as e:
        raise HTTPException(status_code=422, detail=f"Could not parse file: {e}")

    return profile_dataframe(df, file.filename)
