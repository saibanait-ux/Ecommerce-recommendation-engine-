🛍️ ShopSmart – E-Commerce Product Recommendation Engine

<p align="center">
  <b>An Intelligent Hybrid Recommendation System for Personalized Product Discovery</b>
</p><p align="center">
  <a href="https://ll9lgpfuhsumdvq59rey53.streamlit.app/">
    <img src="https://img.shields.io/badge/🚀_Live_Demo-Visit_ShopSmart-2563EB?style=for-the-badge" alt="Live Demo">
  </a>
  <img src="https://img.shields.io/badge/Python-3.x-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Streamlit-Application-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white" alt="Streamlit">
  <img src="https://img.shields.io/badge/Scikit--Learn-ML-F7931E?style=for-the-badge&logo=scikitlearn&logoColor=white" alt="Scikit-learn">
  <img src="https://img.shields.io/badge/Pandas-Data_Analysis-150458?style=for-the-badge&logo=pandas&logoColor=white" alt="Pandas">
</p>---

🌐 Live Application

Explore ShopSmart: "Launch Live Demo" (https://ll9lgpfuhsumdvq59rey53.streamlit.app/)

ShopSmart is an AI-powered e-commerce product recommendation application designed to improve product discovery through personalized recommendations, hybrid recommendation techniques and customer interaction analysis.

---

📌 Project Overview

In modern e-commerce platforms, customers often face difficulties discovering relevant products from large product catalogues.

ShopSmart addresses this challenge by combining multiple recommendation techniques into a unified recommendation engine.

The system analyzes customer interactions, product information and product similarity to generate relevant product suggestions.

It also provides an interactive dashboard for exploring product catalogues, understanding customer activity and analyzing business insights.

🎯 Key Objectives

- Deliver personalized product recommendations.
- Combine collaborative and content-based recommendation techniques.
- Improve product discovery through popularity-based suggestions.
- Handle new visitors through cold-start recommendation strategies.
- Provide an interactive product catalogue.
- Analyze customer interactions and product distribution.
- Demonstrate a practical recommendation workflow through Streamlit.

---

✨ Key Features

🎯 1. Hybrid Recommendation Engine

Combines multiple recommendation strategies:

- Collaborative filtering signals.
- Content-based product similarity.
- Popularity-based recommendations.
- Hybrid recommendation scoring.

🧊 2. Cold-Start Handling

Supports new visitors who have limited or no interaction history through popularity-based recommendations and category preferences.

🔍 3. Personalized Product Discovery

Users can configure:

- Customer selection.
- Recently viewed product.
- Preferred product category.
- Number of recommendations.
- Exploration mode.

🛍️ 4. Interactive Product Catalogue

- Browse available products.
- Search by product name, brand or category.
- Filter products by category.
- Explore product information and pricing.

📊 5. Business Analytics Dashboard

Provides insights into:

- Total products.
- Total customers.
- Total customer interactions.
- Product distribution by category.
- Brand distribution.
- Customer interaction types.
- Product price statistics.

📥 6. Data Export

Download generated recommendations and filtered product catalogue data in CSV format.

---

🏗️ System Architecture

The project follows a modular recommendation architecture.

        Customer Interaction Data
                   |
                   ▼
             Data Loading
                   |
                   ▼
              Feature Data
                   |
                   ▼
         Candidate Generation
                   |
          ┌────────┼─────────┐
          ▼        ▼         ▼
     Collaborative Content  Popularity
      Signals    Similarity  Signals
          └────────┼─────────┘
                   |
                   ▼
          Hybrid Recommendation
                   |
                   ▼
             Ranking Layer
                   |
                   ▼
          Recommendation Engine
                   |
                   ▼
           Streamlit Dashboard
                   |
          ┌────────┼─────────┐
          ▼        ▼         ▼
      Product   Analytics  Customer
      Discovery  Dashboard  Insights

---

🧠 Recommendation Techniques

Technique| Purpose
Collaborative signals| Identify products based on customer interaction patterns
Content-based filtering| Find products with similar attributes
Popularity-based filtering| Recommend frequently interacted products
Hybrid ranking| Combine recommendation signals
MMR diversification| Reduce repetitive recommendations through diversity-aware selection
Cold-start strategy| Support users with limited interaction history

---

🛠️ Technology Stack

Technology| Application
Python| Core programming
Pandas| Data processing
NumPy| Numerical operations
Scikit-learn| TF-IDF and product similarity
Streamlit| Interactive web application
Plotly / Streamlit Charts| Data visualization
CSV| Dataset storage
GitHub| Version control

---

📂 Project Structure

Ecommerce-recommendation-engine-/
│
├── app.py
│
├── core/
│   ├── __init__.py
│   ├── data_loader.py
│   ├── feature_store.py
│   ├── candidate_generation.py
│   ├── ranking.py
│   ├── cold_start.py
│   ├── mmr.py
│   └── recommender.py
│
├── data/
│   ├── events.csv
│   └── items.csv
│
├── scripts/
│   ├── build_features.py
│   ├── evaluate.py
│   └── bandit_simulator.py
│
├── artifacts/
│
├── frontend/
│
├── requirements.txt
│
└── README.md

---

📊 Dataset Description

The project uses two primary datasets.

1. Customer Events – "events.csv"

Contains customer interaction records.

Column| Description
user_id| Unique customer identifier
item_id| Product identifier
event| Customer interaction type
ts| Interaction timestamp

Supported interaction types:

- View
- Cart
- Purchase

2. Product Catalogue – "items.csv"

Contains product information.

Column| Description
item_id| Unique product identifier
title| Product name
category| Product category
brand| Product brand
price| Product price
desc_text| Product description
tags| Product keywords

---

⚙️ Installation and Setup

Step 1 – Clone the Repository

git clone https://github.com/saibanait-ux/Ecommerce-recommendation-engine-.git

Step 2 – Navigate to Project Directory

cd Ecommerce-recommendation-engine-

Step 3 – Install Dependencies

pip install -r requirements.txt

Step 4 – Run the Streamlit Application

streamlit run app.py

Step 5 – Open the Application

http://localhost:8501

---

📈 Business Applications

ShopSmart demonstrates recommendation workflows that can support:

- Personalized e-commerce homepages.
- Similar product suggestions.
- Product discovery.
- Cross-selling opportunities.
- Customer engagement analysis.
- Catalogue exploration.

Potential business value: More relevant product discovery can help customers navigate catalogues more efficiently. Actual improvements in conversion, revenue or customer retention would need to be measured through real-world experiments.

---

🚀 Future Enhancements

- Product image integration.
- Advanced learning-to-rank models such as LightGBM.
- FAISS-based approximate nearest-neighbor search for larger catalogues.
- Real-time recommendation updates.
- Redis-based recommendation caching.
- Session-aware recommendation models.
- A/B testing framework.
- Recommendation performance monitoring.
- Customer segmentation and advanced analytics.

---

🔬 Evaluation Metrics

The recommendation system can be evaluated using:

- Precision@K
- Recall@K
- NDCG@K
- MAP
- Candidate Coverage

Business evaluation can additionally monitor:

- Click-through rate (CTR).
- Add-to-cart rate.
- Conversion rate.
- Gross merchandise value (GMV).

These business metrics require actual user interaction and appropriate online testing.

---

💡 Project Highlights

- Modular recommendation system architecture.
- Multiple recommendation strategies.
- Personalized product discovery.
- Cold-start recommendation support.
- Diversity-aware recommendation design.
- Interactive Streamlit dashboard.
- Customer and product analytics.
- Downloadable CSV reports.

---

👨‍💻 Author

Sai Devendra Banait

Computer Science Engineering – Data Science

GitHub: "saibanait-ux" (https://github.com/saibanait-ux)

---

🔗 Project Links

Resource| Link
Live Application| "ShopSmart Demo" (https://ll9lgpfuhsumdvq59rey53.streamlit.app/)
GitHub Repository| "View Source Code" (https://github.com/saibanait-ux/Ecommerce-recommendation-engine-/tree/main)

---

<p align="center">
  <b>ShopSmart – Making Product Discovery Smarter Through Intelligent Recommendations. 🛍️</b>
</p>
