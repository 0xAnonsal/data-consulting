import io
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
from fastapi import APIRouter, UploadFile, File, HTTPException, Query
from fastapi.responses import StreamingResponse
from app.services.profiler import load_dataframe

router = APIRouter(prefix="/visualize", tags=["Visualize"])


def _fig_to_response(fig: plt.Figure) -> StreamingResponse:
    buf = io.BytesIO()
    fig.savefig(buf, format="png", bbox_inches="tight", dpi=150)
    plt.close(fig)
    buf.seek(0)
    return StreamingResponse(buf, media_type="image/png")


@router.post("/correlation")
async def correlation_heatmap(file: UploadFile = File(...)):
    """Return a correlation heatmap of all numeric columns as a PNG image."""
    content = await file.read()
    try:
        df = load_dataframe(content, file.filename)
    except Exception as e:
        raise HTTPException(status_code=422, detail=str(e))

    numeric_df = df.select_dtypes(include="number")
    if len(numeric_df.columns) < 2:
        raise HTTPException(status_code=400, detail="Need at least 2 numeric columns for a correlation heatmap.")

    fig, ax = plt.subplots(figsize=(10, 8))
    sns.heatmap(numeric_df.corr(), annot=True, fmt=".2f", cmap="coolwarm", ax=ax, linewidths=0.5)
    ax.set_title("Correlation Heatmap", fontsize=14, fontweight="bold")
    return _fig_to_response(fig)


@router.post("/distribution")
async def column_distribution(
    file: UploadFile = File(...),
    column: str = Query(..., description="Column name to plot"),
):
    """Return a distribution plot for a specific column as a PNG image."""
    content = await file.read()
    try:
        df = load_dataframe(content, file.filename)
    except Exception as e:
        raise HTTPException(status_code=422, detail=str(e))

    if column not in df.columns:
        raise HTTPException(status_code=404, detail=f"Column '{column}' not found.")

    fig, ax = plt.subplots(figsize=(9, 5))
    if pd.api.types.is_numeric_dtype(df[column]):
        sns.histplot(df[column].dropna(), kde=True, ax=ax, color="steelblue")
        ax.set_title(f"Distribution of '{column}'", fontsize=13, fontweight="bold")
    else:
        counts = df[column].value_counts().head(20)
        sns.barplot(x=counts.values, y=counts.index, ax=ax, palette="Blues_r")
        ax.set_title(f"Top values in '{column}'", fontsize=13, fontweight="bold")

    ax.set_xlabel(column)
    return _fig_to_response(fig)


@router.post("/missing")
async def missing_values_chart(file: UploadFile = File(...)):
    """Return a bar chart showing missing value percentages per column."""
    content = await file.read()
    try:
        df = load_dataframe(content, file.filename)
    except Exception as e:
        raise HTTPException(status_code=422, detail=str(e))

    missing_pct = (df.isna().mean() * 100).sort_values(ascending=False)
    missing_pct = missing_pct[missing_pct > 0]

    if missing_pct.empty:
        raise HTTPException(status_code=400, detail="No missing values found in this dataset.")

    fig, ax = plt.subplots(figsize=(10, max(4, len(missing_pct) * 0.4)))
    colors = ["#d9534f" if v > 50 else "#f0ad4e" if v > 20 else "#5bc0de" for v in missing_pct]
    sns.barplot(x=missing_pct.values, y=missing_pct.index, palette=colors, ax=ax)
    ax.set_xlabel("Missing (%)")
    ax.set_title("Missing Values by Column", fontsize=13, fontweight="bold")
    ax.axvline(20, color="#f0ad4e", linestyle="--", linewidth=1, label="20% threshold")
    ax.axvline(50, color="#d9534f", linestyle="--", linewidth=1, label="50% threshold")
    ax.legend()
    return _fig_to_response(fig)
