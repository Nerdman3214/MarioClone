"""
Grocery Store API - Main Application
FastAPI-based REST API for a grocery store like H-E-B or Walmart
"""

from fastapi import FastAPI, Depends, HTTPException, status, Security
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, Session
from pydantic import BaseModel, EmailStr
from typing import List, Optional
from datetime import datetime, timedelta
from passlib.context import CryptContext
from jose import JWTError, jwt
import os

#r=(p-c).d(p)
#p=price set by model
#c=cost per unit
#d=demand at price p

# Database configuration
# Format: postgresql://username:password@host:port/database
# Example: postgresql://postgres:password@localhost:5432/postgres
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:1234@localhost:5432/postgres"
)

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# FastAPI app
app = FastAPI(
    title="Grocery Store API",
    description="REST API for grocery store operations (H-E-B/Walmart style)",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")


# Dependency to get database session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Pydantic models for request/response
class CartItemRequest(BaseModel):
    product_id: int
    quantity: int


class UserCreate(BaseModel):
    email: EmailStr
    password: str
    first_name: str
    last_name: str
    phone: Optional[str] = None


class OrderCreate(BaseModel):
    shipping_address_id: int
    billing_address_id: int
    payment_method: str


# Root endpoint - Serve the web app
@app.get("/")
async def root():
    return FileResponse('static/index.html')


# API Info endpoint
@app.get("/api")
async def api_info():
    return {
        "message": "Grocery Store API",
        "version": "1.0.0",
        "docs": "/docs",
        "endpoints": {
            "products": "/api/products",
            "categories": "/api/categories",
            "stores": "/api/stores",
            "cart": "/api/cart/{user_id}",
            "search": "/api/search?q=query"
        }
    }


# Health check
@app.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.now()}


# ============== PRODUCT ENDPOINTS ==============

@app.get("/api/products")
async def get_products(
    skip: int = 0,
    limit: int = 50,
    category_id: Optional[int] = None,
    search: Optional[str] = None,
    is_organic: Optional[bool] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    db: Session = Depends(get_db)
):
    """Get list of products with optional filters"""
    query = """
        SELECT p.id, p.sku, p.name, p.description, p.brand, p.price, 
               p.sale_price, p.stock_quantity, p.unit, p.is_available,
               p.is_organic, p.is_gluten_free, c.name as category_name
        FROM products p
        LEFT JOIN categories c ON p.category_id = c.id
        WHERE 1=1
    """
    params = {}
    
    if category_id:
        query += " AND p.category_id = :category_id"
        params['category_id'] = category_id
    
    if search:
        search_term = f"%{search.lower()}%"
        query += " AND (LOWER(p.name) LIKE :search OR LOWER(p.description) LIKE :search)"
        params['search'] = search_term
    
    if is_organic is not None:
        query += " AND p.is_organic = :is_organic"
        params['is_organic'] = is_organic
    
    if min_price is not None:
        query += " AND p.price >= :min_price"
        params['min_price'] = min_price
    
    if max_price is not None:
        query += " AND p.price <= :max_price"
        params['max_price'] = max_price
    
    query += " ORDER BY p.name LIMIT :limit OFFSET :skip"
    params['limit'] = limit
    params['skip'] = skip
    
    result = db.execute(text(query), params)
    products = []
    for row in result:
        products.append({
            "id": row[0],
            "sku": row[1],
            "name": row[2],
            "description": row[3],
            "brand": row[4],
            "price": float(row[5]),
            "sale_price": float(row[6]) if row[6] else None,
            "stock_quantity": row[7],
            "unit": row[8],
            "is_available": row[9],
            "is_organic": row[10],
            "is_gluten_free": row[11],
            "category_name": row[12]
        })
    
    return {"products": products, "count": len(products)}


