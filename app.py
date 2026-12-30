
import html

import pandas as pd
import streamlit as st


# =========================================================
# 1. PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="ShopSmart | Recommendation Engine",
    page_icon="🛍️",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =========================================================
# 2. CUSTOM DESIGN
# =========================================================

st.markdown("""
<style>

.stApp {
    background: #f5f7fb;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1250px;
}

.hero {
    background: linear-gradient(120deg, #102a56, #2563eb);
    padding: 32px 28px;
    border-radius: 18px;
    color: white;
    margin-bottom: 25px;
}

.hero h1 {
    color: white;
    font-size: 30px;
    font-weight: 800;
    margin-bottom: 8px;
}

.hero p {
    color: #dbeafe;
    font-size: 15px;
    margin-bottom: 0;
}

.metric-card {
    background: white;
    padding: 20px;
    border-radius: 14px;
    border: 1px solid #e5eaf2;
    box-shadow: 0 3px 12px rgba(15, 23, 42, 0.04);
}

.metric-label {
    color: #64748b;
    font-size: 13px;
    font-weight: 600;
}

.metric-value {
    color: #102a56;
    font-size: 27px;
    font-weight: 750;
    margin-top: 5px;
}

.product-card {
    background: white;
    padding: 20px;
    border-radius: 14px;
    border: 1px solid #e2e8f0;
    margin-bottom: 14px;
    box-shadow: 0 3px 12px rgba(15, 23, 42, 0.035);
}

.product-card h3 {
    color: #173b68;
    font-size: 19px;
    margin-bottom: 12px;
}

.product-meta {
    color: #64748b;
    font-size: 13px;
    margin-bottom: 7px;
}

.product-price {
    color: #15803d;
    font-size: 20px;
    font-weight: 750;
    margin-top: 12px;
}

.section-heading {
    color: #173b68;
    font-size: 23px;
    font-weight: 750;
    margin-bottom: 5px;
}

.section-description {
    color: #64748b;
    font-size: 14px;
    margin-bottom: 18px;
}

div[data-testid="stSidebar"] {
    background: #ffffff;
}

div[data-testid="stMetric"] {
    background: white;
    padding: 16px;
    border-radius: 12px;
    border: 1px solid #e5eaf2;
}

.stButton button {
    border-radius: 9px;
    font-weight: 650;
    min-height: 43px;
}

@media (max-width: 640px) {

    .hero {
        padding: 22px 18px;
    }

    .hero h1 {
        font-size: 24px;
    }

    .block-container {
        padding-left: 1rem;
        padding-right: 1rem;
    }

}

</style>
""", unsafe_allow_html=True)


# =========================================================
# 3. LOAD RECOMMENDATION ENGINE
# =========================================================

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

    st.error("Unable to initialize the recommendation engine.")

    st.write(
        "Please check your data files, dependencies and core modules."
    )

    with st.expander("Technical error details"):

        st.exception(error)

    st.stop()


# =========================================================
# 4. DATA VALIDATION
# =========================================================

required_events = {
    "user_id",
    "item_id",
    "event",
    "ts"
}

required_items = {
    "item_id",
    "title",
    "category",
    "brand",
    "price"
}

if not required_events.issubset(events.columns):

    st.error("Events CSV is missing required columns.")
    st.stop()


if not required_items.issubset(items.columns):

    st.error("Items CSV is missing required columns.")
    st.stop()


if events.empty or items.empty:

    st.error("Your dataset is empty.")
    st.stop()


events = events.copy()
items = items.copy()

events["user_id"] = events["user_id"].astype(str)
events["item_id"] = events["item_id"].astype(str)

items["item_id"] = items["item_id"].astype(str)

items["title"] = items["title"].fillna("Unknown Product")
items["category"] = items["category"].fillna("Unknown")
items["brand"] = items["brand"].fillna("Unknown")

users = sorted(
    events["user_id"].dropna().unique().tolist()
)

product_ids = sorted(
    items["item_id"].dropna().unique().tolist()
)

categories = sorted(
    items["category"].astype(str).unique().tolist()
)

product_lookup = items.set_index("item_id").to_dict("index")


# =========================================================
# 5. HELPER FUNCTIONS
# =========================================================

def safe_price(value):

    try:

        if pd.isna(value):
            return "Price unavailable"

        return f"₹{float(value):,.2f}"

    except (ValueError, TypeError):

        return "Price unavailable"


def safe_text(value):

    if pd.isna(value):
        return "Unknown"

    return html.escape(str(value))


def product_label(item_id):

    if item_id == "None":
        return "No recently viewed product"

    product = product_lookup.get(item_id, {})

    title = product.get("title", "Unknown Product")

    return f"{title} ({item_id})"


# =========================================================
# 6. HERO SECTION
# =========================================================

st.markdown("""
<div class="hero">

    <h1>🛍️ ShopSmart Recommendation Engine</h1>

    <p>
        Intelligent product discovery powered by hybrid recommendation
        techniques and personalized customer insights.
    </p>

</div>
""", unsafe_allow_html=True)


# =========================================================
# 7. DASHBOARD OVERVIEW
# =========================================================

st.markdown(
    '<div class="section-heading">Dashboard Overview</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="section-description">'
    'A snapshot of your recommendation system data.'
    '</div>',
    unsafe_allow_html=True
)

m1, m2, m3 = st.columns(3)

metrics = [
    (m1, "TOTAL PRODUCTS", len(items)),
    (m2, "TOTAL CUSTOMERS", len(users)),
    (m3, "TOTAL INTERACTIONS", len(events))
]

for col, label, value in metrics:

    with col:

        st.markdown(f"""
        <div class="metric-card">

            <div class="metric-label">{label}</div>

            <div class="metric-value">{value:,}</div>

        </div>
        """, unsafe_allow_html=True)


