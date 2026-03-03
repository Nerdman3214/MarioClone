// API Base URL
const API_URL = 'http://localhost:8000';

// State Management
let state = {
    products: [],
    categories: [],
    stores: [],
    cart: [],
    filters: {
        category: null,
        organic: false,
        sale: false,
        inStock: false,
        minPrice: null,
        maxPrice: null,
        search: ''
    },
    sort: 'name',
    currentPage: 0,
    itemsPerPage: 20
};

// Initialize App
document.addEventListener('DOMContentLoaded', () => {
    loadCategories();
    loadProducts();
    loadStores();
    loadCart();
});

// API Calls
async function fetchAPI(endpoint) {
    try {
        const response = await fetch(`${API_URL}${endpoint}`);
        if (!response.ok) throw new Error('Network response was not ok');
        return await response.json();
    } catch (error) {
        console.error('API Error:', error);
        return null;
    }
}

// Load Categories
async function loadCategories() {
    const data = await fetchAPI('/api/categories');
    if (data && data.categories) {
        state.categories = data.categories;
        renderCategories();
    }
}

function renderCategories() {
    const container = document.getElementById('categories-list');
    if (state.categories.length === 0) {
        container.innerHTML = '<p>No categories available</p>';
        return;
    }

    const html = `
        <div class="category-item ${!state.filters.category ? 'active' : ''}" 
             onclick="filterByCategory(null)">
            All Products
        </div>
        ${state.categories
            .filter(cat => !cat.parent_id)
            .map(category => `
                <div class="category-item ${state.filters.category === category.id ? 'active' : ''}" 
                     onclick="filterByCategory(${category.id})">
                    ${category.name}
                </div>
            `).join('')}
    `;
    container.innerHTML = html;
}

// Load Products
async function loadProducts() {
    let endpoint = '/api/products?limit=100';
    
    if (state.filters.category) {
        endpoint += `&category_id=${state.filters.category}`;
    }
    if (state.filters.organic) {
        endpoint += '&is_organic=true';
    }
    if (state.filters.minPrice) {
        endpoint += `&min_price=${state.filters.minPrice}`;
    }
    if (state.filters.maxPrice) {
        endpoint += `&max_price=${state.filters.maxPrice}`;
    }
    if (state.filters.search) {
        endpoint = `/api/search?q=${encodeURIComponent(state.filters.search)}&limit=100`;
    }

    const data = await fetchAPI(endpoint);
    if (data) {
        state.products = data.products || data.results || [];
        applyClientFilters();
        renderProducts();
    }
}

function applyClientFilters() {
    let filtered = [...state.products];

    // Sale filter
    if (state.filters.sale) {
        filtered = filtered.filter(p => p.sale_price && p.sale_price < p.price);
    }

    // In stock filter
    if (state.filters.inStock) {
        filtered = filtered.filter(p => p.is_available && (p.stock_quantity > 0 || p.in_stock));
    }

    // Sort
    filtered.sort((a, b) => {
        switch (state.sort) {
            case 'price-low':
                return (a.sale_price || a.price) - (b.sale_price || b.price);
            case 'price-high':
                return (b.sale_price || b.price) - (a.sale_price || a.price);
            default:
                return a.name.localeCompare(b.name);
        }
    });

    state.filteredProducts = filtered;
}

function renderProducts() {
    const container = document.getElementById('products-grid');
    
    if (!state.filteredProducts || state.filteredProducts.length === 0) {
        container.innerHTML = '<p class="loading">No products found</p>';
        return;
    }

    const endIndex = Math.min(
        (state.currentPage + 1) * state.itemsPerPage,
        state.filteredProducts.length
    );
    const displayProducts = state.filteredProducts.slice(0, endIndex);

    const html = displayProducts.map(product => {
        const price = product.sale_price || product.price;
        const hasDiscount = product.sale_price && product.sale_price < product.price;
        const isInStock = product.is_available && 
                         (product.stock_quantity > 0 || product.in_stock);

        return `
            <div class="product-card">
                <div class="product-image">🛒</div>
                ${product.is_organic ? '<span class="product-badge badge-organic">Organic</span>' : ''}
                ${hasDiscount ? '<span class="product-badge badge-sale">Sale</span>' : ''}
                <h3 class="product-name">${product.name}</h3>
                ${product.brand ? `<p class="product-brand">${product.brand}</p>` : ''}
                <div class="product-price">
                    <span class="price-current">$${price.toFixed(2)}</span>
                    ${hasDiscount ? `<span class="price-original">$${product.price.toFixed(2)}</span>` : ''}
                </div>
                <p class="product-stock ${isInStock ? 'in-stock' : 'out-of-stock'}">
                    ${isInStock ? '✓ In Stock' : '✗ Out of Stock'}
                </p>
                <button 
                    class="add-to-cart-btn" 
                    onclick="addToCart(${product.id}, '${product.name.replace(/'/g, "\\'")}', ${price})"
                    ${!isInStock ? 'disabled' : ''}>
                    ${!isInStock ? 'Out of Stock' : 'Add to Cart'}
                </button>
            </div>
        `;
    }).join('');

    container.innerHTML = html;

    // Show/hide load more button
    const loadMoreContainer = document.getElementById('load-more-container');
    if (endIndex < state.filteredProducts.length) {
        loadMoreContainer.style.display = 'block';
    } else {
        loadMoreContainer.style.display = 'none';
    }
}

