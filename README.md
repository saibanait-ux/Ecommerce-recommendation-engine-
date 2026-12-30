E-Commerce Product Recommendation Engine

An intelligent hybrid recommendation system designed to personalize product discovery across e-commerce platforms using collaborative signals, content-based similarity, popularity, and diversity-aware reranking.

Project Overview

The E-Commerce Product Recommendation Engine generates personalized product recommendations using customer interaction history and product catalogue information.

The system combines multiple recommendation strategies to improve product discovery, handle cold-start scenarios, and provide diverse recommendations through a modular architecture.

Key Features

- Hybrid Recommendations: Combines collaborative filtering, content similarity, and popularity-based recommendations.
- Personalized Discovery: Uses customer interaction history and recently viewed products.
- Cold-Start Handling: Provides fallback recommendations for new customers and content-based recommendations for new product contexts.
- Diversity Reranking: Uses Maximum Marginal Relevance (MMR) to balance relevance and product diversity.
- Exploration: Supports controlled exploration of less-exposed products.
- Feature Engineering: Builds user, item, and user-item interaction features.
- REST API: Serves recommendations using FastAPI.
- Interactive Frontend: Provides a React interface for requesting recommendations.
- Offline Evaluation: Includes Recall@K and NDCG@K evaluation scripts.
- Bandit Simulation: Demonstrates greedy and epsilon-greedy exploration strategies.

System Architecture

Customer Interaction Data
          |
          v
     Data Ingestion
          |
          v
    Feature Engineering
          |
          v
   Candidate Generation
          |
    +-----+------+
    |            |
    v            v
Collaborative  Content-Based
    |            |
    +-----+------+
          |
          v
     Hybrid Ranking
          |
          v
 Cold-Start + MMR
          |
          v
      FastAPI
          |
          v
    React Frontend

Technology Stack

Component| Technology
Programming| Python
Data Processing| Pandas, NumPy
Content Similarity| TF-IDF, Cosine Similarity
Recommendation| Hybrid Scoring
Diversity| MMR
Backend| FastAPI
Frontend| React, Vite
Feature Storage| Parquet
Evaluation| Recall@K, NDCG@K

Recommendation Strategies

1. Collaborative Signals

Uses customer interaction patterns to identify products that are commonly interacted with by similar users.

2. Content-Based Recommendations

Uses product titles, categories, brands, descriptions, and tags to calculate product similarity.

3. Popularity-Based Recommendations

Provides fallback recommendations based on product interaction popularity.

4. Cold-Start Strategies

Supports recommendation fallbacks for customers without interaction history and content-based product discovery.

5. Diversity-Aware Reranking

Uses Maximum Marginal Relevance to balance relevance and diversity.

Business Applications

- Personalized home-feed recommendations.
- Product detail page recommendations.
- Cross-selling and upselling.
- "Customers also bought" suggestions.
- Merchant bundle recommendations.
- Personalized product discovery.
- Email and re-engagement recommendations.

Project Structure

ecommerce-recommendation-engine/
├── data/
├── artifacts/
├── core/
├── scripts/
├── frontend/
├── app.py
├── requirements.txt
└── README.md

Installation

Clone the repository:

git clone https://github.com/saibanait-ux/ecommerce-recommendation-engine.git
cd ecommerce-recommendation-engine

Install dependencies:

pip install -r requirements.txt

Build the feature store:

python scripts/build_features.py

Start the backend:

uvicorn app:app --reload

Open API documentation:

http://127.0.0.1:8000/docs

Start the frontend:

cd frontend
npm install
npm run dev

API Example

Endpoint:

POST /recommend

Request:

{
  "user_id": "U101",
  "recent_item": "P201",
  "category": "Electronics",
  "k": 5,
  "explore": false
}

The API returns a list of recommended products with product details and response latency.

Evaluation

The project includes:

- Recall@10
- NDCG@10
- Candidate coverage
- Epsilon-greedy simulation

Evaluation metrics should be calculated using a chronological holdout dataset. Business improvements such as CTR, add-to-cart rate, and GMV require real online experiments.

Future Enhancements

- LightGBM LambdaMART learning-to-rank model.
- FAISS-based approximate nearest-neighbour retrieval.
- GRU4Rec and SASRec session-based recommendations.
- Redis caching and scheduled candidate refresh.
- Image-based product embeddings.
- Real-time event ingestion.
- Seller exposure and long-tail fairness monitoring.
- A/B testing and business KPI tracking.

Industry Relevance

Personalized recommendations support product discovery across modern marketplaces and direct-to-consumer platforms.

The modular architecture separates candidate generation, ranking, and post-processing, allowing individual components to evolve without redesigning the complete system.

Project Status

Core hybrid recommendation baseline, FastAPI serving, React interface, cold-start fallbacks, MMR reranking, and offline evaluation scripts are included.

Advanced ranking models, production ANN infrastructure, streaming pipelines, and online A/B testing remain future enhancements.

Author

Sai Devendra Banait

GitHub: https://github.com/saibanait-ux

---

An end-to-end recommendation engineering project exploring personalized product discovery, hybrid recommendation strategies, and scalable system architecture.
