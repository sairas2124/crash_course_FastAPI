"""
import os
import re
import pickle
import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

DATA_FILE = "data/products.csv"
MODEL_DIR = "model"
MODEL_FILE = os.path.join(MODEL_DIR, "model.pkl")


def clean_text(value):
    if pd.isna(value):
        return ""
    return str(value).strip()


def clean_price(value):
    if pd.isna(value):
        return 0.0

    value = str(value).strip()
    value = re.sub(r"[^\d.]", "", value)

    if value == "":
        return 0.0

    try:
        return float(value)
    except ValueError:
        return 0.0


def clean_rating(value):
    if pd.isna(value):
        return 0.0
    try:
        return float(value)
    except ValueError:
        return 0.0


def clean_rating_count(value):
    if pd.isna(value):
        return 0.0

    value = str(value).replace(",", "").strip()

    try:
        return float(value)
    except ValueError:
        return 0.0


def normalize_category(cat):
    cat = clean_text(cat).lower()

    mapping = {
        "mobiles": "mobile",
        "mobile phones": "mobile",
        "smartphones": "mobile",
        "phones": "mobile",
        "cell phones": "mobile",
        "laptops": "laptop",
        "notebooks": "laptop",
        "headphones": "headphone",
        "earphones": "headphone",
        "earbuds": "headphone",
        "buds": "headphone",
        "smart watches": "smartwatch",
        "watches": "smartwatch",
        "tablets": "tablet",
    }

    return mapping.get(cat, cat if cat else "unknown")


def min_max_normalize(series):
    min_val = series.min()
    max_val = series.max()

    if max_val == min_val:
        return pd.Series([0.0] * len(series), index=series.index)

    return (series - min_val) / (max_val - min_val)


def build_search_text(row):
    name = clean_text(row["name"])
    brand = clean_text(row["brand"])
    category = clean_text(row["category"])
    description = clean_text(row["description"])

    # important fields weighted more
    return f"{name} {name} {brand} {brand} {category} {category} {description}"


def preprocess_products(df):
    required_columns = [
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
    ]

    missing = [col for col in required_columns if col not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns in products.csv: {missing}")

    # keep only needed columns
    df = df[required_columns].copy()

    # fill text columns
    df["name"] = df["name"].fillna("")
    df["brand"] = df["brand"].fillna("Unknown")
    df["category"] = df["category"].fillna("unknown")
    df["description"] = df["description"].fillna("")
    df["image"] = df["image"].fillna("")
    df["link"] = df["link"].fillna("")

    # numeric cleanup
    df["price"] = df["price"].apply(clean_price)
    df["actual_price"] = df["actual_price"].apply(clean_price)
    df["rating"] = df["rating"].apply(clean_rating)
    df["rating_count"] = df["rating_count"].apply(clean_rating_count)

    # fallback actual_price
    df["actual_price"] = df["actual_price"].replace(0, np.nan)
    df["actual_price"] = df["actual_price"].fillna(df["price"])

    # clean category
    df["category"] = df["category"].apply(normalize_category)

    # clip values
    df["rating"] = df["rating"].clip(lower=0, upper=5)
    df["price"] = df["price"].clip(lower=0)
    df["actual_price"] = df["actual_price"].clip(lower=0)
    df["rating_count"] = df["rating_count"].clip(lower=0)

    # remove empty-name rows
    df = df[df["name"].str.strip() != ""].copy()

    # remove duplicate product_id
    df = df.drop_duplicates(subset=["product_id"]).reset_index(drop=True)

    # discount percentage
    df["discount_pct"] = np.where(
        df["actual_price"] > 0,
        ((df["actual_price"] - df["price"]) / df["actual_price"]).clip(lower=0),
        0.0,
    )

    # normalized ranking features
    df["rating_norm"] = df["rating"] / 5.0
    df["rating_count_norm"] = min_max_normalize(df["rating_count"])
    df["discount_norm"] = min_max_normalize(df["discount_pct"])

    # build search text
    df["search_text"] = df.apply(build_search_text, axis=1)

    return df.reset_index(drop=True)


def train_and_save():
    os.makedirs(MODEL_DIR, exist_ok=True)

    if not os.path.exists(DATA_FILE):
        raise FileNotFoundError(f"CSV file not found: {DATA_FILE}")

    df = pd.read_csv(DATA_FILE)
    df = preprocess_products(df)

    if df.empty:
        raise ValueError("No valid products found after preprocessing.")

    global_vectorizer = TfidfVectorizer(
        stop_words="english",
        ngram_range=(1, 2),
        min_df=1
    )
    global_matrix = global_vectorizer.fit_transform(df["search_text"])

    category_models = {}

    for category in sorted(df["category"].dropna().unique()):
        category_df = df[df["category"] == category].copy().reset_index()
        if category_df.empty:
            continue

        vectorizer = TfidfVectorizer(
            stop_words="english",
            ngram_range=(1, 2),
            min_df=1
        )
        matrix = vectorizer.fit_transform(category_df["search_text"])

        category_models[category] = {
            "vectorizer": vectorizer,
            "matrix": matrix,
            "product_indices": category_df["index"].tolist()
        }

    model_data = {
        "products": df,
        "global_vectorizer": global_vectorizer,
        "global_matrix": global_matrix,
        "category_models": category_models,
        "available_categories": sorted(df["category"].unique().tolist())
    }

    with open(MODEL_FILE, "wb") as f:
        pickle.dump(model_data, f)

    print("Training completed successfully.")
    print(f"Model saved at: {MODEL_FILE}")
    print(f"Total products trained: {len(df)}")
    print(f"Available categories: {model_data['available_categories']}")


if __name__ == "__main__":
    train_and_save()
"""
import os
import pickle
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer

DATA_FILE = "data/products.csv"
MODEL_DIR = "model"

VECTORIZER_FILE = os.path.join(MODEL_DIR, "vectorizer.pkl")
MATRIX_FILE = os.path.join(MODEL_DIR, "matrix.pkl")

def train_model():

    os.makedirs(MODEL_DIR, exist_ok=True)

    df = pd.read_csv(DATA_FILE)
    df.fillna("", inplace=True)

    df["combined"] = (
        df["name"] + " " +
        df["brand"] + " " +
        df["category"] + " " +
        df["description"]
    )

    vectorizer = TfidfVectorizer(
        stop_words="english",
        ngram_range=(1,2)
    )

    matrix = vectorizer.fit_transform(df["combined"])

    pickle.dump(vectorizer, open(VECTORIZER_FILE,"wb"))
    pickle.dump(matrix, open(MATRIX_FILE,"wb"))

    print("Training complete")
    print("Products:",len(df))

if __name__ == "__main__":
    train_model()