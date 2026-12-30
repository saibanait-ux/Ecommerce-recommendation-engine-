
from pathlib import Path

import streamlit as st
import pandas as pd


# ---------------------------------------
# 1. PAGE CONFIGURATION
# ---------------------------------------

st.set_page_config(
    page_title="E-Commerce Recommendation Engine",
    page_icon="🛍️",
    layout="wide"
)

BASE_DIR = Path(__file__).resolve().parent


# ---------------------------------------
# 2. CUSTOM DESIGN
# ---------------------------------------

st.markdown("""
<style>
.main-header {
    font-size: 30px;
    font-weight: 800;
    color: #2563EB;
}
.sub-header {
    color: #64748b;
    font-size: 15px;
}
div[data-testid="stMetric"] {
    background: #f1f5f9;
    padding: 15px;
    border-radius: 12px;
}
</style>
""", unsafe_allow_html=True)


# ---------------------------------------
# 3. LOAD RECOMMENDATION ENGINE
# ---------------------------------------

@st.cache_resource
def load_engine():

    from core.data_loader import load_data
    from core.recommender import RecommendationEngine

    events, items = load_data()

    engine = RecommendationEngine(events, items)

    return events, items, engine


try:
    events, items, engine = load_engine()

except Exception as error:

    st.error("Unable to load the recommendation engine.")

    st.write("Please check your data files and core modules.")

    with st.expander("Technical error"):
        st.exception(error)

    st.stop()


# ---------------------------------------
# 4. HEADER
# ---------------------------------------

st.markdown(
    '<div class="main-header">🛍️ E-Commerce Product Recommendation Engine</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="sub-header">'
    'Discover personalized products using hybrid recommendation techniques.'
    '</div>',
    unsafe_allow_html=True
)

st.write("")


# ---------------------------------------
# 5. DASHBOARD METRICS
# ---------------------------------------

col1, col2, col3 = st.columns(3)

col1.metric("Total Products", len(items))

col2.metric(
    "Total Users",
    events["user_id"].nunique()
)

col3.metric(
    "Total Interactions",
    len(events)
)

st.divider()


# ---------------------------------------
# 6. SIDEBAR SETTINGS
# ---------------------------------------

st.sidebar.title("⚙️ Recommendation Settings")

user_ids = sorted(
    events["user_id"].dropna().astype(str).unique().tolist()
)

user_options = ["New Visitor"] + user_ids

selected_user = st.sidebar.selectbox(
    "Select Customer",
    user_options
)

product_ids = sorted(
    items["item_id"].dropna().astype(str).unique().tolist()
)

recent_options = ["None"] + product_ids

product_lookup = items.set_index("item_id")

def product_label(item_id):

    if item_id == "None":
        return "No recently viewed product"

    title = product_lookup.loc[item_id, "title"]

    return f"{title} ({item_id})"


recent_item = st.sidebar.selectbox(
    "Recently Viewed Product",
    recent_options,
    format_func=product_label
)

categories = sorted(
    items["category"].dropna().astype(str).unique().tolist()
)

selected_category = st.sidebar.selectbox(
    "Preferred Category",
    ["All Categories"] + categories
)

recommendation_count = st.sidebar.slider(
    "Number of Recommendations",
    min_value=1,
    max_value=10,
    value=5
)

explore = st.sidebar.checkbox(
    "Enable Exploration",
    value=False
)


# ---------------------------------------
# 7. GENERATE RECOMMENDATIONS
# ---------------------------------------

st.subheader("🎯 Personalized Recommendations")

st.write(
    "Select customer preferences and generate product suggestions."
)

if st.button(
    "Generate Recommendations",
    type="primary",
    use_container_width=True
):

    try:

        with st.spinner("Generating recommendations..."):

            recommendations = engine.recommend(
                user_id=(
                    "__new_visitor__"
                    if selected_user == "New Visitor"
                    else selected_user
                ),
                recent_item=(
                    None if recent_item == "None"
                    else recent_item
                ),
                category=(
                    None if selected_category == "All Categories"
                    else selected_category
                ),
                k=recommendation_count,
                explore=explore
            )

        st.session_state["recommendations"] = recommendations

    except Exception as error:

        st.error("Recommendation generation failed.")

        with st.expander("Technical error"):
            st.exception(error)


# ---------------------------------------
# 8. DISPLAY RECOMMENDATIONS
# ---------------------------------------

if "recommendations" in st.session_state:

    recommendations = st.session_state["recommendations"]

    if not recommendations:

        st.warning(
            "No recommendations available. Try different settings."
        )

    else:

        st.success(
            f"{len(recommendations)} products recommended."
        )

        for index, product in enumerate(
            recommendations,
            start=1
        ):

            with st.container(border=True):

                st.subheader(
                    f"{index}. {product['title']}"
                )

                c1, c2, c3 = st.columns(3)

                c1.write(
                    f"**Product ID:** {product['item_id']}"
                )

                c2.write(
                    f"**Category:** {product['category']}"
                )

                c3.write(
                    f"**Brand:** {product['brand']}"
                )

                st.write(
                    f"**Price:** ₹{product['price']:,.2f}"
                )


# ---------------------------------------
# 9. PRODUCT CATALOGUE
# ---------------------------------------

st.divider()

st.subheader("📦 Product Catalogue")

search = st.text_input(
    "Search products",
    placeholder="Search by product, brand or category..."
)

catalogue = items.copy()

if search:

    mask = (
        catalogue.astype(str)
        .apply(
            lambda column: column.str.contains(
                search,
                case=False,
                na=False,
                regex=False
            )
        )
        .any(axis=1)
    )

    catalogue = catalogue[mask]

st.dataframe(
    catalogue,
    use_container_width=True,
    hide_index=True
)


# ---------------------------------------
# 10. FOOTER
# ---------------------------------------

st.divider()

st.caption(
    "E-Commerce Product Recommendation Engine | "
    "Python • Pandas • Scikit-learn • Streamlit"
)
