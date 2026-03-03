import React from 'react'
import type { Category, Filters } from '../types'

interface SidebarProps {
  categories: Category[]
  filters: Filters
  onFilterChange: (filters: Partial<Filters>) => void
}

export const Sidebar: React.FC<SidebarProps> = ({ categories, filters, onFilterChange }) => {
  const topLevelCategories = categories.filter(cat => !cat.parent_id)

  return (
    <aside className="sidebar">
      <div className="filter-section">
        <h3>Categories</h3>
        <div className="categories-list">
          <div
            className={`category-item ${filters.category === null ? 'active' : ''}`}
            onClick={() => onFilterChange({ category: null })}
          >
            All Products
          </div>
          {topLevelCategories.map(category => (
            <div
              key={category.id}
              className={`category-item ${filters.category === category.id ? 'active' : ''}`}
              onClick={() => onFilterChange({ category: category.id })}
            >
              {category.name}
            </div>
          ))}
        </div>
      </div>

      <div className="filter-section">
        <h3>Filters</h3>
        <label className="checkbox-label">
          <input
            type="checkbox"
            checked={filters.organic}
            onChange={(e) => onFilterChange({ organic: e.target.checked })}
          />
          Organic Only
        </label>
        <label className="checkbox-label">
          <input
            type="checkbox"
            checked={filters.sale}
            onChange={(e) => onFilterChange({ sale: e.target.checked })}
          />
          On Sale
        </label>
        <label className="checkbox-label">
          <input
            type="checkbox"
            checked={filters.inStock}
            onChange={(e) => onFilterChange({ inStock: e.target.checked })}
          />
          In Stock Only
        </label>
      </div>

      <div className="filter-section">
        <h3>Price Range</h3>
        <div className="price-inputs">
          <input
            type="number"
            placeholder="Min"
            step="0.01"
            value={filters.minPrice || ''}
            onChange={(e) => onFilterChange({ 
              minPrice: e.target.value ? parseFloat(e.target.value) : null 
            })}
          />
          <span>to</span>
          <input
            type="number"
            placeholder="Max"
            step="0.01"
            value={filters.maxPrice || ''}
            onChange={(e) => onFilterChange({ 
              maxPrice: e.target.value ? parseFloat(e.target.value) : null 
            })}
          />
        </div>
      </div>
    </aside>
  )
}
