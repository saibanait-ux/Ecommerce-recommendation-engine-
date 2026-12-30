from pathlib import Path
import html

import pandas as pd
import streamlit as st


# =========================================================
# 1. PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="ShopSmart | AI Recommendation Engine",
    page_icon="🛍️",
    layout="wide",
    initial_sidebar_state="expanded"
)

BASE_DIR = Path(__file__).resolve().parent


# =========================================================
# 2. PROFESSIONAL UI DESIGN
# =========================================================

st.markdown("""
<style>
.stApp {
    background-color: #f4f7fc;
}

.block-container {
    max-width: 1350px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

.hero {
    background: linear-gradient(120deg, #102a56, #2563eb);
    padding: 32px;
    border-radius: 18px;
    color: white;
    margin-bottom: 25px;
}

.hero h1 {
    color: white;
    font-size: 30px;
    font-weight: 800;
}

.hero p {
    color: #dbeafe;
    font-size: 15px;
}

.section-title {
    color: #173b68;
    font-size: 23px;
    font-weight: 800;
}

.section-subtitle {
    color: #64748b;
    font-size: 14px;
    margin-bottom: 18px;
}

.metric-card {
    background: white;
    border: 1px solid #e2e8f0;
    padding: 20px;
    border-radius: 14px;
    box-shadow: 0 3px 12px rgba(15,23,42,0.04);
}

.metric-label {
    color: #64748b;
    font-size: 12px;
    font-weight: 700;
}

.metric-value {
    color: #102a56;
    font-size: 28px;
    font-weight: 800;
    margin-top: 6px;
}

.product-card {
    background: white;
    border: 1px solid #dbe4f0;
    border-radius: 15px;
    padding: 18px;
    margin-bottom: 14px;
    min-height: 225px;
    box-shadow: 0 3px 12px rgba(15,23,42,0.04);
}

.product-icon {
    background: #eff6ff;
    border-radius: 12px;
    text-align: center;
    padding: 17px;
    font-size: 35px;
    margin-bottom: 12px;
}

.product-name {
    color: #173b68;
    font-size: 18px;
    font-weight: 800;
}

.product-info {
    color: #64748b;
    font-size: 13px;
    margin-top: 7px;
}

.product-price {
    color: #15803d;
    font-size: 20px;
    font-weight: 800;
    margin-top: 13px;
}

div[data-testid="stMetric"] {
    background: white;
    border: 1px solid #e2e8f0;
    padding: 14px;
    border-radius: 12px;
}

div[data-testid="stSidebar"] {
    background: white;
}

.stButton button {
    border-radius: 10px;
    font-weight: 700;
    min-height: 44px;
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

    st.error("Unable to initialize ShopSmart.")

    st.write(
        "Please check your data files, core modules "
        "and requirements.txt."
    )

    with st.expander("Technical error"):
        st.exception(error)

    st.stop()


# =========================================================
# 4. VALIDATE DATA
# =========================================================

required_events = {
    "user_id", "item_id", "event", "ts"
}

required_items = {
    "item_id", "title", "category",
    "brand", "price", "desc_text", "tags"
}

if not required_events.issubset(events.columns):
    st.error("Required columns are missing from events.csv.")
    st.stop()

if not required_items.issubset(items.columns):
    st.error("Required columns are missing from items.csv.")
    st.stop()

if events.empty or items.empty:
    st.error("Your dataset is empty.")
    st.stop()

events = events.copy()
items = items.copy()

for column in ["user_id", "item_id", "event"]:
    events[column] = events[column].fillna("").astype(str)

for column in [
    "item_id", "title", "category",
    "brand", "desc_text", "tags"
]:
    items[column] = items[column].fillna("").astype(str)

items["price"] = pd.to_numeric(
    items["price"],
    errors="coerce"
).fillna(0)

if items["item_id"].duplicated().any():
    st.error("Duplicate product IDs found.")
    st.stop()

users = sorted(
    events["user_id"].unique().tolist()
)

product_ids = sorted(
    items["item_id"].unique().tolist()
)

categories = sorted(
    items["category"].unique().tolist()
)

product_lookup = (
    items.set_index("item_id").to_dict("index")
)


# =========================================================
# 5. HELPER FUNCTIONS
# =========================================================

def format_price(value):

    try:
        return f"₹{float(value):,.2f}"
    except (ValueError, TypeError):
        return "Price unavailable"


def safe_text(value):

    if pd.isna(value):
        return "Not available"

    return html.escape(str(value))


def get_product_icon(category):

    category = str(category).lower()

    if "electronic" in category:
        return "💻"

    if "audio" in category:
        return "🎧"

    if "accessor" in category:
        return "⌨️"

    if "fashion" in category:
        return "👕"

    if "home" in category:
        return "🏠"

    return "🛍️"


def product_label(item_id):

    if item_id == "None":
        return "No recently viewed product"

    product = product_lookup.get(item_id, {})

    return (
        f"{product.get('title', item_id)} "
        f"({item_id})"
    )


# =========================================================
# 6. HERO SECTION
# =========================================================

st.markdown("""
<div class="hero">
    <h1>🛍️ ShopSmart</h1>
    <p>
        Discover products you'll love with intelligent,
        personalized product recommendations.
    </p>
</div>
""", unsafe_allow_html=True)


# =========================================================
# 7. DASHBOARD OVERVIEW
# =========================================================

st.markdown(
    '<div class="section-title">Dashboard Overview</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="section-subtitle">'
    'Your e-commerce recommendation system at a glance.'
    '</div>',
    unsafe_allow_html=True
)

col1, col2, col3 = st.columns(3)

metrics = [
    (col1, "TOTAL PRODUCTS", len(items)),
    (col2, "TOTAL CUSTOMERS", len(users)),
    (col3, "TOTAL INTERACTIONS", len(events))
]

for column, label, value in metrics:

    with column:

        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-label">{label}</div>
                <div class="metric-value">{value:,}</div>
            </div>
            """,
            unsafe_allow_html=True
        )

