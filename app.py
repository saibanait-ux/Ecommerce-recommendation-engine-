import sys
from pathlib import Path

import pandas as pd
import streamlit as st


# --------------------------------------------------
# 1. PROJECT CONFIGURATION
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent

if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

st.set_page_config(
    page_title="E-Commerce Recommendation Engine",
    page_icon="🛍️",
    layout="wide",
    initial_sidebar_state="expanded"
)


# --------------------------------------------------
# 2. CUSTOM STYLING
# --------------------------------------------------

st.markdown("""
<style>
    .main-title {
        font-size: 32px;
        font-weight: 750;
        color: #173B68;
        margin-bottom: 5px;
    }

    .subtitle {
        color: #64748b;
        font-size: 15px;
        margin-bottom: 25px;
    }

    .product-card {
        padding: 18px;
        border: 1px solid #dbe3ef;
        border-radius: 12px;
        margin-bottom: 12px;
        background-color: #ffffff;
    }

    .product-name {
        font-size: 19px;
        font-weight: 700;
        color: #173B68;
    }

    .product-info {
        color: #475569;
        font-size: 14px;
    }

    .section-heading {
        color: #173B68;
        font-size: 22px;
        font-weight: 700;
    }
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# 3. LOAD DATA AND RECOMMENDATION ENGINE
# --------------------------------------------------

@st.cache_resource
def initialize_engine():

    from core.data_loader import load_data
    from core.recommender import RecommendationEngine

    events, items = load_data()

    engine = RecommendationEngine(events, items)

    return events, items, engine


# --------------------------------------------------
# 4. LOAD APPLICATION DATA
# --------------------------------------------------

try:
    events, items, engine = initialize_engine()

except Exception as error:

    st.error("The recommendation engine could not be initialized.")

    st.write("Please check the following:")
    st.write("- Your core folder and Python files.")
    st.write("- Your data/events.csv and data/items.csv files.")
    st.write("- Your requirements.txt dependencies.")

    with st.expander("Technical error details"):
        st.code(str(error))

    st.stop()


# --------------------------------------------------
# 5. DATA PREPARATION
# --------------------------------------------------

required_event_columns = {
    "user_id", "item_id", "event", "ts"
}

required_item_columns = {
    "item_id", "title", "category", "brand", "price"
}

if not required_event_columns.issubset(events.columns):
    st.error("Events data is missing required columns.")
    st.stop()

if not required_item_columns.issubset(items.columns):
    st.error("Product catalogue is missing required columns.")
    st.stop()

if events.empty or items.empty:
    st.error("Your event data or product catalogue is empty.")
    st.stop()

events = events.copy()
items = items.copy()

events["user_id"] = events["user_id"].astype(str)
events["item_id"] = events["item_id"].astype(str)
items["item_id"] = items["item_id"].astype(str)

user_ids = sorted(events["user_id"].dropna().unique().tolist())

item_options = sorted(items["item_id"].dropna().unique().tolist())

categories = sorted(
    items["category"].dropna().astype(str).unique().tolist()
)

product_lookup = items.set_index("item_id").to_dict("index")


# --------------------------------------------------
# 6. HEADER
# --------------------------------------------------

st.markdown(
    '<div class="main-title">🛍️ E-Commerce Product Recommendation Engine</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Discover personalized products using hybrid recommendation techniques.'
    '</div>',
    unsafe_allow_html=True
)

# --------------------------------------------------
# 7. DASHBOARD METRICS
# --------------------------------------------------

col1, col2, col3 = st.columns(3)

col1.metric("Total Products", len(items))
col2.metric("Total Users", len(user_ids))
col3.metric("Total Interactions", len(events))

st.divider()


# --------------------------------------------------
# 8. SIDEBAR CONTROLS
# --------------------------------------------------

st.sidebar.title("Recommendation Settings")

st.sidebar.write("Configure your recommendation request.")

selected_user = st.sidebar.selectbox(
    "Select User",
    options=user_ids
)

recent_item = st.sidebar.selectbox(
    "Recently Viewed Product",
    options=["None"] + item_options,
    format_func=lambda x: (
        "No recent product" if x == "None"
        else f"{x} - {product_lookup.get(x, {}).get('title', x)}"
    )
)

selected_category = st.sidebar.selectbox(
    "Product Category",
    options=["All Categories"] + categories
)

number_of_recommendations = st.sidebar.slider(
    "Number of Recommendations",
    min_value=1,
    max_value=10,
    value=5
)

explore = st.sidebar.checkbox(
    "Enable Exploration",
    value=False,
    help="Allow the recommendation engine to include exploratory products."
)


# --------------------------------------------------
# 9. GENERATE RECOMMENDATIONS
# --------------------------------------------------

st.markdown(
    '<div class="section-heading">Personalized Recommendations</div>',
    unsafe_allow_html=True
)

st.write(
    "Generate product suggestions based on user activity and product similarity."
)

if st.button(
    "Generate Recommendations",
    type="primary",
    use_container_width=True
):

    try:

        with st.spinner("Generating personalized recommendations..."):

            recommendations = engine.recommend(
                user_id=selected_user,
                recent_item=(
                    None if recent_item == "None"
                    else recent_item
                ),
                category=(
                    None if selected_category == "All Categories"
                    else selected_category
                ),
                k=number_of_recommendations,
                explore=explore
            )

        if not recommendations:

            st.warning(
                "No recommendations found. Try another user or category."
            )

        else:

            st.success(
                f"{len(recommendations)} recommendations generated successfully!"
            )

            for index, product in enumerate(recommendations, start=1):

                if isinstance(product, dict):

                    product_id = str(product.get("item_id", "Unknown"))

                    title = product.get(
                        "title",
                        product.get("name", product_id)
                    )

                    category = product.get("category", "Not available")
                    brand = product.get("brand", "Not available")
                    price = product.get("price", "Not available")
                    score = product.get("score", None)

                else:

                    product_id = str(product)

                    details = product_lookup.get(product_id, {})

                    title = details.get("title", product_id)
                    category = details.get("category", "Not available")
                    brand = details.get("brand", "Not available")
                    price = details.get("price", "Not available")
                    score = None

                with st.container(border=True):

                    st.subheader(f"{index}. {title}")

                    left, middle, right = st.columns(3)

                    left.write(f"**Product ID:** {product_id}")
                    middle.write(f"**Category:** {category}")
                    right.write(f"**Brand:** {brand}")

                    if price != "Not available":
                        st.write(f"**Price:** ₹{price}")

                    if score is not None:
                        st.caption(f"Recommendation score: {score}")

    except Exception as error:

        st.error("Unable to generate recommendations.")

        with st.expander("Technical error details"):
            st.code(str(error))


# --------------------------------------------------
# 10. PRODUCT CATALOGUE
# --------------------------------------------------

st.divider()

st.markdown(
    '<div class="section-heading">Product Catalogue</div>',
    unsafe_allow_html=True
)

st.write("Explore the products available in the recommendation system.")

catalogue_search = st.text_input(
    "Search products",
    placeholder="Enter product name, brand or category..."
)

display_items = items.copy()

if catalogue_search:

    search = catalogue_search.lower()

    searchable_columns = [
        "title", "brand", "category", "item_id"
    ]

    mask = pd.Series(False, index=display_items.index)

    for column in searchable_columns:

        mask |= (
            display_items[column]
            .fillna("")
            .astype(str)
            .str.lower()
            .str.contains(search, regex=False)
        )

    display_items = display_items[mask]

st.dataframe(
    display_items,
    use_container_width=True,
    hide_index=True
)


# --------------------------------------------------
# 11. FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "E-Commerce Product Recommendation Engine | "
    "Hybrid Recommendation System | Built with Python and Streamlit"
)