@app.get("/api/products/{product_id}")
async def get_product(product_id: int, db: Session = Depends(get_db)):
    """Get a single product by ID with full details"""
    query = """
        SELECT p.*, c.name as category_name
        FROM products p
        LEFT JOIN categories c ON p.category_id = c.id
        WHERE p.id = :product_id
    """
    result = db.execute(text(query), {"product_id": product_id}).fetchone()
    
    if not result:
        raise HTTPException(status_code=404, detail="Product not found")
    
    return {
        "id": result[0],
        "sku": result[1],
        "name": result[2],
        "description": result[3],
        "category_id": result[4],
        "brand": result[5],
        "price": float(result[6]),
        "sale_price": float(result[7]) if result[7] else None,
        "stock_quantity": result[8],
        "unit": result[9],
        "is_available": result[14],
        "is_organic": result[15],
        "is_gluten_free": result[16],
        "category_name": result[-1]
    }


# ============== CATEGORY ENDPOINTS ==============

@app.get("/api/categories")
async def get_categories(db: Session = Depends(get_db)):
    """Get all product categories with hierarchy"""
    query = """
        SELECT c.id, c.name, c.description, c.parent_id, 
               p.name as parent_name
        FROM categories c
        LEFT JOIN categories p ON c.parent_id = p.id
        ORDER BY c.parent_id NULLS FIRST, c.name
    """
    result = db.execute(text(query))
    categories = []
    for row in result:
        categories.append({
            "id": row[0],
            "name": row[1],
            "description": row[2],
            "parent_id": row[3],
            "parent_name": row[4]
        })
    
    return {"categories": categories, "count": len(categories)}


