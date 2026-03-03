import { useState, useEffect } from 'react'
import { Header } from './components/Header'
import { Hero } from './components/Hero'
import { Sidebar } from './components/Sidebar'
import { ProductGrid } from './components/ProductGrid'
import { StoreLocations } from './components/StoreLocations'
import { CartSidebar } from './components/CartSidebar'
import { fetchProducts, fetchCategories, fetchStores, searchProducts } from './api/client'
import type { Product, Category, Store, CartItem, Filters } from './types'
import './App.css'

function App() {
  const [products, setProducts] = useState<Product[]>([])
  const [categories, setCategories] = useState<Category[]>([])
  const [stores, setStores] = useState<Store[]>([])
  const [cart, setCart] = useState<CartItem[]>([])
  const [cartOpen, setCartOpen] = useState(false)
  const [loading, setLoading] = useState(true)
  
  const [filters, setFilters] = useState<Filters>({
    category: null,
    organic: false,
    sale: false,
    inStock: false,
    minPrice: null,
    maxPrice: null,
    search: ''
  })

  const [sortBy, setSortBy] = useState<'name' | 'price-low' | 'price-high'>('name')

  // Load initial data
  useEffect(() => {
    loadInitialData()
    loadCartFromStorage()
  }, [])

  // Load products when filters change
  useEffect(() => {
    loadProducts()
  }, [filters])

  const loadInitialData = async () => {
    const [categoriesData, storesData] = await Promise.all([
      fetchCategories(),
      fetchStores()
    ])
    setCategories(categoriesData)
    setStores(storesData)
  }

  const loadProducts = async () => {
    setLoading(true)
    try {
      let productsData: Product[]
      
      if (filters.search) {
        productsData = await searchProducts(filters.search)
      } else {
        productsData = await fetchProducts({
          categoryId: filters.category,
          isOrganic: filters.organic || undefined,
          minPrice: filters.minPrice,
          maxPrice: filters.maxPrice
        })
      }

      // Apply client-side filters
      let filtered = productsData

      if (filters.sale) {
        filtered = filtered.filter(p => p.sale_price && p.sale_price < p.price)
      }

      if (filters.inStock) {
        filtered = filtered.filter(p => p.is_available && (p.stock_quantity > 0 || p.in_stock))
      }

      // Sort
      filtered.sort((a, b) => {
        const priceA = a.sale_price || a.price
        const priceB = b.sale_price || b.price
        
        switch (sortBy) {
          case 'price-low':
            return priceA - priceB
          case 'price-high':
            return priceB - priceA
          default:
            return a.name.localeCompare(b.name)
        }
      })

      setProducts(filtered)
    } catch (error) {
      console.error('Error loading products:', error)
    } finally {
      setLoading(false)
    }
  }

  const loadCartFromStorage = () => {
    const saved = localStorage.getItem('cart')
    if (saved) {
      setCart(JSON.parse(saved))
    }
  }

  const saveCartToStorage = (cartItems: CartItem[]) => {
    localStorage.setItem('cart', JSON.stringify(cartItems))
  }

  const addToCart = (product: Product) => {
    const existing = cart.find(item => item.id === product.id)
    let newCart: CartItem[]

    if (existing) {
      newCart = cart.map(item =>
        item.id === product.id
          ? { ...item, quantity: item.quantity + 1 }
          : item
      )
    } else {
      const newItem: CartItem = {
        id: product.id,
        name: product.name,
        price: product.sale_price || product.price,
        quantity: 1
      }
      newCart = [...cart, newItem]
    }

    setCart(newCart)
    saveCartToStorage(newCart)
  }

  const updateCartQuantity = (productId: number, delta: number) => {
    const newCart = cart
      .map(item =>
        item.id === productId
          ? { ...item, quantity: item.quantity + delta }
          : item
      )
      .filter(item => item.quantity > 0)

    setCart(newCart)
    saveCartToStorage(newCart)
  }

  const removeFromCart = (productId: number) => {
    const newCart = cart.filter(item => item.id !== productId)
    setCart(newCart)
    saveCartToStorage(newCart)
  }

  const updateFilters = (newFilters: Partial<Filters>) => {
    setFilters(prev => ({ ...prev, ...newFilters }))
  }

  return (
    <>
      <Header 
        cartItemCount={cart.reduce((sum, item) => sum + item.quantity, 0)}
        onCartClick={() => setCartOpen(true)}
      />
      
      <Hero onSearch={(query) => updateFilters({ search: query })} />

      <main className="main-container">
        <Sidebar
          categories={categories}
          filters={filters}
          onFilterChange={updateFilters}
        />

        <section className="products-section">
          <div className="section-header">
            <h2>
              {filters.search 
                ? `Search: "${filters.search}"` 
                : filters.category 
                  ? categories.find(c => c.id === filters.category)?.name 
                  : 'All Products'}
            </h2>
            <select 
              value={sortBy} 
              onChange={(e) => setSortBy(e.target.value as any)}
              className="sort-select"
            >
              <option value="name">Sort by Name</option>
              <option value="price-low">Price: Low to High</option>
              <option value="price-high">Price: High to Low</option>
            </select>
          </div>

          <ProductGrid
            products={products}
            loading={loading}
            onAddToCart={addToCart}
          />
        </section>
      </main>

      <StoreLocations stores={stores} />

      <CartSidebar
        cart={cart}
        isOpen={cartOpen}
        onClose={() => setCartOpen(false)}
        onUpdateQuantity={updateCartQuantity}
        onRemove={removeFromCart}
      />

      <div 
        className={`overlay ${cartOpen ? 'active' : ''}`}
        onClick={() => setCartOpen(false)}
      />
    </>
  )
}

export default App
