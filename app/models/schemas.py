from pydantic import BaseModel
from typing import Any


class ColumnSummary(BaseModel):
    name: str
    dtype: str
    missing: int
    missing_pct: float
    unique: int


class DataProfile(BaseModel):
    filename: str
    rows: int
    columns: int
    memory_mb: float
    column_summaries: list[ColumnSummary]
    numeric_stats: dict[str, Any]


class CorrelationResult(BaseModel):
    columns: list[str]
    matrix: list[list[float | None]]


class InsightItem(BaseModel):
    category: str
    message: str
    severity: str  # "info", "warning", "critical"


class AnalysisResult(BaseModel):
    filename: str
    insights: list[InsightItem]
    correlations: CorrelationResult | None
    duplicates: int
    outlier_columns: list[str]
