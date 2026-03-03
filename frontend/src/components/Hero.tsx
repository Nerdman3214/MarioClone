import React, { useState } from 'react'

interface HeroProps {
  onSearch: (query: string) => void
}

export const Hero: React.FC<HeroProps> = ({ onSearch }) => {
  const [searchQuery, setSearchQuery] = useState('')

  const handleSearch = () => {
    onSearch(searchQuery)
  }

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter') {
      handleSearch()
    }
  }

  return (
    <section className="hero">
      <div className="container">
        <h2>Fresh Quality Groceries Delivered</h2>
        <p>Browse thousands of products from your favorite local stores</p>
        
        <div className="search-container">
          <input
            type="text"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            onKeyPress={handleKeyPress}
            placeholder="Search for products, brands, or categories..."
          />
          <button onClick={handleSearch}>Search</button>
        </div>
      </div>
    </section>
  )
}