st.write("")
st.divider()


# =========================================================
# 8. SIDEBAR SETTINGS
# =========================================================

st.sidebar.markdown("## ⚙️ Recommendation Centre")

st.sidebar.caption(
    "Configure your recommendation experience."
)

selected_user = st.sidebar.selectbox(
    "Select Customer",
    ["New Visitor"] + users
)

recent_options = ["None"] + product_ids

recent_item = st.sidebar.selectbox(
    "Recently Viewed Product",
    recent_options,
    format_func=product_label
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
    value=False,
    help="Allow exploratory product suggestions."
)

st.sidebar.divider()

st.sidebar.caption(
    "Powered by Python, Pandas, Scikit-learn and Streamlit."
)


# =========================================================
# 9. MAIN TABS
# =========================================================

tab1, tab2, tab3 = st.tabs([
    "🎯 Recommendations",
    "📦 Product Catalogue",
    "📊 Analytics"
])


# =========================================================
# 10. PERSONALIZED RECOMMENDATIONS
# =========================================================

with tab1:

    st.markdown(
        '<div class="section-heading">'
        'Personalized For You'
        '</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-description">'
        'Discover products selected using customer activity '
        'and product similarity.'
        '</div>',
        unsafe_allow_html=True
    )

    generate = st.button(
        "✨ Generate Recommendations",
        type="primary",
        use_container_width=True
    )

    if generate:

        # Clear previous results before generating new ones.
        st.session_state.pop("recommendations", None)

        try:

            with st.spinner(
                "Finding the best products for you..."
            ):

                recommendations = engine.recommend(

                    user_id=(
                        "__new_visitor__"
                        if selected_user == "New Visitor"
                        else selected_user
                    ),

                    recent_item=(
                        None
                        if recent_item == "None"
                        else recent_item
                    ),

                    category=(
                        None
                        if selected_category == "All Categories"
                        else selected_category
                    ),

                    k=recommendation_count,

                    explore=explore
                )

            st.session_state["recommendations"] = recommendations

        except Exception as error:

            st.error("Recommendation generation failed.")

            with st.expander("Technical error details"):

                st.exception(error)


    # Display recommendation results.

    if "recommendations" in st.session_state:

        recommendations = st.session_state["recommendations"]

        if not recommendations:

            st.warning(
                "No recommendations available. "
                "Try changing the selected preferences."
            )

        else:

            st.success(
                f"{len(recommendations)} products recommended successfully."
            )

            for index, product in enumerate(
                recommendations,
                start=1
            ):

                product_id = safe_text(product.get("item_id"))
                title = safe_text(product.get("title"))
                category = safe_text(product.get("category"))
                brand = safe_text(product.get("brand"))

                price = safe_price(product.get("price"))

                st.markdown(f"""
                <div class="product-card">

                    <h3>
                        {index:02d} &nbsp; {title}
                    </h3>

                    <div class="product-meta">

                        <b>Product ID:</b> {product_id}

                        &nbsp;&nbsp; | &nbsp;&nbsp;

                        <b>Category:</b> {category}

                    </div>

                    <div class="product-meta">

                        <b>Brand:</b> {brand}

                    </div>

                    <div class="product-price">

                        {price}

                    </div>

                </div>
                """, unsafe_allow_html=True)


# =========================================================
# 11. PRODUCT CATALOGUE
# =========================================================

with tab2:

    st.markdown(
        '<div class="section-heading">'
        'Explore Products'
        '</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-description">'
        'Browse and search the available product catalogue.'
        '</div>',
        unsafe_allow_html=True
    )

    search = st.text_input(
        "🔍 Search Products",
        placeholder="Search by product, brand or category..."
    )

    catalogue = items.copy()

    if search:

        mask = pd.Series(
            False,
            index=catalogue.index
        )

        for column in [
            "title",
            "brand",
            "category",
            "item_id"
        ]:

            mask |= (
                catalogue[column]
                .fillna("")
                .astype(str)
                .str.contains(
                    search,
                    case=False,
                    regex=False
                )
            )

        catalogue = catalogue[mask]

    st.caption(
        f"{len(catalogue)} products found."
    )

    st.dataframe(
        catalogue,
        use_container_width=True,
        hide_index=True
    )


# =========================================================
# 12. PRODUCT ANALYTICS
# =========================================================

with tab3:

    st.markdown(
        '<div class="section-heading">'
        'Product Insights'
        '</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-description">'
        'Understand the composition of your product catalogue '
        'and customer interactions.'
        '</div>',
        unsafe_allow_html=True
    )

    # Category distribution

    st.subheader("📊 Products by Category")

    category_counts = (
        items["category"]
        .value_counts()
    )

    st.bar_chart(category_counts)

    st.divider()

    # Brand distribution

    st.subheader("🏷️ Brand Distribution")

    brand_counts = (
        items["brand"]
        .value_counts()
    )

    st.bar_chart(brand_counts)

    st.divider()

    # Event distribution

    st.subheader("👥 Customer Interaction Types")

    event_counts = (
        events["event"]
        .fillna("Unknown")
        .value_counts()
    )

    st.bar_chart(event_counts)


# =========================================================
# 13. FOOTER
# =========================================================

st.divider()

st.markdown("""
<div style="
    text-align:center;
    padding:18px;
    color:#64748b;
">

    <b>ShopSmart Recommendation Engine</b>

    <br>

    Hybrid Recommendations • Product Discovery • Customer Insights

    <br><br>

    Built with Python, Pandas, Scikit-learn and Streamlit

</div>
""", unsafe_allow_html=True)
