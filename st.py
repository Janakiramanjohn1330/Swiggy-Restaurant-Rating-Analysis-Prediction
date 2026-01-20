import streamlit as st
import pandas as pd
import base64
from sklearn.metrics.pairwise import cosine_similarity

# -------------------------------------------------
# PAGE CONFIG
# -------------------------------------------------
st.set_page_config(
    page_title="Dishora 🍽️",
    layout="wide"
)

# -------------------------------------------------
# BACKGROUND IMAGE (NORMAL VISIBILITY)
# -------------------------------------------------
def set_bg(image_path):
    with open(image_path, "rb") as img:
        encoded = base64.b64encode(img.read()).decode()

    st.markdown(
        f"""
        <style>
        /* Background image */
        .stApp {{
            background-image: url("data:image/jpg;base64,{encoded}");
            background-size: cover;
            background-position: center;
            background-attachment: fixed;
        }}

        /* NORMAL overlay */
        .stApp::before {{
            content: "";
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: rgba(255, 255, 255, 0.85); /* NORMAL */
            z-index: 0;
        }}

        /* Keep content above overlay */
        .stApp > div {{
            position: relative;
            z-index: 1;
        }}

        /* Food cards */
        .food-card {{
            background-color: rgba(255, 255, 255, 0.95);
            padding: 16px;
            border-radius: 14px;
            margin-bottom: 15px;
            color: black;
            box-shadow: 0 6px 14px rgba(0,0,0,0.15);
        }}
        </style>
        """,
        unsafe_allow_html=True
    )

# 👉 Place image in same folder
set_bg("foods.jpg")

# -------------------------------------------------
# LOAD DATA
# -------------------------------------------------
@st.cache_data
def load_data():
    original = pd.read_csv("swiggy.csv")
    encoded = pd.read_csv("swiggy_encoded_scaled_for_streamlit.csv")
    return original, encoded

original_df, encoded_df = load_data()

# -------------------------------------------------
# SIMILARITY MATRIX
# -------------------------------------------------
restaurant_names = encoded_df["Restaurant"]
features = encoded_df.drop(columns=["Restaurant"])
similarity_matrix = cosine_similarity(features)

# -------------------------------------------------
# TITLE
# -------------------------------------------------
st.markdown(
    """
    <h1 style="color:black;">🍽️ FoodieFinder</h1>
    <p style="color:black; font-size:18px;">
    Discover restaurants that match your cravings, budget, and taste.
    </p>
    """,
    unsafe_allow_html=True
)

st.markdown("---")

# -------------------------------------------------
# SIDEBAR FILTERS
# -------------------------------------------------
st.sidebar.header("🍕 Your Preferences")

food_input = st.sidebar.text_input(
    "Food type",
    placeholder="Biryani, Pizza, Chinese..."
)

price_range = st.sidebar.slider(
    "Price Range (₹)",
    min_value=0,
    max_value=2500,
    value=(100, 800)
)

min_rating = st.sidebar.slider(
    "Minimum Rating",
    min_value=2.0,
    max_value=5.0,
    value=3.5,
    step=0.1
)

top_n = st.sidebar.selectbox(
    "Number of recommendations",
    [5, 10]
)

# -------------------------------------------------
# FILTER DATA
# -------------------------------------------------
filtered_df = original_df[
    (original_df["Price"].between(price_range[0], price_range[1])) &
    (original_df["Avg ratings"] >= min_rating)
]

if food_input:
    filtered_df = filtered_df[
        filtered_df["Food type"].str.contains(food_input, case=False, na=False)
    ]

# -------------------------------------------------
# RECOMMENDATION FUNCTION
# -------------------------------------------------
def recommend_restaurants(base_restaurant, top_n=5):
    idx = restaurant_names[restaurant_names == base_restaurant].index[0]
    scores = list(enumerate(similarity_matrix[idx]))
    scores = sorted(scores, key=lambda x: x[1], reverse=True)
    indices = [i[0] for i in scores[1:top_n+1]]
    return restaurant_names.iloc[indices]

# -------------------------------------------------
# BUTTON ACTION
# -------------------------------------------------
if st.button("🍽️ Find My Food"):
    if filtered_df.empty:
        st.warning("❌ No restaurants found. Try adjusting filters.")
    else:
        base_restaurant = filtered_df.iloc[0]["Restaurant"]
        recommendations = recommend_restaurants(base_restaurant, top_n)

        st.subheader("✅ Recommended Restaurants")

        for r in recommendations:
            row = original_df[original_df["Restaurant"] == r].iloc[0]

            st.markdown(
                f"""
                <div class="food-card">
                    <h3>🍴 {row['Restaurant']}</h3>
                    ⭐ Rating: {row['Avg ratings']}<br>
                    💰 Price: ₹{int(row['Price'])}<br>
                    🍕 Cuisine: {row['Food type']}
                </div>
                """,
                unsafe_allow_html=True
            )
