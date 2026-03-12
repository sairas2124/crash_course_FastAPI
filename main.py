"""
from typing import Optional
from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from recommender import ProductRecommender

app = FastAPI(title="AI Product Recommender API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

recommender = ProductRecommender()


@app.get("/")
def home():
    return {
        "message": "AI Product Recommender API is running",
        "endpoints": [
            "/products",
            "/categories",
            "/search",
            "/recommend/{product_id}"
        ]
    }


@app.get("/products")
def get_products(limit: int = 50):

    df = recommender.df

    products = df.head(limit).to_dict(orient="records")

    return {
        "count": len(products),
        "products": products
    }


@app.get("/categories")
def get_categories():
    return {
        "categories": recommender.get_categories()
    }


@app.get("/search")
def search_products(
    query: str = Query(default=""),
    category: Optional[str] = Query(default=None),
    min_price: Optional[float] = Query(default=None),
    max_price: Optional[float] = Query(default=None),
    min_rating: Optional[float] = Query(default=0),
    top_k: int = Query(default=10)
):

    results = recommender.search_products(
        query=query,
        category=category,
        min_price=min_price,
        max_price=max_price,
        min_rating=min_rating,
        top_k=top_k
    )

    return {
        "count": len(results),
        "results": results
    }


@app.get("/recommend/{product_id}")
def recommend_products(product_id: str, top_k: int = 6):

    results = recommender.recommend_similar_products(
        product_id=product_id,
        top_k=top_k
    )

    return {
        "count": len(results),
        "results": results
    }
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from recommender import ProductRecommender

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

rec = ProductRecommender()

@app.get("/products")
def get_products():
    return {"products":rec.get_products()}

@app.get("/categories")
def categories():
    return {"categories":rec.get_categories()}

@app.get("/search")
def search(category:str=None,min_price:float=None,max_price:float=None,sort:str=None):
    return rec.search_products(category,min_price,max_price,sort)

@app.get("/recommend/{product_id}")
def recommend(product_id:int):
    return rec.recommend_products(product_id)