import React from 'react'
import type { Product } from '../types'

interface ProductCardProps {
  product: Product
  onAddToCart: (product: Product) => void
}

export const ProductCard: React.FC<ProductCardProps> = ({ product, onAddToCart }) => {
  const price = product.sale_price || product.price
  const hasDiscount = product.sale_price && product.sale_price < product.price
  const isInStock = product.is_available && (product.stock_quantity > 0 || product.in_stock)

  return (
    <div className="product-card">
      <div className="product-image">🛒</div>
      
      {product.is_organic && (
        <span className="product-badge badge-organic">Organic</span>
      )}
      {hasDiscount && (
        <span className="product-badge badge-sale">Sale</span>
      )}

      <h3 className="product-name">{product.name}</h3>
      
      {product.brand && (
        <p className="product-brand">{product.brand}</p>
      )}

      <div className="product-price">
        <span className="price-current">${price.toFixed(2)}</span>
        {hasDiscount && (
          <span className="price-original">${product.price.toFixed(2)}</span>
        )}
      </div>

      <p className={`product-stock ${isInStock ? 'in-stock' : 'out-of-stock'}`}>
        {isInStock ? '✓ In Stock' : '✗ Out of Stock'}
      </p>

      <button
        className="add-to-cart-btn"
        onClick={() => onAddToCart(product)}
        disabled={!isInStock}
      >
        {isInStock ? 'Add to Cart' : 'Out of Stock'}
      </button>
    </div>
  )
}
