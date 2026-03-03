import React from 'react'
import type { Store } from '../types'

interface StoreLocationsProps {
  stores: Store[]
}

export const StoreLocations: React.FC<StoreLocationsProps> = ({ stores }) => {
  if (stores.length === 0) {
    return null
  }

  return (
    <section className="stores-section" id="stores">
      <div className="container">
        <h2>Our Store Locations</h2>
        <div className="stores-grid">
          {stores.map(store => (
            <div key={store.id} className="store-card">
              <h3 className="store-name">{store.name}</h3>
              <p className="store-address">
                {store.street_address}<br />
                {store.city}, {store.state} {store.zip_code}
              </p>
              {store.phone && (
                <p className="store-phone">📞 {store.phone}</p>
              )}
            </div>
          ))}
        </div>
      </div>
    </section>
  )
}
