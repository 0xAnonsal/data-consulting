import pandas as pd
import io
from app.models.schemas import DataProfile, ColumnSummary


def load_dataframe(content: bytes, filename: str) -> pd.DataFrame:
    if filename.endswith(".csv"):
        return pd.read_csv(io.BytesIO(content))
    elif filename.endswith((".xlsx", ".xls")):
        return pd.read_excel(io.BytesIO(content))
    else:
        raise ValueError(f"Unsupported file type: {filename}")


def profile_dataframe(df: pd.DataFrame, filename: str) -> DataProfile:
    column_summaries = []
    for col in df.columns:
        missing = int(df[col].isna().sum())
        column_summaries.append(ColumnSummary(
            name=col,
            dtype=str(df[col].dtype),
            missing=missing,
            missing_pct=round(missing / len(df) * 100, 2),
            unique=int(df[col].nunique()),
        ))

    numeric_df = df.select_dtypes(include="number")
    numeric_stats = {}
    if not numeric_df.empty:
        stats = numeric_df.describe().round(3)
        numeric_stats = {col: stats[col].to_dict() for col in stats.columns}

    return DataProfile(
        filename=filename,
        rows=len(df),
        columns=len(df.columns),
        memory_mb=round(df.memory_usage(deep=True).sum() / 1024 ** 2, 4),
        column_summaries=column_summaries,
        numeric_stats=numeric_stats,
    )