function loadMoreProducts() {
    state.currentPage++;
    renderProducts();
}

// Load Stores
async function loadStores() {
    const data = await fetchAPI('/api/stores');
    if (data && data.stores) {
        state.stores = data.stores;
        renderStores();
    }
}

function renderStores() {
    const container = document.getElementById('stores-grid');
    
    if (state.stores.length === 0) {
        container.innerHTML = '<p class="loading">No stores available</p>';
        return;
    }

    const html = state.stores.map(store => `
        <div class="store-card">
            <h3 class="store-name">${store.name}</h3>
            <p class="store-address">
                ${store.street_address}<br>
                ${store.city}, ${store.state} ${store.zip_code}
            </p>
            ${store.phone ? `<p class="store-phone">📞 ${store.phone}</p>` : ''}
        </div>
    `).join('');

    container.innerHTML = html;
}

// Cart Functions
function loadCart() {
    const saved = localStorage.getItem('cart');
    if (saved) {
        state.cart = JSON.parse(saved);
        updateCartDisplay();
    }
}

function saveCart() {
    localStorage.setItem('cart', JSON.stringify(state.cart));
}

function addToCart(productId, productName, price) {
    const existing = state.cart.find(item => item.id === productId);
    
    if (existing) {
        existing.quantity++;
    } else {
        state.cart.push({
            id: productId,
            name: productName,
            price: price,
            quantity: 1
        });
    }
    
    saveCart();
    updateCartDisplay();
    
    // Visual feedback
    const cartBtn = document.querySelector('.cart-btn');
    cartBtn.style.transform = 'scale(1.1)';
    setTimeout(() => cartBtn.style.transform = 'scale(1)', 200);
}

function updateCartQuantity(productId, delta) {
    const item = state.cart.find(i => i.id === productId);
    if (item) {
        item.quantity += delta;
        if (item.quantity <= 0) {
            removeFromCart(productId);
        } else {
            saveCart();
            updateCartDisplay();
        }
    }
}

function removeFromCart(productId) {
    state.cart = state.cart.filter(item => item.id !== productId);
    saveCart();
    updateCartDisplay();
}

function updateCartDisplay() {
    const count = state.cart.reduce((sum, item) => sum + item.quantity, 0);
    document.getElementById('cart-count').textContent = count;

    const container = document.getElementById('cart-items');
    const footer = document.getElementById('cart-footer');

    if (state.cart.length === 0) {
        container.innerHTML = '<p class="empty-cart">Your cart is empty</p>';
        footer.style.display = 'none';
        return;
    }

    const html = state.cart.map(item => `
        <div class="cart-item">
            <div class="cart-item-image">🛒</div>
            <div class="cart-item-details">
                <div class="cart-item-name">${item.name}</div>
                <div class="cart-item-price">$${item.price.toFixed(2)}</div>
                <div class="cart-item-quantity">
                    <button class="qty-btn" onclick="updateCartQuantity(${item.id}, -1)">-</button>
                    <span>${item.quantity}</span>
                    <button class="qty-btn" onclick="updateCartQuantity(${item.id}, 1)">+</button>
                </div>
            </div>
            <button class="remove-btn" onclick="removeFromCart(${item.id})">✕</button>
        </div>
    `).join('');

    container.innerHTML = html;

    // Calculate totals
    const subtotal = state.cart.reduce((sum, item) => sum + (item.price * item.quantity), 0);
    const tax = subtotal * 0.0825;
    const total = subtotal + tax;

    document.getElementById('cart-subtotal').textContent = `$${subtotal.toFixed(2)}`;
    document.getElementById('cart-tax').textContent = `$${tax.toFixed(2)}`;
    document.getElementById('cart-total').textContent = `$${total.toFixed(2)}`;
    footer.style.display = 'block';
}

function toggleCart() {
    const sidebar = document.getElementById('cart-sidebar');
    const overlay = document.getElementById('overlay');
    sidebar.classList.toggle('open');
    overlay.classList.toggle('active');
}

// Filter Functions
function filterByCategory(categoryId) {
    state.filters.category = categoryId;
    state.currentPage = 0;
    
    // Update section title
    const category = state.categories.find(c => c.id === categoryId);
    document.getElementById('section-title').textContent = 
        category ? category.name : 'All Products';
    
    renderCategories();
    loadProducts();
}

function applyFilters() {
    state.filters.organic = document.getElementById('organic-filter').checked;
    state.filters.sale = document.getElementById('sale-filter').checked;
    state.filters.inStock = document.getElementById('instock-filter').checked;
    state.filters.minPrice = parseFloat(document.getElementById('min-price').value) || null;
    state.filters.maxPrice = parseFloat(document.getElementById('max-price').value) || null;
    state.currentPage = 0;
    loadProducts();
}

function applySort() {
    state.sort = document.getElementById('sort-select').value;
    applyClientFilters();
    renderProducts();
}

function searchProducts() {
    const query = document.getElementById('search-input').value.trim();
    state.filters.search = query;
    state.currentPage = 0;
    
    if (query) {
        document.getElementById('section-title').textContent = `Search: "${query}"`;
    } else {
        document.getElementById('section-title').textContent = 'All Products';
    }
    
    loadProducts();
}

function handleSearch(event) {
    if (event.key === 'Enter') {
        searchProducts();
    }
}