@app.get("/api/categories/{category_id}/products")
async def get_category_products(
    category_id: int,
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """Get all products in a specific category"""
    return await get_products(
        skip=skip,
        limit=limit,
        category_id=category_id,
        db=db
    )


# ============== STORE ENDPOINTS ==============

@app.get("/api/stores")
async def get_stores(
    city: Optional[str] = None,
    state: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Get all store locations with optional filters"""
    query = """
        SELECT id, name, street_address, city, state, zip_code, 
               phone, latitude, longitude
        FROM stores
        WHERE is_active = true
    """
    params = {}
    
    if city:
        query += " AND LOWER(city) = LOWER(:city)"
        params['city'] = city
    
    if state:
        query += " AND LOWER(state) = LOWER(:state)"
        params['state'] = state
    
    query += " ORDER BY name"
    
    result = db.execute(text(query), params)
    stores = []
    for row in result:
        stores.append({
            "id": row[0],
            "name": row[1],
            "street_address": row[2],
            "city": row[3],
            "state": row[4],
            "zip_code": row[5],
            "phone": row[6],
            "latitude": float(row[7]) if row[7] else None,
            "longitude": float(row[8]) if row[8] else None
        })
    
    return {"stores": stores, "count": len(stores)}


@app.get("/api/stores/{store_id}/inventory/{product_id}")
async def get_store_inventory(
    store_id: int,
    product_id: int,
    db: Session = Depends(get_db)
):
    """Check product availability at specific store"""
    query = """
        SELECT si.quantity, si.aisle, si.shelf, p.name
        FROM store_inventory si
        JOIN products p ON si.product_id = p.id
        WHERE si.store_id = :store_id AND si.product_id = :product_id
    """
    result = db.execute(
        text(query),
        {"store_id": store_id, "product_id": product_id}
    ).fetchone()
    
    if not result:
        raise HTTPException(
            status_code=404,
            detail="Product not found at this store"
        )
    
    return {
        "store_id": store_id,
        "product_id": product_id,
        "product_name": result[3],
        "quantity": result[0],
        "aisle": result[1],
        "shelf": result[2],
        "in_stock": result[0] > 0
    }


# ============== CART ENDPOINTS ==============

@app.post("/api/cart/{user_id}/items")
async def add_to_cart(
    user_id: int,
    item: CartItemRequest,
    db: Session = Depends(get_db)
):
    """Add item to user's shopping cart"""
    # Get or create cart for user
    cart_query = "SELECT id FROM carts WHERE user_id = :user_id"
    cart_result = db.execute(text(cart_query), {"user_id": user_id}).fetchone()
    
    if not cart_result:
        # Create new cart
        create_cart = """
            INSERT INTO carts (user_id) 
            VALUES (:user_id) 
            RETURNING id
        """
        cart_id = db.execute(text(create_cart), {"user_id": user_id}).fetchone()[0]
        db.commit()
    else:
        cart_id = cart_result[0]
    
    # Check if item already in cart
    check_query = """
        SELECT id, quantity FROM cart_items 
        WHERE cart_id = :cart_id AND product_id = :product_id
    """
    existing = db.execute(
        text(check_query),
        {"cart_id": cart_id, "product_id": item.product_id}
    ).fetchone()
    
    if existing:
        # Update quantity
        update_query = """
            UPDATE cart_items 
            SET quantity = quantity + :quantity 
            WHERE id = :id
        """
        db.execute(
            text(update_query),
            {"quantity": item.quantity, "id": existing[0]}
        )
    else:
        # Insert new item
        insert_query = """
            INSERT INTO cart_items (cart_id, product_id, quantity)
            VALUES (:cart_id, :product_id, :quantity)
        """
        db.execute(
            text(insert_query),
            {
                "cart_id": cart_id,
                "product_id": item.product_id,
                "quantity": item.quantity
            }
        )
    
    db.commit()
    
    return {
        "message": "Item added to cart",
        "cart_id": cart_id,
        "product_id": item.product_id,
        "quantity": item.quantity
    }


@app.get("/api/cart/{user_id}")
async def get_cart(user_id: int, db: Session = Depends(get_db)):
    """Get user's shopping cart with all items and totals"""
    query = """
        SELECT ci.id, ci.product_id, p.name, ci.quantity, 
               COALESCE(p.sale_price, p.price) as unit_price,
               COALESCE(p.sale_price, p.price) * ci.quantity as subtotal,
               p.stock_quantity, p.is_available, p.unit, p.image_url
        FROM carts c
        JOIN cart_items ci ON c.id = ci.cart_id
        JOIN products p ON ci.product_id = p.id
        WHERE c.user_id = :user_id
    """
    result = db.execute(text(query), {"user_id": user_id})
    
    items = []
    total = 0
    for row in result:
        item = {
            "id": row[0],
            "product_id": row[1],
            "product_name": row[2],
            "quantity": row[3],
            "unit_price": float(row[4]),
            "subtotal": float(row[5]),
            "in_stock": row[6] >= row[3] and row[7],
            "unit": row[8],
            "image_url": row[9]
        }
        items.append(item)
        total += float(row[5])
    
    tax_rate = 0.0825  # 8.25% sales tax
    tax = round(total * tax_rate, 2)
    
    return {
        "user_id": user_id,
        "items": items,
        "item_count": len(items),
        "subtotal": round(total, 2),
        "tax": tax,
        "total": round(total + tax, 2)
    }


@app.delete("/api/cart/{user_id}/items/{item_id}")
async def remove_from_cart(
    user_id: int,
    item_id: int,
    db: Session = Depends(get_db)
):
    """Remove item from shopping cart"""
    query = """
        DELETE FROM cart_items
        WHERE id = :item_id
        AND cart_id IN (SELECT id FROM carts WHERE user_id = :user_id)
    """
    db.execute(text(query), {"item_id": item_id, "user_id": user_id})
    db.commit()
    
    return {"message": "Item removed from cart", "item_id": item_id}


# ============== SEARCH ENDPOINT ==============

@app.get("/api/search")
async def search_products(
    q: str,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """Search products by name, description, or brand"""
    query = """
        SELECT id, sku, name, brand, price, sale_price, is_available,
               stock_quantity
        FROM products
        WHERE LOWER(name) LIKE :search 
           OR LOWER(description) LIKE :search
           OR LOWER(brand) LIKE :search
        ORDER BY 
            CASE WHEN LOWER(name) LIKE :exact_search THEN 0 ELSE 1 END,
            name
        LIMIT :limit
    """
    result = db.execute(
        text(query),
        {
            "search": f"%{q.lower()}%",
            "exact_search": q.lower(),
            "limit": limit
        }
    )
    
    products = []
    for row in result:
        products.append({
            "id": row[0],
            "sku": row[1],
            "name": row[2],
            "brand": row[3],
            "price": float(row[4]),
            "sale_price": float(row[5]) if row[5] else None,
            "is_available": row[6],
            "in_stock": row[7] > 0
        })
    
    return {"query": q, "results": products, "count": len(products)}


# ============== EMPLOYEE AUTHENTICATION ==============

# Security configuration
SECRET_KEY = os.getenv("SECRET_KEY", "grocery-secret-key-2026")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 480

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
security = HTTPBearer()


# Employee Models
class EmployeeLogin(BaseModel):
    email: EmailStr
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str
    role: str
    employee_name: str


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)


def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def get_current_employee(credentials: HTTPAuthorizationCredentials = Security(security)):
    try:
        token = credentials.credentials
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return {"email": payload.get("sub"), "role": payload.get("role")}
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid credentials")


# Create employees table on startup
@app.on_event("startup")
async def create_employee_table():
    with engine.connect() as conn:
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS employees (
                id SERIAL PRIMARY KEY,
                email VARCHAR(255) UNIQUE NOT NULL,
                password_hash VARCHAR(255) NOT NULL,
                first_name VARCHAR(100) NOT NULL,
                last_name VARCHAR(100) NOT NULL,
                role VARCHAR(50) DEFAULT 'employee',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """))
        
        # Create default admin (password: admin123)
        conn.execute(text("""
            INSERT INTO employees (email, password_hash, first_name, last_name, role)
            SELECT 'admin@grocery.com', :hash, 'Admin', 'User', 'admin'
            WHERE NOT EXISTS (SELECT 1 FROM employees WHERE email = 'admin@grocery.com')
        """), {"hash": get_password_hash("admin123")})
        
        conn.commit()


@app.post("/api/auth/login", response_model=Token)
async def employee_login(credentials: EmployeeLogin, db: Session = Depends(get_db)):
    result = db.execute(
        text("SELECT * FROM employees WHERE email = :email"),
        {"email": credentials.email}
    ).fetchone()
    
    if not result or not verify_password(credentials.password, result.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    access_token = create_access_token(
        data={"sub": result.email, "role": result.role, "employee_id": result.id}
    )
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "role": result.role,
        "employee_name": f"{result.first_name} {result.last_name}"
    }


@app.get("/api/employee/dashboard")
async def employee_dashboard(
    db: Session = Depends(get_db),
    current_employee: dict = Depends(get_current_employee)
):
    """Employee dashboard with sales statistics"""
    
    # Get total sales (simulated for now)
    total_revenue = db.execute(text("""
        SELECT COALESCE(SUM(p.price * si.quantity), 0) as revenue
        FROM store_inventory si
        JOIN products p ON si.product_id = p.id
    """)).fetchone()
    
    # Get product count
    product_count = db.execute(text("SELECT COUNT(*) FROM products")).fetchone()
    
    # Get inventory value
    inventory_value = db.execute(text("""
        SELECT COALESCE(SUM(p.price * si.quantity), 0) as value
        FROM store_inventory si
        JOIN products p ON si.product_id = p.id
    """)).fetchone()
    
    # Get top selling products (by inventory)
    top_products = db.execute(text("""
        SELECT p.name, SUM(si.quantity) as total_quantity, p.price
        FROM store_inventory si
        JOIN products p ON si.product_id = p.id
        GROUP BY p.id, p.name, p.price
        ORDER BY total_quantity DESC
        LIMIT 5
    """)).fetchall()
    
    return {
        "employee": current_employee,
        "stats": {
            "total_products": product_count[0],
            "inventory_value": float(inventory_value[0]),
            "top_products": [
                {"name": p.name, "quantity": int(p.total_quantity), "price": float(p.price)}
                for p in top_products
            ]
        }
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

