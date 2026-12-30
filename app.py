from pathlib import Path
import sys
import time

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from core.data_loader import load_data
from core.recommender import RecommendationEngine

events, items = load_data()

engine = RecommendationEngine(
    events,
    items
)

app = FastAPI(
    title="E-Commerce Product Recommendation Engine",
    description=(
        "Hybrid product recommendations using "
        "collaborative signals, content similarity, "
        "popularity and diversity reranking."
    ),
    version="1.0.0"
)


class RecommendationRequest(BaseModel):

    user_id: str = "U101"

    recent_item: str | None = None

    category: str | None = None

    k: int = Field(default=10, ge=1, le=50)

    explore: bool = False


@app.get("/")
def home():

    return {
        "message": "E-Commerce Recommendation API",
        "status": "running",
        "documentation": "/docs"
    }


@app.get("/health")
def health():

    return {
        "status": "healthy",
        "catalogue_items": len(items),
        "interaction_events": len(events)
    }


@app.post("/recommend")
def recommend(request: RecommendationRequest):

    start = time.perf_counter()

    try:

        results = engine.recommend(
            user_id=request.user_id,
            recent_item=request.recent_item,
            category=request.category,
            k=request.k,
            explore=request.explore
        )

        latency = (
            time.perf_counter() - start
        ) * 1000

        return {
            "user_id": request.user_id,
            "recommendations": results,
            "count": len(results),
            "latency_ms": round(latency, 2)
        }

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=str(error)
        )
      
