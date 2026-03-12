import streamlit as st
import requests
import pandas as pd

API_URL = "http://localhost:8000"

st.set_page_config(page_title="Aero Store", layout="wide")

# ---------------- CSS ----------------
st.markdown("""
<style>

.stApp{
background:#eaeded;
font-family:Arial;
}

.top-nav{
background:#131921;
color:white;
padding:12px 24px;
display:flex;
justify-content:space-between;
}

.brand-name{
font-size:28px;
font-weight:700;
}

.hero{
margin:16px 24px;
padding:30px;
border-radius:18px;
background:linear-gradient(120deg,#003893,#164fa5,#d92332);
color:white;
}

.product-card{
background:white;
padding:14px;
border-radius:12px;
border:1px solid #ddd;
margin-bottom:20px;
}

.product-title{
font-weight:700;
}

.product-price{
color:#b12704;
font-weight:700;
}

.footer{
background:#131a22;
color:white;
margin-top:40px;
padding:40px;
}

.footer-container{
display:flex;
justify-content:space-around;
}

.footer-title{
font-weight:700;
margin-bottom:10px;
}

.footer-link{
font-size:13px;
margin:4px 0;
color:#ddd;
}

.footer-bottom{
text-align:center;
border-top:1px solid #444;
margin-top:20px;
padding-top:10px;
font-size:12px;
}

</style>
""", unsafe_allow_html=True)

# ---------------- NAVBAR ----------------
st.markdown("""
<div class="top-nav">
<div class="brand-name">aero</div>
<div>🇳🇵 Nepal</div>
</div>
""", unsafe_allow_html=True)

# ---------------- HERO ----------------
st.markdown("""
<div class="hero">
<h2>Discover electronics with Aero</h2>
Find electronics and get AI product recommendations instantly.
</div>
""", unsafe_allow_html=True)

# ---------------- FETCH PRODUCTS ----------------
@st.cache_data
def fetch_products():
    r = requests.get(f"{API_URL}/products")
    return r.json()["products"]

products = fetch_products()
df = pd.DataFrame(products)

# ---------------- FILTER SECTION ----------------

st.subheader("Browse Products")

categories = ["All"] + sorted(df["category"].unique())

c1,c2,c3,c4 = st.columns(4)

with c1:
    category = st.selectbox("Category", categories)

with c2:
    min_price = st.number_input("Min Price",0,100000,0)

with c3:
    max_price = st.number_input("Max Price",0,100000,50000)

with c4:
    sort_option = st.selectbox(
        "Sort By",
        ["Featured","Price Low→High","Price High→Low","Rating High→Low"]
    )

# ---------------- FILTER LOGIC ----------------

filtered = df.copy()

if category != "All":
    filtered = filtered[filtered["category"] == category]

filtered = filtered[
    (filtered["price"] >= min_price) &
    (filtered["price"] <= max_price)
]

if sort_option == "Price Low→High":
    filtered = filtered.sort_values("price")

elif sort_option == "Price High→Low":
    filtered = filtered.sort_values("price", ascending=False)

elif sort_option == "Rating High→Low":
    filtered = filtered.sort_values("rating", ascending=False)

filtered = filtered.head(10)

# ---------------- PRODUCT GRID ----------------

st.subheader("Products")

if filtered.empty:
    st.warning("No products found.")
else:

    for i in range(0,len(filtered),4):

        cols = st.columns(4)
        chunk = filtered.iloc[i:i+4]

        for col,(_,row) in zip(cols,chunk.iterrows()):

            with col:

                st.markdown('<div class="product-card">', unsafe_allow_html=True)

                st.image(row["image"],width=200)

                st.markdown(
                    f"<div class='product-title'>{row['name']}</div>",
                    unsafe_allow_html=True
                )

                st.write("Brand:",row["brand"])

                st.markdown(
                    f"<div class='product-price'>₹{row['price']}</div>",
                    unsafe_allow_html=True
                )

                st.write("⭐",row["rating"])

                st.markdown("</div>",unsafe_allow_html=True)

# ---------------- AUTO RECOMMEND ----------------

if not filtered.empty:

    st.subheader("Recommended Products")

    best_product = filtered.sort_values(
        "rating",
        ascending=False
    ).iloc[0]

    product_id = best_product["product_id"]

    rec = requests.get(
        f"{API_URL}/recommend/{product_id}"
    )

    rec_products = rec.json()[:5]

    for i in range(0,len(rec_products),4):

        cols = st.columns(4)
        chunk = rec_products[i:i+4]

        for col,row in zip(cols,chunk):

            with col:

                st.markdown('<div class="product-card">', unsafe_allow_html=True)

                st.image(row["image"],width=200)

                st.markdown(
                    f"<div class='product-title'>{row['name']}</div>",
                    unsafe_allow_html=True
                )

                st.write("Brand:",row["brand"])

                st.markdown(
                    f"<div class='product-price'>₹{row['price']}</div>",
                    unsafe_allow_html=True
                )

                st.write("⭐",row["rating"])

                st.markdown("</div>",unsafe_allow_html=True)

# ---------------- FOOTER ----------------

st.markdown("""

<div class="footer">

<div class="footer-container">

<div>
<div class="footer-title">Get to Know Us</div>
<div class="footer-link">About Aero</div>
<div class="footer-link">Careers</div>
<div class="footer-link">Press Releases</div>
</div>

<div>
<div class="footer-title">Make Money with Us</div>
<div class="footer-link">Sell products</div>
<div class="footer-link">Affiliate Program</div>
<div class="footer-link">Advertise Products</div>
</div>

<div>
<div class="footer-title">Payment Products</div>
<div class="footer-link">Aero Business Card</div>
<div class="footer-link">Shop with Points</div>
<div class="footer-link">Reload Balance</div>
</div>

<div>
<div class="footer-title">Let Us Help You</div>
<div class="footer-link">Your Account</div>
<div class="footer-link">Your Orders</div>
<div class="footer-link">Returns</div>
<div class="footer-link">Help</div>
</div>

</div>

<div class="footer-bottom">
© 2026 Aero Electronics • AI Recommendation Demo
</div>

</div>

""",unsafe_allow_html=True)