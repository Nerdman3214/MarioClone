import React from 'react'

interface HeaderProps {
  cartItemCount: number
  onCartClick: () => void
}

export const Header: React.FC<HeaderProps> = ({ cartItemCount, onCartClick }) => {
  return (
    <header className="header">
      <div className="container header-content">
        <div className="logo">
          <h1>🛒 Fresh Grocery</h1>
        </div>
        <nav className="nav">
          <a href="#products">Products</a>
          <a href="#categories">Categories</a>
          <a href="#stores">Stores</a>
          <button className="cart-btn" onClick={onCartClick}>
            🛒 Cart (<span>{cartItemCount}</span>)
          </button>
        </nav>
      </div>
    </header>
  )
}
