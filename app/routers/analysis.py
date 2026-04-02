from fastapi import APIRouter, UploadFile, File, HTTPException
from app.services.profiler import load_dataframe
from app.services.analyzer import analyze_dataframe
from app.models.schemas import AnalysisResult

router = APIRouter(prefix="/analyze", tags=["Analysis"])


@router.post("/insights", response_model=AnalysisResult)
async def analyze_file(file: UploadFile = File(...)):
    """Upload a CSV or Excel file and receive automated data insights."""
    if not file.filename.endswith((".csv", ".xlsx", ".xls")):
        raise HTTPException(status_code=400, detail="Only CSV and Excel files are supported.")

    content = await file.read()
    try:
        df = load_dataframe(content, file.filename)
    except Exception as e:
        raise HTTPException(status_code=422, detail=f"Could not parse file: {e}")

    return analyze_dataframe(df, file.filename)
