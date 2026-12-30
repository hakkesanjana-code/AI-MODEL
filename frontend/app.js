const API_BASE = window.location.origin;

const state = {
  products: [],
  cart: new Map(),
};

const productGrid = document.querySelector("#product-grid");
const searchInput = document.querySelector("#search-input");
const categoryFilter = document.querySelector("#category-filter");
const cartPanel = document.querySelector("#cart-panel");
const backdrop = document.querySelector("#panel-backdrop");

function createElement(tag, className, text) {
  const element = document.createElement(tag);
  if (className) element.className = className;
  if (text !== undefined) element.textContent = text;
  return element;
}

function money(value) {
  return new Intl.NumberFormat("en-US", { style: "currency", currency: "USD" }).format(value);
}

async function fetchJson(path, options) {
  const response = await fetch(`${API_BASE}${path}`, options);
  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    throw new Error(body.detail || "The request could not be completed.");
  }
  return response.json();
}

async function loadProducts() {
  try {
    state.products = await fetchJson("/api/products");
    const categories = await fetchJson("/api/categories");
    for (const category of categories) {
      categoryFilter.append(createElement("option", "", category));
      categoryFilter.lastElementChild.value = category;
    }
    renderProducts();
  } catch (error) {
    productGrid.replaceChildren(createElement("p", "error", error.message));
  }
}

function renderProducts() {
  const query = searchInput.value.trim().toLowerCase();
  const category = categoryFilter.value;
  const visible = state.products.filter((product) => {
    const matchesSearch = `${product.name} ${product.description}`.toLowerCase().includes(query);
    return matchesSearch && (!category || product.category === category);
  });

  productGrid.replaceChildren();
  if (!visible.length) {
    productGrid.append(createElement("p", "", "No products match your search."));
    return;
  }

  for (const product of visible) {
    const card = createElement("article", "product-card");
    const image = createElement("img");
    image.src = product.image;
    image.alt = product.name;
    image.loading = "lazy";

    const body = createElement("div", "product-card-body");
    body.append(
      createElement("span", "availability", product.availability),
      createElement("h3", "", product.name),
      createElement("p", "", product.description),
    );
    const meta = createElement("div", "product-meta");
    meta.append(createElement("span", "", product.category), createElement("strong", "", money(product.price)));
    body.append(meta);

    const addButton = createElement("button", "add-button", "Add to cart");
    addButton.type = "button";
    addButton.disabled = product.availability === "Out of Stock";
    addButton.addEventListener("click", () => addToCart(product.id));
    body.append(addButton);
    card.append(image, body);
    productGrid.append(card);
  }
}

function addToCart(productId) {
  const quantity = state.cart.get(productId) || 0;
  state.cart.set(productId, quantity + 1);
  renderCart();
}

function changeQuantity(productId, delta) {
  const quantity = (state.cart.get(productId) || 0) + delta;
  if (quantity <= 0) state.cart.delete(productId);
  else state.cart.set(productId, quantity);
  renderCart();
}

function renderCart() {
  const items = document.querySelector("#cart-items");
  let count = 0;
  let total = 0;
  items.replaceChildren();

  for (const [productId, quantity] of state.cart) {
    const product = state.products.find((item) => item.id === productId);
    if (!product) continue;
    count += quantity;
    total += product.price * quantity;
    const row = createElement("div", "cart-item");
    const image = createElement("img");
    image.src = product.image;
    image.alt = "";
    const details = createElement("div");
    details.append(createElement("strong", "", product.name), createElement("div", "", money(product.price)));
    const controls = createElement("div", "quantity-controls");
    const minus = createElement("button", "", "-");
    minus.type = "button";
    minus.addEventListener("click", () => changeQuantity(productId, -1));
    const plus = createElement("button", "", "+");
    plus.type = "button";
    plus.addEventListener("click", () => changeQuantity(productId, 1));
    controls.append(minus, createElement("span", "", String(quantity)), plus);
    row.append(image, details, controls);
    items.append(row);
  }

  document.querySelector("#cart-count").textContent = String(count);
  document.querySelector("#cart-total").textContent = money(total);
  if (!count) items.append(createElement("p", "", "Your cart is empty."));
}

function setCartOpen(open) {
  cartPanel.classList.toggle("open", open);
  cartPanel.setAttribute("aria-hidden", String(!open));
  backdrop.hidden = !open;
}

document.querySelector("#cart-button").addEventListener("click", () => setCartOpen(true));
document.querySelector("#close-cart").addEventListener("click", () => setCartOpen(false));
backdrop.addEventListener("click", () => setCartOpen(false));
document.querySelector("#home-button").addEventListener("click", () => window.scrollTo({ top: 0, behavior: "smooth" }));
searchInput.addEventListener("input", renderProducts);
categoryFilter.addEventListener("change", renderProducts);

const chatWindow = document.querySelector("#chat-window");
const chatMessages = document.querySelector("#chat-messages");
const chatInput = document.querySelector("#chat-input");
const chatSend = document.querySelector("#chat-send");
let pendingChatRequest = false;

document.querySelector("#chat-toggle").addEventListener("click", () => {
  chatWindow.hidden = false;
  chatInput.focus();
});
document.querySelector("#chat-close").addEventListener("click", () => { chatWindow.hidden = true; });

function appendChatMessage(role, text) {
  const message = createElement("div", `chat-message ${role}`);
  message.textContent = text;
  chatMessages.append(message);
  chatMessages.scrollTop = chatMessages.scrollHeight;
  return message;
}

document.querySelector("#chat-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  if (pendingChatRequest) return;
  const message = chatInput.value.trim();
  if (!message) return;
  pendingChatRequest = true;
  chatSend.disabled = true;
  appendChatMessage("user", message);
  chatInput.value = "";
  const loading = appendChatMessage("assistant", "Thinking...");

  try {
    const response = await fetchJson("/api/ai/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message }),
    });
    loading.remove();
    const answer = appendChatMessage("assistant", response.answer);
    for (const productId of response.product_ids || []) {
      const product = state.products.find((item) => item.id === productId);
      if (!product) continue;
      const link = createElement("a", "chat-product", `${product.name} - ${money(product.price)}`);
      link.href = `#${product.id}`;
      link.addEventListener("click", (clickEvent) => {
        clickEvent.preventDefault();
        searchInput.value = product.name;
        categoryFilter.value = "";
        renderProducts();
        productGrid.querySelector(".product-card")?.scrollIntoView({ behavior: "smooth" });
      });
      answer.append(link);
    }
  } catch (error) {
    loading.remove();
    appendChatMessage("error", error.message);
  } finally {
    pendingChatRequest = false;
    chatSend.disabled = false;
  }
});

renderCart();
loadProducts();
