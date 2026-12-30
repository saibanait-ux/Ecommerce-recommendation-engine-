
import html
import pandas as pd
import streamlit as st


# =========================================================
# 1. PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="ShopSmart | E-Commerce",
    page_icon="🛍️",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =========================================================
# 2. DESIGN
# =========================================================

st.markdown("""
<style>

.stApp {
    background: #f5f7fb;
}

.block-container {
    max-width: 1250px;
    padding-top: 1.5rem;
    padding-bottom: 3rem;
}

.hero {
    background: linear-gradient(120deg, #10264d, #2563eb);
    padding: 35px 28px;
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
    margin: 0;
}

.section-title {
    color: #173b68;
    font-size: 23px;
    font-weight: 750;
    margin-bottom: 5px;
}

.section-subtitle {
    color: #64748b;
    font-size: 14px;
    margin-bottom: 18px;
}

.metric-card {
    background: white;
    padding: 18px;
    border-radius: 14px;
    border: 1px solid #e5eaf2;
    box-shadow: 0 3px 12px rgba(15,23,42,.04);
}

.metric-label {
    color: #64748b;
    font-size: 12px;
    font-weight: 700;
}

.metric-value {
    color: #102a56;
    font-size: 27px;
    font-weight: 800;
    margin-top: 5px;
}

.shop-card {
    background: white;
    border: 1px solid #e2e8f0;
    border-radius: 15px;
    padding: 17px;
    margin-bottom: 12px;
    min-height: 220px;
    box-shadow: 0 3px 12px rgba(15,23,42,.035);
}

.shop-icon {
    font-size: 38px;
    text-align: center;
    background: #eff6ff;
    padding: 18px;
    border-radius: 12px;
    margin-bottom: 12px;
}

.shop-name {
    color: #173b68;
    font-size: 17px;
    font-weight: 750;
    margin-bottom: 6px;
}

.shop-meta {
    color: #64748b;
    font-size: 12px;
    margin-bottom: 5px;
}

.shop-price {
    color: #15803d;
    font-size: 19px;
    font-weight: 800;
    margin-top: 10px;
}

.rank-label {
    color: #2563eb;
    font-size: 11px;
    font-weight: 750;
    margin-bottom: 8px;
}

div[data-testid="stSidebar"] {
    background: white;
}

.stButton button {
    border-radius: 9px;
    font-weight: 650;
    min-height: 42px;
}

@media(max-width: 640px) {
    .hero {
        padding: 23px 18px;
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

    st.error("Unable to load the recommendation engine.")

    with st.expander("Technical error"):
        st.exception(error)

    st.stop()


# =========================================================
# 4. DATA VALIDATION
# =========================================================

required_events = {
    "user_id", "item_id", "event", "ts"
}

required_items = {
    "item_id", "title", "category", "brand", "price"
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

events["user_id"] = events["user_id"].astype(str)
events["item_id"] = events["item_id"].astype(str)
items["item_id"] = items["item_id"].astype(str)

for column in ["title", "category", "brand"]:
    items[column] = items[column].fillna("Unknown").astype(str)

items["price"] = pd.to_numeric(
    items["price"], errors="coerce"
)

users = sorted(events["user_id"].unique().tolist())

categories = sorted(
    items["category"].unique().tolist()
)

product_ids = sorted(
    items["item_id"].unique().tolist()
)

product_lookup = (
    items.drop_duplicates("item_id")
    .set_index("item_id")
    .to_dict("index")
)


# =========================================================
# 5. HELPER FUNCTIONS
# =========================================================

def safe_text(value):

    if pd.isna(value):
        return "Unknown"

    return html.escape(str(value))


def safe_price(value):

    try:
        if pd.isna(value):
            return "Price unavailable"

        return f"₹{float(value):,.2f}"

    except (ValueError, TypeError):
        return "Price unavailable"


def category_icon(category):

    icons = {
        "Electronics": "💻",
        "Accessories": "⌨️",
        "Audio": "🎧",
        "Fashion": "👕",
        "Home": "🏠",
        "Beauty": "✨",
        "Sports": "⚽",
        "Books": "📚",
        "Grocery": "🛒"
    }

    return icons.get(str(category), "🛍️")


def product_image(product):

    image_url = product.get("image_url")

    if isinstance(image_url, str):
        if image_url.startswith(("https://", "http://")):
            return image_url

    return None


def render_product_card(product, rank=None):

    title = safe_text(product.get("title", "Unknown Product"))
    item_id = safe_text(product.get("item_id", "N/A"))
    category = safe_text(product.get("category", "Unknown"))
    brand = safe_text(product.get("brand", "Unknown"))
    description = safe_text(
        product.get("desc_text", "Discover this product.")
    )

    price = safe_price(product.get("price"))

    image_url = product_image(product)

    with st.container(border=True):

        if rank is not None:
            st.markdown(
                f'<div class="rank-label">RECOMMENDATION #{rank}</div>',
                unsafe_allow_html=True
            )

        if image_url:
            st.image(image_url, use_container_width=True)
        else:
            st.markdown(
                f'<div class="shop-icon">'
                f'{category_icon(product.get("category"))}'
                f'</div>',
                unsafe_allow_html=True
            )

        st.markdown(
            f'<div class="shop-name">{title}</div>',
            unsafe_allow_html=True
        )

        st.markdown(
            f'<div class="shop-meta">'
            f'{brand} · {category}'
            f'</div>',
            unsafe_allow_html=True
        )

        st.markdown(
            f'<div class="shop-meta">Product ID: {item_id}</div>',
            unsafe_allow_html=True
        )

        st.markdown(
            f'<div class="shop-price">{price}</div>',
            unsafe_allow_html=True
        )

        if description != "Unknown":
            st.caption(description[:120])


# =========================================================
# 6. HERO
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
# 7. DASHBOARD METRICS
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

m1, m2, m3 = st.columns(3)

metrics = [
    (m1, "🛍️ TOTAL PRODUCTS", len(items)),
    (m2, "👥 TOTAL CUSTOMERS", len(users)),
    (m3, "📈 TOTAL INTERACTIONS", len(events))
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
# 8. SIDEBAR
# =========================================================

st.sidebar.title("⚙️ Shopping Preferences")

st.sidebar.caption(
    "Customize your product recommendations."
)

selected_user = st.sidebar.selectbox(
    "Select Customer",
    ["New Visitor"] + users
)

recent_item = st.sidebar.selectbox(
    "Recently Viewed Product",
    ["None"] + product_ids,
    format_func=lambda x: (
        "No recently viewed product"
        if x == "None"
        else (
            f"{product_lookup[x]['title']} ({x})"
            if x in product_lookup else x
        )
    )
)

selected_category = st.sidebar.selectbox(
    "Preferred Category",
    ["All Categories"] + categories
)

recommendation_count = st.sidebar.slider(
    "Number of Recommendations",
    1, 10, 5
)

explore = st.sidebar.checkbox(
    "Enable Exploration",
    value=False
)

st.sidebar.divider()

st.sidebar.caption(
    "Hybrid recommendation system"
)


# =========================================================
# 9. MAIN NAVIGATION
# =========================================================

tab1, tab2, tab3 = st.tabs([
    "🏠 Home",
    "🛍️ All Products",
    "📊 Analytics"
])


# =========================================================
# 10. HOME AND RECOMMENDATIONS
# =========================================================

with tab1:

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

        st.session_state.pop("recommendations", None)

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

        except Exception as error:

            st.error("Could not generate recommendations.")

            with st.expander("Technical error"):
                st.exception(error)

    if "recommendations" in st.session_state:

        recommendations = st.session_state["recommendations"]

        if not recommendations:

            st.warning(
                "No products found. Try changing your preferences."
            )

        else:

            st.success(
                f"{len(recommendations)} recommendations generated."
            )

            columns = st.columns(2)

            for index, product in enumerate(recommendations):

                with columns[index % 2]:
                    render_product_card(
                        product,
                        rank=index + 1
                    )

    else:

        st.info(
            "Choose your preferences in the sidebar and tap "
            "'Generate My Recommendations' to see personalized products."
        )

    st.divider()

    st.markdown(
        '<div class="section-title">Popular Categories</div>',
        unsafe_allow_html=True
    )

    category_columns = st.columns(
        min(4, max(1, len(categories)))
    )

    for index, category in enumerate(categories):

        with category_columns[index % len(category_columns)]:

            count = int(
                (items["category"] == category).sum()
            )

            st.markdown(
                f"""
                <div class="metric-card">
                    <div style="font-size:28px;">
                        {category_icon(category)}
                    </div>
                    <b>{safe_text(category)}</b>
                    <div class="shop-meta">
                        {count} products
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )


