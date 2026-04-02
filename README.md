# Data Consulting API

A professional REST API for instant data analysis, profiling, and visualization — built with **FastAPI** and **Python**.

Upload any CSV or Excel file and get back:
- Full **data profiling** (shape, types, missing values, statistics)
- Automated **insights & recommendations** (outliers, correlations, data quality warnings)
- **Visual charts** (correlation heatmap, distributions, missing value report)

---

## Endpoints

| Method | Route | Description |
|--------|-------|-------------|
| `POST` | `/upload/profile` | Data profile: shape, dtypes, missing %, stats |
| `POST` | `/analyze/insights` | Automated insights & recommendations |
| `POST` | `/visualize/correlation` | Correlation heatmap (PNG) |
| `POST` | `/visualize/distribution` | Column distribution chart (PNG) |
| `POST` | `/visualize/missing` | Missing values bar chart (PNG) |

Interactive docs available at **`/docs`** once the server is running.

---

## Getting Started

### 1. Clone & install

```bash
git clone https://github.com/0xAnonsal/data-consulting.git
cd data-consulting
pip install -r requirements.txt
```

### 2. Run the server

```bash
uvicorn app.main:app --reload
```

Open [http://localhost:8000/docs](http://localhost:8000/docs) to explore the API interactively.

### 3. Example — profile a CSV

```bash
curl -X POST "http://localhost:8000/upload/profile" \
  -F "file=@your_data.csv"
```

### 4. Example — get automated insights

```bash
curl -X POST "http://localhost:8000/analyze/insights" \
  -F "file=@your_data.csv"
```

### 5. Example — correlation heatmap

```bash
curl -X POST "http://localhost:8000/visualize/correlation" \
  -F "file=@your_data.csv" \
  --output heatmap.png
```

---

## Project Structure

```
data-consulting/
├── app/
│   ├── main.py              # FastAPI app & router registration
│   ├── models/
│   │   └── schemas.py       # Pydantic response models
│   ├── routers/
│   │   ├── upload.py        # /upload endpoints
│   │   ├── analysis.py      # /analyze endpoints
│   │   └── visualize.py     # /visualize endpoints
│   └── services/
│       ├── profiler.py      # Data profiling logic
│       └── analyzer.py      # Insight generation logic
├── tests/
│   └── test_api.py          # Pytest test suite
├── requirements.txt
└── README.md
```

---

## Running Tests

```bash
pytest tests/ -v
```

---

## Supported File Formats

- `.csv`
- `.xlsx` / `.xls`

Maximum file size: **50 MB**

---

## Tech Stack

- [FastAPI](https://fastapi.tiangolo.com/) — API framework
- [Pandas](https://pandas.pydata.org/) — Data manipulation
- [Matplotlib](https://matplotlib.org/) + [Seaborn](https://seaborn.pydata.org/) — Visualizations
- [Pydantic](https://docs.pydantic.dev/) — Data validation

---

## Author

**0xAnonsal** — [github.com/0xAnonsal](https://github.com/0xAnonsal)
