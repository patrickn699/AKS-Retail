import React, { useEffect, useState } from "react";
//import { createRoot } from "react-dom/client";
//import "./style.css";

/** Main storefront component. Nginx proxies relative /api calls to AKS services. */
//function App() {
export default function Storefront({ user }) {
  // Catalogue returned by Product Service.
  const [products, setProducts] = useState([]);
  // Each array entry represents one product unit in the browser cart.
  const [cart, setCart] = useState([]);
  // Human-readable result of the latest operation.
  const [message, setMessage] = useState("");

  // Empty dependency array means "load once when this component mounts."
  useEffect(() => {
    async function loadProducts() {
      try {
        const response = await fetch("/api/products");
        if (!response.ok) throw new Error(`Product API returned ${response.status}`);
        setProducts(await response.json());
      } catch (error) {
        console.error(error);
        setMessage("Cannot load products. Check frontend and product-service logs.");
      }
    }
    loadProducts();
  }, []);

  function addToCart(product) {
    // Functional form prevents updates from using stale state.
    setCart((currentCart) => [...currentCart, product]);
    setMessage(`${product.name} added.`);
  }

  function buildOrderItems() {
    // Convert repeated products to [{ product_id, quantity }].
    const grouped = cart.reduce((result, product) => {
      if (!result[product.id]) {
        result[product.id] = { product_id: product.id, quantity: 0 };
      }
      result[product.id].quantity += 1;
      return result;
    }, {});
    return Object.values(grouped);
  }

  async function checkout() {
    if (cart.length === 0) return;
    setMessage("Placing order...");
    try {
      const response = await fetch("/api/orders", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          //customer_email: "learner@example.com",
          customer_email: user.email,
          items: buildOrderItems(),
        }),
      });
      const body = await response.json();
      if (!response.ok) throw new Error(body.detail || "Order failed");
      setCart([]);
      setMessage(`Order ${body.id} created.`);
    } catch (error) {
      console.error(error);
      setMessage(error.message);
    }
  }

  return (
    <main>
      <header><div><p className="eyebrow">Cloud-native lab</p><h1>AKS Retail</h1></div><b>Cart: {cart.length}</b></header>
      <section className="grid">
        {products.map((product) => (
          <article key={product.id}>
            <h2>{product.name}</h2><p>{product.description}</p>
            <strong>
                ₹{Number(product.price).toLocaleString("en-IN")}
            </strong>
            <button onClick={() => addToCart(product)}>Add to cart</button>
          </article>
        ))}
      </section>
      <aside aria-live="polite"><button disabled={!cart.length} onClick={checkout}>Place order</button><p>{message}</p></aside>
    </main>
  );
}

//createRoot(document.getElementById("root")).render(<App />);
