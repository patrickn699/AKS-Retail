import React, { useEffect, useState } from "react";
import "./Storefront.css";

export default function Storefront({ user }) {

  // ==========================================
  // APPLICATION STATE
  // ==========================================

  const [products, setProducts] = useState([]);
  const [cart, setCart] = useState([]);
  const [message, setMessage] = useState("");

  // UI state
  const [activeTab, setActiveTab] = useState("products");
  const [loading, setLoading] = useState(true);
  const [placingOrder, setPlacingOrder] = useState(false);

  // ==========================================
  // LOAD PRODUCTS
  // ==========================================

  useEffect(() => {

    async function loadProducts() {

      try {

        const response = await fetch("/api/products");

        if (!response.ok) {
          throw new Error(
            `Product API returned ${response.status}`
          );
        }

        const data = await response.json();

        setProducts(data);

      } catch (error) {

        console.error("Product loading failed:", error);

        setMessage(
          "Cannot load products. Check frontend and product-service logs."
        );

      } finally {

        setLoading(false);

      }
    }

    loadProducts();

  }, []);

  // ==========================================
  // ADD PRODUCT TO CART
  // ==========================================

  function addToCart(product) {

    setCart((currentCart) => [
      ...currentCart,
      product
    ]);

    setMessage(`${product.name} added to cart.`);
  }

  // ==========================================
  // BUILD ORDER ITEMS
  // ==========================================

  function buildOrderItems() {

    // Group duplicate products by product ID
    const grouped = cart.reduce(
      (result, product) => {

        if (!result[product.id]) {

          result[product.id] = {
            product_id: product.id,
            quantity: 0
          };

        }

        result[product.id].quantity += 1;

        return result;

      },
      {}
    );

    return Object.values(grouped);
  }

  // ==========================================
  // CALCULATE CART TOTAL
  // ==========================================

  const cartTotal = cart.reduce(
    (total, product) =>
      total + Number(product.price),
    0
  );

  // ==========================================
  // PLACE ORDER
  // ==========================================

  async function checkout() {

    if (cart.length === 0 || placingOrder) {
      return;
    }

    setPlacingOrder(true);
    setMessage("Placing order...");

    try {

      // Existing Order Service API
      const response = await fetch("/api/orders", {

        method: "POST",

        headers: {
          "Content-Type": "application/json"
        },

        body: JSON.stringify({

          customer_email: user.email,

          items: buildOrderItems()

        })

      });

      const body = await response.json();

      if (!response.ok) {
        throw new Error(
          body.detail || "Order failed"
        );
      }

      // Clear cart after successful order
      setCart([]);

      setMessage(
        `Order ${body.id} created successfully!`
      );

    } catch (error) {

      console.error("Order placement failed:", error);

      setMessage(error.message);

    } finally {

      setPlacingOrder(false);

    }
  }

  // ==========================================
  // USER INTERFACE
  // ==========================================

  return (

    <div className="storefront">

      {/* ======================================
          STOREFRONT NAVIGATION
      ====================================== */}

      <nav
        className="store-nav"
        aria-label="Store navigation"
      >

        <div className="store-nav-left">

          <span className="store-label">
            CLOUD-NATIVE RETAIL
          </span>

          <h2>AKS Retail Store</h2>

        </div>

        <div className="store-nav-actions">

          {/* Products tab */}

          <button
            type="button"
            className={
              activeTab === "products"
                ? "nav-tab active"
                : "nav-tab"
            }
            onClick={() =>
              setActiveTab("products")
            }
          >
            Products
          </button>

          {/* My Orders tab */}

          <button
            type="button"
            className={
              activeTab === "orders"
                ? "nav-tab active"
                : "nav-tab"
            }
            onClick={() =>
              setActiveTab("orders")
            }
          >
            My Orders
          </button>

          {/* Cart count */}

          <span className="cart-badge">
            Cart: {cart.length}
          </span>

        </div>

      </nav>

      {/* ======================================
          PRODUCTS PAGE
      ====================================== */}

      {activeTab === "products" && (

        <div className="products-page">

          {/* Page heading */}

          <div className="section-heading">

            <div>

              <span className="section-eyebrow">
                EXPLORE OUR COLLECTION
              </span>

              <h2>Discover Products</h2>

              <p>
                Browse products and add your favorites
                to your cart.
              </p>

            </div>

          </div>

          {/* Loading state */}

          {loading ? (

            <div className="store-loading">
              Loading products...
            </div>

          ) : (

            <section className="product-grid">

              {products.map((product) => (

                <article
                  className="product-card"
                  key={product.id}
                >

                  {/* Product icon */}

                  <div className="product-icon">
                    🛍️
                  </div>

                  {/* Product information */}

                  <div className="product-content">

                    <h3>
                      {product.name}
                    </h3>

                    <p>
                      {product.description}
                    </p>

                  </div>

                  {/* Product price and action */}

                  <div className="product-footer">

                    <strong className="product-price">

                      ₹{Number(
                        product.price
                      ).toLocaleString("en-IN")}

                    </strong>

                    <button
                      type="button"
                      className="add-cart-button"
                      onClick={() =>
                        addToCart(product)
                      }
                    >
                      + Add to Cart
                    </button>

                  </div>

                </article>

              ))}

            </section>

          )}

          {/* ==================================
              CART SUMMARY
          ================================== */}

          <section className="cart-summary">

            <div className="cart-summary-info">

              <h3>
                Your Cart
              </h3>

              <p>
                {cart.length} item(s) selected
              </p>

              <strong>
                Total: ₹{cartTotal.toLocaleString(
                  "en-IN"
                )}
              </strong>

            </div>

            <button
              type="button"
              className="checkout-button"
              disabled={
                cart.length === 0 ||
                placingOrder
              }
              onClick={checkout}
            >
              {placingOrder
                ? "Placing Order..."
                : "Place Order"}
            </button>

          </section>

        </div>

      )}

      {/* ======================================
          MY ORDERS PAGE
      ====================================== */}

      {activeTab === "orders" && (

        <section className="orders-page">

          <div className="section-heading">

            <div>

              <span className="section-eyebrow">
                YOUR PURCHASES
              </span>

              <h2>
                My Orders
              </h2>

              <p>
                View your previous purchases and
                track their status.
              </p>

            </div>

          </div>

          {/* Placeholder until history API is connected */}

          <div className="orders-placeholder">

            <div className="orders-placeholder-icon">
              📦
            </div>

            <h3>
              Order History
            </h3>

            <p>
              Your order history will appear here
              once we connect the Order Service's
              existing history endpoint.
            </p>

          </div>

        </section>

      )}

      {/* ======================================
          OPERATION FEEDBACK
      ====================================== */}

      {message && (

        <div
          className="store-message"
          role="status"
          aria-live="polite"
        >
          {message}
        </div>

      )}

    </div>

  );
}