st.write("")
st.divider()


# =========================================================
# 8. SIDEBAR SETTINGS
# =========================================================

st.sidebar.title("⚙️ Shopping Preferences")

st.sidebar.caption(
    "Customize your recommendation experience."
)

selected_user = st.sidebar.selectbox(
    "Select Customer",
    ["New Visitor"] + users
)

recent_item = st.sidebar.selectbox(
    "Recently Viewed Product",
    ["None"] + product_ids,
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
# 9. MAIN NAVIGATION
# =========================================================

tab_home, tab_catalogue, tab_analytics = st.tabs([
    "🏠 Home",
    "🛍️ Product Catalogue",
    "📊 Analytics"
])


# =========================================================
# 10. PERSONALIZED RECOMMENDATIONS
# =========================================================

with tab_home:

    st.markdown(
        '<div class="section-title">Recommended For You</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-subtitle">'
        'Personalized product suggestions based on customer '
        'activity and product similarity.'
        '</div>',
        unsafe_allow_html=True
    )

    generate = st.button(
        "✨ Generate My Recommendations",
        type="primary",
        use_container_width=True
    )

    if generate:

        try:

            with st.spinner("Finding the best products for you..."):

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

            with st.expander("Technical error"):
                st.exception(error)

    recommendations = st.session_state.get(
        "recommendations", []
    )

    if recommendations:

        st.success(
            f"{len(recommendations)} recommendations generated."
        )

        columns = st.columns(2)

        for index, product in enumerate(recommendations):

            with columns[index % 2]:

                title = safe_text(product.get("title", "Product"))
                item_id = safe_text(product.get("item_id", "N/A"))
                category = safe_text(product.get("category", "Other"))
                brand = safe_text(product.get("brand", "Unknown"))

                price = format_price(
                    product.get("price", 0)
                )

                icon = get_product_icon(category)

                st.markdown(
                    f"""
                    <div class="product-card">
                        <div class="product-info">
                            RECOMMENDATION #{index + 1}
                        </div>

                        <div class="product-icon">{icon}</div>

                        <div class="product-name">{title}</div>

                        <div class="product-info">
                            {brand} · {category}
                        </div>

                        <div class="product-info">
                            Product ID: {item_id}
                        </div>

                        <div class="product-price">
                            {price}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

        recommendation_df = pd.DataFrame(recommendations)

        st.download_button(
            label="⬇️ Download Recommendations",
            data=recommendation_df.to_csv(
                index=False
            ).encode("utf-8"),
            file_name="shopsmart_recommendations.csv",
            mime="text/csv",
            use_container_width=True
        )

    else:

        st.info(
            "Choose your preferences from the sidebar "
            "and click Generate My Recommendations."
        )


# =========================================================
# 11. PRODUCT CATALOGUE
# =========================================================

with tab_catalogue:

    st.markdown(
        '<div class="section-title">Explore Products</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-subtitle">'
        'Browse, search and filter the available products.'
        '</div>',
        unsafe_allow_html=True
    )

    search = st.text_input(
        "🔍 Search Products",
        placeholder="Search by title, brand or category..."
    )

    category_filter = st.selectbox(
        "Filter by Category",
        ["All Categories"] + categories,
        key="catalogue_category"
    )

    catalogue = items.copy()

    if search:

        mask = pd.Series(
            False,
            index=catalogue.index
        )

        for column in [
            "title", "brand", "category", "item_id"
        ]:

            mask |= catalogue[column].str.contains(
                search,
                case=False,
                regex=False,
                na=False
            )

        catalogue = catalogue[mask]

    if category_filter != "All Categories":

        catalogue = catalogue[
            catalogue["category"] == category_filter
        ]

    st.caption(
        f"{len(catalogue)} products found."
    )

    st.dataframe(
        catalogue,
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        label="⬇️ Download Product Catalogue",
        data=catalogue.to_csv(
            index=False
        ).encode("utf-8"),
        file_name="shopsmart_catalogue.csv",
        mime="text/csv"
    )


# =========================================================
# 12. ANALYTICS DASHBOARD
# =========================================================

with tab_analytics:

    st.markdown(
        '<div class="section-title">Business Insights</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-subtitle">'
        'Understand product distribution and customer activity.'
        '</div>',
        unsafe_allow_html=True
    )

    chart1, chart2 = st.columns(2)

    category_counts = (
        items["category"]
        .replace("", "Unknown")
        .value_counts()
    )

    brand_counts = (
        items["brand"]
        .replace("", "Unknown")
        .value_counts()
        .head(10)
    )

    with chart1:

        st.subheader("Products by Category")
        st.bar_chart(category_counts)

    with chart2:

        st.subheader("Products by Brand")
        st.bar_chart(brand_counts)

    st.divider()

    st.subheader("Customer Interaction Types")

    event_counts = (
        events["event"]
        .replace("", "Unknown")
        .value_counts()
    )

    st.bar_chart(event_counts)

    st.divider()

    st.subheader("Catalogue Price Overview")

    price1, price2, price3 = st.columns(3)

    price1.metric(
        "Average Price",
        format_price(items["price"].mean())
    )

    price2.metric(
        "Minimum Price",
        format_price(items["price"].min())
    )

    price3.metric(
        "Maximum Price",
        format_price(items["price"].max())
    )

    st.divider()

    st.subheader("Average Price by Category")

    category_price = (
        items.groupby("category")["price"]
        .mean()
        .sort_values(ascending=False)
    )

    st.bar_chart(category_price)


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
    <b>🛍️ ShopSmart Recommendation Engine</b>
    <br>
    Hybrid Recommendations • Product Discovery • Customer Insights
    <br><br>
    Built with Python • Pandas • Scikit-learn • Streamlit
</div>
""", unsafe_allow_html=True)