# =========================================================
# 11. ALL PRODUCTS
# =========================================================

with tab2:

    st.markdown(
        '<div class="section-title">Explore Our Products</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-subtitle">'
        'Search and explore products from the catalogue.'
        '</div>',
        unsafe_allow_html=True
    )

    search = st.text_input(
        "🔍 Search Products",
        placeholder="Search product, brand or category..."
    )

    catalogue_category = st.selectbox(
        "Filter by Category",
        ["All Categories"] + categories,
        key="catalogue_category"
    )

    catalogue = items.copy()

    if catalogue_category != "All Categories":

        catalogue = catalogue[
            catalogue["category"] == catalogue_category
        ]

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
        f"Showing {len(catalogue)} products."
    )

    if catalogue.empty:

        st.warning("No matching products found.")

    else:

        columns = st.columns(2)

        for index, (_, row) in enumerate(catalogue.iterrows()):

            product = row.to_dict()

            with columns[index % 2]:
                render_product_card(product)


# =========================================================
# 12. ANALYTICS
# =========================================================

with tab3:

    st.markdown(
        '<div class="section-title">Business Insights</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-subtitle">'
        'Explore product distribution and customer activity.'
        '</div>',
        unsafe_allow_html=True
    )

    left, right = st.columns(2)

    with left:

        st.subheader("Products by Category")

        category_counts = (
            items["category"].value_counts()
        )

        st.bar_chart(category_counts)

    with right:

        st.subheader("Products by Brand")

        brand_counts = (
            items["brand"].value_counts().head(10)
        )

        st.bar_chart(brand_counts)

    st.divider()

    st.subheader("Customer Interaction Types")

    event_counts = (
        events["event"]
        .fillna("Unknown")
        .value_counts()
    )

    st.bar_chart(event_counts)

    st.divider()

    st.subheader("Catalogue Price Overview")

    valid_prices = items["price"].dropna()

    if not valid_prices.empty:

        a, b, c = st.columns(3)

        a.metric(
            "Average Price",
            safe_price(valid_prices.mean())
        )

        b.metric(
            "Minimum Price",
            safe_price(valid_prices.min())
        )

        c.metric(
            "Maximum Price",
            safe_price(valid_prices.max())
        )

    else:

        st.info("No valid product prices available.")


# =========================================================
# 13. FOOTER
# =========================================================

st.divider()

st.markdown("""
<div style="
    text-align:center;
    padding:20px;
    color:#64748b;
">

    <b>ShopSmart | E-Commerce Product Recommendation Engine</b>

    <br><br>

    Personalized Discovery · Hybrid Recommendations · Product Analytics

    <br><br>

    Built using Python · Pandas · Scikit-learn · Streamlit

</div>
""", unsafe_allow_html=True)
