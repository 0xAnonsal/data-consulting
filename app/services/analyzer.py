import pandas as pd
import numpy as np
from app.models.schemas import AnalysisResult, InsightItem, CorrelationResult


def analyze_dataframe(df: pd.DataFrame, filename: str) -> AnalysisResult:
    insights: list[InsightItem] = []
    numeric_df = df.select_dtypes(include="number")

    # Missing data insights
    for col in df.columns:
        pct = df[col].isna().mean() * 100
        if pct > 50:
            insights.append(InsightItem(
                category="Missing Data",
                message=f"Column '{col}' has {pct:.1f}% missing values — consider dropping it.",
                severity="critical",
            ))
        elif pct > 20:
            insights.append(InsightItem(
                category="Missing Data",
                message=f"Column '{col}' has {pct:.1f}% missing values — imputation recommended.",
                severity="warning",
            ))

    # Duplicates
    duplicates = int(df.duplicated().sum())
    if duplicates > 0:
        insights.append(InsightItem(
            category="Data Quality",
            message=f"{duplicates} duplicate rows found ({duplicates / len(df) * 100:.1f}% of dataset).",
            severity="warning" if duplicates / len(df) > 0.05 else "info",
        ))

    # Outlier detection via IQR
    outlier_columns = []
    for col in numeric_df.columns:
        q1, q3 = numeric_df[col].quantile(0.25), numeric_df[col].quantile(0.75)
        iqr = q3 - q1
        outliers = ((numeric_df[col] < q1 - 1.5 * iqr) | (numeric_df[col] > q3 + 1.5 * iqr)).sum()
        if outliers > 0:
            outlier_columns.append(col)
            insights.append(InsightItem(
                category="Outliers",
                message=f"Column '{col}' has {outliers} outlier(s) based on IQR method.",
                severity="info",
            ))

    # Constant columns
    for col in df.columns:
        if df[col].nunique() == 1:
            insights.append(InsightItem(
                category="Data Quality",
                message=f"Column '{col}' has a single unique value — likely not useful for analysis.",
                severity="warning",
            ))

    # High cardinality
    for col in df.select_dtypes(include="object").columns:
        if df[col].nunique() / len(df) > 0.9:
            insights.append(InsightItem(
                category="Feature Engineering",
                message=f"Column '{col}' has very high cardinality ({df[col].nunique()} unique values) — may be an ID column.",
                severity="info",
            ))

    # Correlations
    correlation = None
    if len(numeric_df.columns) >= 2:
        corr_matrix = numeric_df.corr().round(3)
        cols = list(corr_matrix.columns)
        matrix = corr_matrix.values.tolist()
        # Replace NaN with None for JSON serialization
        matrix = [[None if np.isnan(v) else v for v in row] for row in matrix]
        correlation = CorrelationResult(columns=cols, matrix=matrix)

        # High correlation pairs
        for i, col_a in enumerate(cols):
            for j, col_b in enumerate(cols):
                if i < j:
                    val = corr_matrix.iloc[i, j]
                    if abs(val) > 0.9:
                        insights.append(InsightItem(
                            category="Correlation",
                            message=f"'{col_a}' and '{col_b}' are highly correlated ({val:.2f}) — potential multicollinearity.",
                            severity="warning",
                        ))

    if not insights:
        insights.append(InsightItem(
            category="General",
            message="Dataset looks clean! No major issues detected.",
            severity="info",
        ))

    return AnalysisResult(
        filename=filename,
        insights=insights,
        correlations=correlation,
        duplicates=duplicates,
        outlier_columns=outlier_columns,
    )
