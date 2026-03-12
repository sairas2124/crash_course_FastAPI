# AI Product Recommendation System

A mini AI-based Product Recommendation System built with **FastAPI**, **Python**, and **CSV data storage**.  
It recommends top products using **content-based filtering**, **TF-IDF**, and **cosine similarity**.

## Features

- FastAPI backend
- CSV file as product database
- Data preprocessing module
- Recommendation engine module
- GET `/products`
- GET `/products/{product_id}`
- POST `/recommend`
- Returns top 5 recommendations
- Includes recommendation score and reason
- Input validation with Pydantic
- Helpful error messages
- Docker support
- Bonus Streamlit frontend

---

## Project Structure

```bash
ai_product_recommendation_system/
│
├── main.py
├── models.py
├── recommender.py
├── streamlit_app.py
├── requirements.txt
├── Dockerfile
├── README.md
│
└── data/
    └── products.csv