import pandas as pd

INPUT_FILE = "data/All Electronics.csv"
OUTPUT_FILE = "data/products.csv"


def clean_price(value):
    if pd.isna(value):
        return None
    value = str(value).replace("₹", "").replace(",", "").strip()
    try:
        return float(value)
    except ValueError:
        return None


def clean_rating(value):
    if pd.isna(value):
        return None
    try:
        return float(value)
    except ValueError:
        return None


def clean_rating_count(value):
    if pd.isna(value):
        return 0
    value = str(value).replace(",", "").strip()
    try:
        return int(float(value))
    except ValueError:
        return 0


def extract_brand(name: str) -> str:
    if pd.isna(name) or not str(name).strip():
        return "Unknown"
    return str(name).split()[0].strip()


def extract_device_category(name: str, sub_category: str = "", main_category: str = "") -> str:
    text = f"{name} {sub_category} {main_category}".lower()

    if any(word in text for word in ["iphone", "smartphone", "mobile phone", "mobile", "cell phone", "phone"]):
        return "Mobile"

    elif any(word in text for word in ["speaker", "soundbar", "subwoofer", "bluetooth speaker"]):
        return "Speaker"

    elif any(word in text for word in ["headphone", "headset", "earbud", "earphone", "airpods", "buds"]):
        return "Headphones"

    elif any(word in text for word in ["camera", "dslr", "mirrorless", "webcam", "camcorder", "action camera"]):
        return "Camera"

    elif "tripod" in text:
        return "Tripod"

    elif any(word in text for word in ["monitor", "display screen"]):
        return "Monitor"

    elif any(word in text for word in ["keyboard", "keypad"]):
        return "Keyboard"

    elif "mouse" in text:
        return "Mouse"

    elif any(word in text for word in ["charger", "adapter", "charging cable", "usb charger"]):
        return "Charger"

    elif "power bank" in text:
        return "Power Bank"

    elif any(word in text for word in ["smart watch", "smartwatch", "fitness band", "watch"]):
        return "Smart Watch"

    elif any(word in text for word in ["tablet", "ipad"]):
        return "Tablet"

    elif any(word in text for word in ["router", "wifi router", "modem"]):
        return "Router"

    elif any(word in text for word in ["microphone", "mic"]):
        return "Microphone"

    elif any(word in text for word in ["printer"]):
        return "Printer"

    elif any(word in text for word in ["tv", "television", "smart tv"]):
        return "TV"

    elif any(word in text for word in ["laptop", "notebook", "macbook"]):
        return "Laptop"

    elif any(word in text for word in ["hard drive", "ssd", "pendrive", "usb drive", "storage device", "memory card"]):
        return "Storage"

    elif any(word in text for word in ["cable", "wire", "hdmi", "usb cable", "aux cable"]):
        return "Cable"

    elif any(word in text for word in ["case", "cover", "protector"]):
        return "Accessory"

    else:
        return "Other"


def prepare_products():
    print("Loading raw dataset...")
    df = pd.read_csv(INPUT_FILE)

    print("Cleaning and transforming dataset...")
    df = df.copy()
    df["product_id"] = range(1, len(df) + 1)

    df["brand"] = df["name"].apply(extract_brand)

    df["category"] = df.apply(
        lambda row: extract_device_category(
            row.get("name", ""),
            row.get("sub_category", ""),
            row.get("main_category", "")
        ),
        axis=1
    )

    df["price"] = df["discount_price"].apply(clean_price)
    df["actual_price_clean"] = df["actual_price"].apply(clean_price)
    df["rating"] = df["ratings"].apply(clean_rating)
    df["rating_count"] = df["no_of_ratings"].apply(clean_rating_count)

    df["description"] = (
        df["name"].fillna("").astype(str) + " " +
        df["main_category"].fillna("").astype(str) + " " +
        df["sub_category"].fillna("").astype(str)
    ).str.strip()

    final_df = df[
        [
            "product_id",
            "name",
            "brand",
            "category",
            "price",
            "actual_price_clean",
            "rating",
            "rating_count",
            "description",
            "image",
            "link"
        ]
    ].copy()

    final_df = final_df.dropna(subset=["name", "price", "rating"])
    final_df = final_df[final_df["price"] > 0]
    final_df = final_df.rename(columns={"actual_price_clean": "actual_price"})

    final_df.to_csv(OUTPUT_FILE, index=False)

    print(f"Saved cleaned dataset to: {OUTPUT_FILE}")
    print(f"Total cleaned products: {len(final_df)}")
    print("\nCategory counts:")
    print(final_df["category"].value_counts())
    print("\nSample rows:")
    print(final_df.head())


if __name__ == "__main__":
    prepare_products()