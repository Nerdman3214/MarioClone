import React from 'react'
import { ProductCard } from './ProductCard'
import type { Product } from '../types'

interface ProductGridProps {
  products: Product[]
  loading: boolean
  onAddToCart: (product: Product) => void
}

export const ProductGrid: React.FC<ProductGridProps> = ({ products, loading, onAddToCart }) => {
  if (loading) {
    return <div className="loading">Loading products...</div>
  }

  if (products.length === 0) {
    return <div className="loading">No products found</div>
  }

  return (
    <div className="products-grid">
      {products.map(product => (
        <ProductCard
          key={product.id}
          product={product}
          onAddToCart={onAddToCart}
        />
      ))}
    </div>
  )
}
