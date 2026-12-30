import { useState } from "react";

export default function App() {

  const [userId, setUserId] = useState("U101");
  const [recentItem, setRecentItem] = useState("P201");
  const [category, setCategory] = useState("");
  const [explore, setExplore] = useState(false);

  const [products, setProducts] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function getRecommendations() {

    setLoading(true);
    setError("");
    setProducts([]);

    try {

      const response = await fetch("/recommend", {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify({
          user_id: userId,
          recent_item: recentItem || null,
          category: category || null,
          k: 10,
          explore
        })
      });

      if (!response.ok) {
        throw new Error("Recommendation request failed");
      }

      const data = await response.json();

      setProducts(data.recommendations || []);

    } catch (err) {

      setError(
        err.message || "Something went wrong"
      );

    } finally {

      setLoading(false);
    }
  }

  return (
    <main className="page">

      <header className="hero">
        <p className="eyebrow">SMART COMMERCE</p>

        <h1>Product Recommendations</h1>

        <p>
          Discover products using personalized
          recommendation technology.
        </p>
      </header>

      <section className="controls">

        <label>
          Customer ID

          <input
            value={userId}
            onChange={e => setUserId(e.target.value)}
            placeholder="Enter customer ID"
          />
        </label>

        <label>
          Recently viewed product ID

          <input
            value={recentItem}
            onChange={e => setRecentItem(e.target.value)}
            placeholder="Example: P201"
          />
        </label>

        <label>
          Category filter

          <select
            value={category}
            onChange={e => setCategory(e.target.value)}
          >
            <option value="">All categories</option>
            <option value="Electronics">Electronics</option>
            <option value="Accessories">Accessories</option>
            <option value="Audio">Audio</option>
          </select>
        </label>

        <label className="explore">
          <input
            type="checkbox"
            checked={explore}
            onChange={e => setExplore(e.target.checked)}
          />
          Enable exploration
        </label>

        <button
          onClick={getRecommendations}
          disabled={loading}
        >
          {loading ? "Finding products..." : "Get Recommendations"}
        </button>

      </section>

      {error && (
        <p className="error">{error}</p>
      )}

      <section className="results">

        <h2>Recommended for you</h2>

        {products.length === 0 && !loading && !error && (
          <p className="empty">
            Enter your details and request recommendations.
          </p>
        )}

        <div className="product-grid">

          {products.map(product => (

            <article
              className="product-card"
              key={product.item_id}
            >

              <div className="product-symbol">
                {product.category === "Electronics"
                  ? "💻"
                  : product.category === "Audio"
                  ? "🎧"
                  : "🛍️"}
              </div>

              <div className="product-info">

                <p className="category">
                  {product.category}
                </p>

                <h3>{product.title}</h3>

                <p>{product.brand}</p>

                <strong>
                  ₹{product.price.toLocaleString("en-IN")}
                </strong>

                <small>
                  Product ID: {product.item_id}
                </small>

              </div>

            </article>

          ))}

        </div>

      </section>

      <footer>
        E-Commerce Product Recommendation Engine
      </footer>

    </main>
  );
}
