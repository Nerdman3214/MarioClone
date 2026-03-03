import axios from 'axios'
import type { 
  Product, 
  Category, 
  Store,
  ProductsResponse,
  CategoriesResponse,
  StoresResponse,
  SearchResponse
} from '../types'

const API_URL = import.meta.env.VITE_API_URL || '/api'

const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

interface FetchProductsParams {
  skip?: number
  limit?: number
  categoryId?: number | null
  isOrganic?: boolean
  minPrice?: number | null
  maxPrice?: number | null
}

export const fetchProducts = async (params: FetchProductsParams = {}): Promise<Product[]> => {
  const queryParams = new URLSearchParams()
  
  if (params.skip) queryParams.append('skip', params.skip.toString())
  if (params.limit) queryParams.append('limit', params.limit.toString())
  if (params.categoryId) queryParams.append('category_id', params.categoryId.toString())
  if (params.isOrganic !== undefined) queryParams.append('is_organic', params.isOrganic.toString())
  if (params.minPrice) queryParams.append('min_price', params.minPrice.toString())
  if (params.maxPrice) queryParams.append('max_price', params.maxPrice.toString())

  const { data } = await api.get<ProductsResponse>(`/products?${queryParams}`)
  return data.products
}

export const fetchProduct = async (id: number): Promise<Product> => {
  const { data } = await api.get<Product>(`/products/${id}`)
  return data
}

export const fetchCategories = async (): Promise<Category[]> => {
  const { data } = await api.get<CategoriesResponse>('/categories')
  return data.categories
}

export const fetchStores = async (city?: string, state?: string): Promise<Store[]> => {
  const queryParams = new URLSearchParams()
  if (city) queryParams.append('city', city)
  if (state) queryParams.append('state', state)

  const { data } = await api.get<StoresResponse>(`/stores?${queryParams}`)
  return data.stores
}

export const searchProducts = async (query: string, limit = 50): Promise<Product[]> => {
  const { data } = await api.get<SearchResponse>(`/search?q=${encodeURIComponent(query)}&limit=${limit}`)
  return data.results
}

export const addToCart = async (userId: number, productId: number, quantity: number) => {
  const { data } = await api.post(`/cart/${userId}/items`, {
    product_id: productId,
    quantity
  })
  return data
}

export const getCart = async (userId: number) => {
  const { data } = await api.get(`/cart/${userId}`)
  return data
}

export const removeFromCart = async (userId: number, itemId: number) => {
  const { data } = await api.delete(`/cart/${userId}/items/${itemId}`)
  return data
}
