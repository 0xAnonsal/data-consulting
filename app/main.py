from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import upload, analysis, visualize

app = FastAPI(
    title="Data Consulting API",
    description=(
        "A professional data consulting API that helps you understand your datasets. "
        "Upload CSV or Excel files to get instant profiling, automated insights, and visualizations."
    ),
    version="1.0.0",
    contact={
        "name": "0xAnonsal",
        "url": "https://github.com/0xAnonsal",
    },
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(upload.router)
app.include_router(analysis.router)
app.include_router(visualize.router)


@app.get("/", tags=["Health"])
def root():
    return {
        "service": "Data Consulting API",
        "version": "1.0.0",
        "docs": "/docs",
        "status": "running",
    }


@app.get("/health", tags=["Health"])
def health():
    return {"status": "ok"}
