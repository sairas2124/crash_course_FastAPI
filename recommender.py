"""
import os
import pickle
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

MODEL_FILE = "model/model.pkl"

class ProductRecommender:
    def __init__(self, model_file=MODEL_FILE):
        if not os.path.exists(model_file):
            raise RuntimeError(
                f"Model not found at '{model_file}'. Please run: python train_model.py"
            )

        with open(model_file, "rb") as f:
            self.model_data = pickle.load(f)

        self.df = self.model_data["products"]

    def get_categories(self):
        return self.model_data.get("available_categories", [])

    def reload_model(self):
        with open(MODEL_FILE, "rb") as f:
            self.model_data = pickle.load(f)
        self.df = self.model_data["products"]

    def _compute_price_range_score(self, prices, min_price=None, max_price=None):
        scores = np.ones(len(prices), dtype=float)

        if min_price is not None:
            scores = scores * np.where(prices >= min_price, 1.0, 0.0)

        if max_price is not None:
            scores = scores * np.where(prices <= max_price, 1.0, 0.0)

        return scores

    def _apply_filters(self, df, category=None, min_price=None, max_price=None, min_rating=None):
        filtered_df = df.copy()

        if category and category != "all":
            filtered_df = filtered_df[filtered_df["category"] == category]

        if min_price is not None:
            filtered_df = filtered_df[filtered_df["price"] >= float(min_price)]

        if max_price is not None:
            filtered_df = filtered_df[filtered_df["price"] <= float(max_price)]

        if min_rating is not None:
            filtered_df = filtered_df[filtered_df["rating"] >= float(min_rating)]

        return filtered_df

    def search_products(
        self,
        query="",
        category=None,
        min_price=None,
        max_price=None,
        min_rating=None,
        top_k=10
    ):
        query = str(query).strip().lower()
        category = str(category).strip().lower() if category else None

        # use category model if selected and available
        if category and category != "all" and category in self.model_data["category_models"]:
            category_model = self.model_data["category_models"][category]
            vectorizer = category_model["vectorizer"]
            matrix = category_model["matrix"]
            product_indices = category_model["product_indices"]

            base_df = self.df.iloc[product_indices].copy().reset_index(drop=False)
            base_query = query if query else category
            query_vec = vectorizer.transform([base_query])
            text_scores = cosine_similarity(query_vec, matrix).flatten()

            base_df["text_score"] = text_scores
            filtered_df = self._apply_filters(
                base_df,
                category=category,
                min_price=min_price,
                max_price=max_price,
                min_rating=min_rating
            )

        else:
            vectorizer = self.model_data["global_vectorizer"]
            matrix = self.model_data["global_matrix"]

            base_df = self.df.copy().reset_index(drop=False)
            base_query = query if query else "product"
            query_vec = vectorizer.transform([base_query])
            full_scores = cosine_similarity(query_vec, matrix).flatten()

            base_df["text_score"] = full_scores
            filtered_df = self._apply_filters(
                base_df,
                category=category,
                min_price=min_price,
                max_price=max_price,
                min_rating=min_rating
            )

        if filtered_df.empty:
            return []

        # binary price-range score
        price_range_scores = self._compute_price_range_score(
            filtered_df["price"].values,
            min_price=min_price,
            max_price=max_price
        )

        # hybrid final score
        final_scores = (
            0.55 * filtered_df["text_score"].values +
            0.20 * filtered_df["rating_norm"].values +
            0.15 * filtered_df["rating_count_norm"].values +
            0.10 * filtered_df["discount_norm"].values
        ) * price_range_scores

        filtered_df["final_score"] = final_scores

        result_df = filtered_df.sort_values(
            by=["final_score", "rating", "rating_count"],
            ascending=False
        ).head(top_k)

        return result_df[[
            "product_id",
            "name",
            "brand",
            "category",
            "price",
            "actual_price",
            "rating",
            "rating_count",
            "description",
            "image",
            "link",
            "text_score",
            "final_score",
        ]].to_dict(orient="records")

    def recommend_similar_products(self, product_id, top_k=6):
        product_row = self.df[self.df["product_id"].astype(str) == str(product_id)]

        if product_row.empty:
            return []

        product = product_row.iloc[0]
        category = product["category"]

        if category not in self.model_data["category_models"]:
            return []

        category_model = self.model_data["category_models"][category]
        vectorizer = category_model["vectorizer"]
        matrix = category_model["matrix"]
        product_indices = category_model["product_indices"]

        category_df = self.df.iloc[product_indices].copy().reset_index(drop=False)
        query_vec = vectorizer.transform([product["search_text"]])
        text_scores = cosine_similarity(query_vec, matrix).flatten()

        max_price = max(self.df["price"].max(), 1.0)
        price_scores = 1 - (np.abs(category_df["price"].values - product["price"]) / max_price)
        price_scores = np.clip(price_scores, 0, 1)

        final_scores = (
            0.60 * text_scores +
            0.15 * category_df["rating_norm"].values +
            0.10 * category_df["rating_count_norm"].values +
            0.10 * price_scores +
            0.05 * category_df["discount_norm"].values
        )

        category_df["final_score"] = final_scores
        category_df = category_df[category_df["product_id"].astype(str) != str(product_id)]

        result_df = category_df.sort_values(
            by=["final_score", "rating", "rating_count"],
            ascending=False
        ).head(top_k)

        return result_df[[
            "product_id",
            "name",
            "brand",
            "category",
            "price",
            "actual_price",
            "rating",
            "rating_count",
            "description",
            "image",
            "link",
            "final_score",
        ]].to_dict(orient="records")
"""
import pandas as pd
import pickle
from sklearn.metrics.pairwise import cosine_similarity

class ProductRecommender:

    def __init__(self):

        self.df = pd.read_csv("data/products.csv")

        self.vectorizer = pickle.load(open("model/vectorizer.pkl","rb"))
        self.matrix = pickle.load(open("model/matrix.pkl","rb"))

    def get_products(self, limit=10):
        return self.df.head(limit).to_dict("records")

    def get_categories(self):
        return sorted(self.df["category"].dropna().unique())

    def search_products(
        self,
        category=None,
        min_price=None,
        max_price=None,
        sort=None
    ):

        df = self.df.copy()

        if category and category!="All":
            df = df[df["category"]==category]

        if min_price:
            df = df[df["price"]>=min_price]

        if max_price:
            df = df[df["price"]<=max_price]

        if sort=="low_price":
            df = df.sort_values("price")

        if sort=="high_price":
            df = df.sort_values("price",ascending=False)

        if sort=="rating":
            df = df.sort_values("rating",ascending=False)

        return df.head(10).to_dict("records")

    def recommend_products(self, product_id, top_k=5):

        idx = self.df[self.df["product_id"]==product_id].index

        if len(idx)==0:
            return []

        idx = idx[0]

        similarity = cosine_similarity(
            self.matrix[idx],
            self.matrix
        ).flatten()

        indices = similarity.argsort()[-top_k-1:-1][::-1]

        return self.df.iloc[indices].to_dict("records")