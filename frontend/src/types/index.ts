export interface Product {
  id: number
  sku: string
  name: string
  description?: string
  brand?: string
  price: number
  sale_price?: number
  stock_quantity: number
  unit: string
  is_available: boolean
  is_organic: boolean
  is_gluten_free: boolean
  category_id?: number
  category_name?: string
  image_url?: string
  in_stock?: boolean
}

export interface Category {
  id: number
  name: string
  description?: string
  parent_id?: number
  parent_name?: string
}

export interface Store {
  id: number
  name: string
  street_address: string
  city: string
  state: string
  zip_code: string
  phone?: string
  latitude?: number
  longitude?: number
}

export interface CartItem {
  id: number
  name: string
  price: number
  quantity: number
}

export interface Filters {
  category: number | null
  organic: boolean
  sale: boolean
  inStock: boolean
  minPrice: number | null
  maxPrice: number | null
  search: string
}

export interface ProductsResponse {
  products: Product[]
  count: number
}

export interface CategoriesResponse {
  categories: Category[]
  count: number
}

export interface StoresResponse {
  stores: Store[]
  count: number
}

export interface SearchResponse {
  query: string
  results: Product[]
  count: number
}
