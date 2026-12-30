from pathlib import Path
import html

import pandas as pd
import streamlit as st


# ============================================================
# 1. PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="ShopSmart | AI Recommendation Engine",
    page_icon="🛍️",
    layout="wide",
    initial_sidebar_state="expanded"
)

BASE_DIR = Path(__file__).resolve().parent


# ============================================================
# 2. PROFESSIONAL UI DESIGN
# ============================================================

st.markdown("""
<style>
.stApp {
    background-color: #f4f7fb;
}

.block-container {
    max-width: 1400px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

.hero {
    background: linear-gradient(120deg, #102a56, #2563eb);
    padding: 30px;
    border-radius: 18px;
    margin-bottom: 25px;
    color: white;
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

.section-title {
    color: #173b68;
    font-size: 23px;
    font-weight: 750;
    margin-top: 10px;
}

.section-subtitle {
    color: #64748b;
    font-size: 14px;
    margin-bottom: 18px;
}

.product-card {
    background: white;
    border: 1px solid #dce5f0;
    border-radius: 14px;
    padding: 17px;
    margin-bottom: 12px;
    min-height: 190px;
    box-shadow: 0 3px 12px rgba(15,23,42,0.04);
}

.product-icon {
    background: #edf5ff;
    border-radius: 10px;
    text-align: center;
    font-size: 34px;
    padding: 15px;
    margin-bottom: 12px;
}

.product-name {
    color: #173b68;
    font-size: 18px;
    font-weight: 750;
    margin-bottom: 6px;
}

.product-detail {
    color: #64748b;
    font-size: 12px;
    margin-bottom: 5px;
}

.product-price {
    color: #15803d;
    font-size: 19px;
    font-weight: 800;
    margin-top: 12px;
}

.recommendation-tag {
    color: #2563eb;
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 0.5px;
    margin-bottom: 8px;
}

div[data-testid="stMetric"] {
    background: white;
    border: 1px solid #e2e8f0;
    border-radius: 13px;
    padding: 15px;
    box-shadow: 0 3px 10px rgba(15,23,42,0.03);
}

div[data-testid="stSidebar"] {
    background-color: #ffffff;
}

.stButton button {
    border-radius: 9px;
    font-weight: 650;
    min-height: 42px;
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


# ============================================================
# 3. LOAD DATA AND RECOMMENDATION ENGINE
# ============================================================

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

    st.error("The recommendation engine could not be loaded.")

    st.write(
        "Check that your data files and core modules are present "
        "in the correct project folders."
    )

    with st.expander("Technical error"):
        st.exception(error)

    st.stop()


# ============================================================
# 4. DATA VALIDATION AND PREPARATION
# ============================================================

required_events = {
    "user_id", "item_id", "event", "ts"
}

required_items = {
    "item_id", "title", "category", "brand", "price"
}

if not required_events.issubset(events.columns):
    st.error("Your events data is missing required columns.")
    st.stop()

if not required_items.issubset(items.columns):
    st.error("Your items data is missing required columns.")
    st.stop()

if events.empty or items.empty:
    st.error("Your dataset is empty.")
    st.stop()

events = events.copy()
items = items.copy()

events["user_id"] = events["user_id"].astype(str)
events["item_id"] = events["item_id"].astype(str)

items["item_id"] = items["item_id"].astype(str)

items["price"] = pd.to_numeric(
    items["price"],
    errors="coerce"
)

events["ts"] = pd.to_datetime(
    events["ts"],
    errors="coerce"
)

items["title"] = items["title"].fillna("Unknown Product")
items["category"] = items["category"].fillna("Unknown")
items["brand"] = items["brand"].fillna("Unknown")

users = sorted(events["user_id"].dropna().unique().tolist())

categories = sorted(
    items["category"].astype(str).unique().tolist()
)

brands = sorted(
    items["brand"].astype(str).unique().tolist()
)

product_lookup = (
    items.drop_duplicates("item_id")
    .set_index("item_id")
    .to_dict("index")
)


def format_price(value):

    try:
        if pd.isna(value):
            return "Price unavailable"

        return f"₹{float(value):,.2f}"

    except (ValueError, TypeError):
        return "Price unavailable"


def product_icon(category):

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


# ============================================================
# 5. HERO SECTION
# ============================================================

st.markdown("""
<div class="hero">
    <h1>🛍️ ShopSmart</h1>
    <p>
        Intelligent product discovery powered by hybrid
        recommendation techniques and customer insights.
    </p>
</div>
""", unsafe_allow_html=True)


# ============================================================
# 6. DASHBOARD OVERVIEW
# ============================================================

st.markdown(
    '<div class="section-title">Dashboard Overview</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="section-subtitle">'
    'Monitor your product catalogue and customer interactions.'
    '</div>',
    unsafe_allow_html=True
)

m1, m2, m3, m4 = st.columns(4)

m1.metric("📦 Total Products", f"{len(items):,}")
m2.metric("👥 Total Customers", f"{len(users):,}")
m3.metric("🔄 Total Interactions", f"{len(events):,}")
m4.metric("🏷️ Categories", f"{items['category'].nunique():,}")

st.divider()


# ============================================================
# 7. SIDEBAR: CUSTOMER PREFERENCES
# ============================================================

st.sidebar.title("⚙️ Shopping Preferences")

st.sidebar.caption(
    "Configure your personalized recommendation experience."
)

selected_user = st.sidebar.selectbox(
    "Select Customer",
    ["New Visitor"] + users
)

product_ids = sorted(items["item_id"].unique().tolist())

recent_item = st.sidebar.selectbox(
    "Recently Viewed Product",
    ["None"] + product_ids,
    format_func=lambda item_id: (
        "No recently viewed product"
        if item_id == "None"
        else (
            f"{product_lookup[item_id]['title']} ({item_id})"
            if item_id in product_lookup
            else item_id
        )
    )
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
    help="Allow the engine to include exploratory product suggestions."
)

st.sidebar.divider()

st.sidebar.caption(
    "Hybrid recommendation system"
)

st.sidebar.caption(
    "Python • Pandas • Scikit-learn • Streamlit"
)


# ============================================================
# 8. MAIN APPLICATION TABS
# ============================================================

tab_home, tab_catalogue, tab_analytics, tab_customers = st.tabs([
    "🏠 Home",
    "📦 Product Catalogue",
    "📊 Analytics",
    "👥 Customer Insights"
])


# ============================================================
# 9. HOME: PERSONALIZED RECOMMENDATIONS
# ============================================================

with tab_home:

    st.markdown(
        '<div class="section-title">Recommended For You</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-subtitle">'
        'Personalized product suggestions based on your selected preferences.'
        '</div>',
        unsafe_allow_html=True
    )

    if st.button(
        "✨ Generate My Recommendations",
        type="primary",
        use_container_width=True
    ):

        try:

            with st.spinner("Finding suitable products..."):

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
            st.session_state["recommendation_user"] = selected_user

        except Exception as error:

            st.error("Unable to generate recommendations.")

            with st.expander("Technical details"):
                st.exception(error)

    if "recommendations" in st.session_state:

        recommendations = st.session_state["recommendations"]

        if not recommendations:

            st.warning(
                "No recommendations available. Try changing your preferences."
            )

        else:

            st.success(
                f"{len(recommendations)} recommendations generated."
            )

            # Two-column product layout
            for start in range(0, len(recommendations), 2):

                columns = st.columns(2)

                for offset, col in enumerate(columns):

                    index = start + offset

                    if index >= len(recommendations):
                        continue

                    product = recommendations[index]

                    product_id = str(product.get("item_id", ""))

                    # Use catalogue as fallback for missing fields
                    catalogue_product = product_lookup.get(
                        product_id, {}
                    )

                    title = product.get(
                        "title",
                        catalogue_product.get("title", "Unknown Product")
                    )

                    category = product.get(
                        "category",
                        catalogue_product.get("category", "Unknown")
                    )

                    brand = product.get(
                        "brand",
                        catalogue_product.get("brand", "Unknown")
                    )

                    price = product.get(
                        "price",
                        catalogue_product.get("price")
                    )

                    with col:

                        st.markdown(f"""
                        <div class="product-card">
                            <div class="recommendation-tag">
                                RECOMMENDATION #{index + 1}
                            </div>
                            <div class="product-icon">
                                {product_icon(category)}
                            </div>
                            <div class="product-name">
                                {html.escape(str(title))}
                            </div>
                            <div class="product-detail">
                                {html.escape(str(brand))}
                                ·
                                {html.escape(str(category))}
                            </div>
                            <div class="product-detail">
                                Product ID: {html.escape(product_id)}
                            </div>
                            <div class="product-price">
                                {format_price(price)}
                            </div>
                        </div>
                        """, unsafe_allow_html=True)

    else:

        st.info(
            "Choose your preferences from the sidebar and generate "
            "recommendations to see personalized products here."
        )

    st.divider()

    # Popular categories
    st.markdown(
        '<div class="section-title">Popular Categories</div>',
        unsafe_allow_html=True
    )

    category_counts = (
        items["category"]
        .value_counts()
        .reset_index()
    )

    category_counts.columns = ["Category", "Products"]

    category_columns = st.columns(
        min(3, max(1, len(category_counts)))
    )

    for index, row in category_counts.iterrows():

        with category_columns[index % len(category_columns)]:

            st.metric(
                label=f"{product_icon(row['Category'])} {row['Category']}",
                value=f"{int(row['Products'])} products"
            )


# ============================================================
# 10. PRODUCT CATALOGUE
# ============================================================

with tab_catalogue:

    st.markdown(
        '<div class="section-title">Explore Product Catalogue</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-subtitle">'
        'Search, filter and explore available products.'
        '</div>',
        unsafe_allow_html=True
    )

    search_col, category_col, brand_col = st.columns(3)

    with search_col:

        search = st.text_input(
            "🔍 Search Products",
            placeholder="Enter product name..."
        )

    with category_col:

        category_filter = st.selectbox(
            "Filter by Category",
            ["All"] + categories
        )

    with brand_col:

        brand_filter = st.selectbox(
            "Filter by Brand",
            ["All"] + brands
        )

    catalogue = items.copy()

    if search:

        search_columns = [
            "title", "brand", "category", "item_id"
        ]

        mask = pd.Series(
            False,
            index=catalogue.index
        )

        for column in search_columns:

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

    if category_filter != "All":

        catalogue = catalogue[
            catalogue["category"] == category_filter
        ]

    if brand_filter != "All":

        catalogue = catalogue[
            catalogue["brand"] == brand_filter
        ]

    sort_option = st.selectbox(
        "Sort Products",
        [
            "Default",
            "Price: Low to High",
            "Price: High to Low",
            "Product Name: A to Z"
        ]
    )

    if sort_option == "Price: Low to High":

        catalogue = catalogue.sort_values(
            "price",
            ascending=True,
            na_position="last"
        )

    elif sort_option == "Price: High to Low":

        catalogue = catalogue.sort_values(
            "price",
            ascending=False,
            na_position="last"
        )

    elif sort_option == "Product Name: A to Z":

        catalogue = catalogue.sort_values("title")

    st.caption(
        f"Showing {len(catalogue)} of {len(items)} products."
    )

    display_catalogue = catalogue.copy()

    display_catalogue["price"] = display_catalogue[
        "price"
    ].apply(format_price)

    st.dataframe(
        display_catalogue,
        use_container_width=True,
        hide_index=True
    )


# ============================================================
# 11. ANALYTICS DASHBOARD
# ============================================================

with tab_analytics:

    st.markdown(
        '<div class="section-title">Business Analytics</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-subtitle">'
        'Explore product distribution and customer activity.'
        '</div>',
        unsafe_allow_html=True
    )

    chart_col1, chart_col2 = st.columns(2)

    with chart_col1:

        st.subheader("Products by Category")

        category_data = (
            items["category"]
            .value_counts()
        )

        st.bar_chart(category_data)

    with chart_col2:

        st.subheader("Products by Brand")

        brand_data = (
            items["brand"]
            .value_counts()
        )

        st.bar_chart(brand_data)

    st.divider()

    st.subheader("Customer Interaction Types")

    event_data = (
        events["event"]
        .fillna("Unknown")
        .value_counts()
    )

    st.bar_chart(event_data)

    st.divider()

    st.subheader("Catalogue Price Overview")

    valid_prices = items["price"].dropna()

    if not valid_prices.empty:

        p1, p2, p3 = st.columns(3)

        p1.metric(
            "Average Price",
            format_price(valid_prices.mean())
        )

        p2.metric(
            "Minimum Price",
            format_price(valid_prices.min())
        )

        p3.metric(
            "Maximum Price",
            format_price(valid_prices.max())
        )

        st.subheader("Price Distribution")

        price_data = pd.DataFrame({
            "Price": valid_prices
        })

        st.bar_chart(price_data)

    else:

        st.info("No valid product prices are available.")


# ============================================================
# 12. CUSTOMER INSIGHTS
# ============================================================

with tab_customers:

    st.markdown(
        '<div class="section-title">Customer Insights</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-subtitle">'
        'Review customer activity and interaction patterns.'
        '</div>',
        unsafe_allow_html=True
    )

    customer = st.selectbox(
        "Choose Customer",
        users,
        key="insights_customer"
    )

    customer_events = events[
        events["user_id"] == customer
    ].copy()

    total_activity = len(customer_events)

    views = int(
        (customer_events["event"].str.lower() == "view").sum()
    )

    carts = int(
        (customer_events["event"].str.lower() == "cart").sum()
    )

    purchases = int(
        (customer_events["event"].str.lower() == "purchase").sum()
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Activity", total_activity)
    c2.metric("Views", views)
    c3.metric("Cart Actions", carts)
    c4.metric("Purchases", purchases)

    st.divider()

    st.subheader("Customer Activity History")

    customer_events = customer_events.sort_values(
        "ts",
        ascending=False,
        na_position="last"
    )

    st.dataframe(
        customer_events,
        use_container_width=True,
        hide_index=True
    )

    st.divider()

    st.subheader("Most Interacted Products")

    interacted = (
        customer_events
        .groupby("item_id")
        .size()
        .sort_values(ascending=False)
        .reset_index(name="Interactions")
    )

    interacted["Product"] = interacted["item_id"].map(
        lambda item_id: product_lookup.get(
            str(i
