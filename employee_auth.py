"""
Employee Authentication System for Grocery Store API

Adds:
1. Employee login/registration
2. JWT token authentication
3. Role-based access (employee, manager, admin)
4. Protected analytics endpoints for employees
"""

from fastapi import Depends, HTTPException, status, Security
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, EmailStr
from passlib.context import CryptContext
from jose import JWTError, jwt
from datetime import datetime, timedelta
from typing import Optional
import os

# Security configuration
SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-change-in-production-123456789")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 480  # 8 hours

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
security = HTTPBearer()


# Pydantic Models
class EmployeeLogin(BaseModel):
    email: EmailStr
    password: str


class EmployeeCreate(BaseModel):
    email: EmailStr
    password: str
    first_name: str
    last_name: str
    role: str = "employee"  # employee, manager, admin


class Token(BaseModel):
    access_token: str
    token_type: str
    role: str
    employee_name: str


class EmployeeInfo(BaseModel):
    id: int
    email: str
    first_name: str
    last_name: str
    role: str
    created_at: datetime


# Password utilities
def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash"""
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """Hash a password"""
    return pwd_context.hash(password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    """Create JWT access token"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def decode_token(credentials: HTTPAuthorizationCredentials = Security(security)) -> dict:
    """Decode and validate JWT token"""
    token = credentials.credentials
    
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )


def get_current_employee(credentials: HTTPAuthorizationCredentials = Security(security)):
    """Extract current employee from JWT token"""
    payload = decode_token(credentials)
    email: str = payload.get("sub")
    role: str = payload.get("role")
    
    if email is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials"
        )
    
    return {"email": email, "role": role, "employee_id": payload.get("employee_id")}


def require_role(required_role: str):
    """Dependency to require specific role"""
    def role_checker(current_employee: dict = Depends(get_current_employee)):
        role_hierarchy = {"employee": 1, "manager": 2, "admin": 3}
        
        user_level = role_hierarchy.get(current_employee["role"], 0)
        required_level = role_hierarchy.get(required_role, 99)
        
        if user_level < required_level:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Requires {required_role} role or higher"
            )
        
        return current_employee
    
    return role_checker


# Database schema for employees table
EMPLOYEE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS employees (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    role VARCHAR(50) DEFAULT 'employee',
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_login TIMESTAMP
);

-- Create default admin account (password: admin123)
INSERT INTO employees (email, password_hash, first_name, last_name, role)
VALUES (
    'admin@grocery.com',
    '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYL0NLbKqLe',
    'Admin',
    'User',
    'admin'
) ON CONFLICT (email) DO NOTHING;

-- Create default manager account (password: manager123)
INSERT INTO employees (email, password_hash, first_name, last_name, role)
VALUES (
    'manager@grocery.com',
    '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYL0NLbKqLe',
    'Store',
    'Manager',
    'manager'
) ON CONFLICT (email) DO NOTHING;
"""


# ====================
# USAGE EXAMPLE (add to main.py):
# ====================
"""
from employee_auth import (
    EmployeeLogin, EmployeeCreate, Token, EmployeeInfo,
    get_password_hash, verify_password, create_access_token,
    get_current_employee, require_role, EMPLOYEE_TABLE_SQL
)

# Create employees table on startup
@app.on_event("startup")
async def create_employee_table():
    with engine.connect() as conn:
        conn.execute(text(EMPLOYEE_TABLE_SQL))
        conn.commit()

# Employee Login
@app.post("/api/auth/login", response_model=Token)
async def employee_login(credentials: EmployeeLogin, db: Session = Depends(get_db)):
    # Get employee from database
    result = db.execute(
        text("SELECT * FROM employees WHERE email = :email AND is_active = TRUE"),
        {"email": credentials.email}
    ).fetchone()
    
    if not result:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )
    
    # Verify password
    if not verify_password(credentials.password, result.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )
    
    # Update last login
    db.execute(
        text("UPDATE employees SET last_login = NOW() WHERE id = :id"),
        {"id": result.id}
    )
    db.commit()
    
    # Create access token
    access_token = create_access_token(
        data={
            "sub": result.email,
            "role": result.role,
            "employee_id": result.id
        }
    )
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "role": result.role,
        "employee_name": f"{result.first_name} {result.last_name}"
    }


# Employee Registration (admin only)
@app.post("/api/auth/register", response_model=EmployeeInfo)
async def register_employee(
    employee: EmployeeCreate,
    db: Session = Depends(get_db),
    current_employee: dict = Depends(require_role("admin"))
):
    # Check if email already exists
    existing = db.execute(
        text("SELECT id FROM employees WHERE email = :email"),
        {"email": employee.email}
    ).fetchone()
    
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Create employee
    password_hash = get_password_hash(employee.password)
    
    result = db.execute(
        text('''
            INSERT INTO employees (email, password_hash, first_name, last_name, role)
            VALUES (:email, :password_hash, :first_name, :last_name, :role)
            RETURNING id, email, first_name, last_name, role, created_at
        '''),
        {
            "email": employee.email,
            "password_hash": password_hash,
            "first_name": employee.first_name,
            "last_name": employee.last_name,
            "role": employee.role
        }
    ).fetchone()
    
    db.commit()
    
    return {
        "id": result.id,
        "email": result.email,
        "first_name": result.first_name,
        "last_name": result.last_name,
        "role": result.role,
        "created_at": result.created_at
    }


# Get Current Employee Info
@app.get("/api/auth/me", response_model=EmployeeInfo)
async def get_current_employee_info(
    db: Session = Depends(get_db),
    current_employee: dict = Depends(get_current_employee)
):
    result = db.execute(
        text("SELECT * FROM employees WHERE email = :email"),
        {"email": current_employee["email"]}
    ).fetchone()
    
    if not result:
        raise HTTPException(status_code=404, detail="Employee not found")
    
    return {
        "id": result.id,
        "email": result.email,
        "first_name": result.first_name,
        "last_name": result.last_name,
        "role": result.role,
        "created_at": result.created_at
    }


# Protected Endpoint Example (employees only)
@app.get("/api/employee/dashboard")
async def employee_dashboard(
    current_employee: dict = Depends(get_current_employee)
):
    return {
        "message": f"Welcome to employee dashboard",
        "employee": current_employee["email"],
        "role": current_employee["role"]
    }


# Protected Endpoint Example (managers only)
@app.get("/api/manager/analytics")
async def manager_analytics(
    db: Session = Depends(get_db),
    current_employee: dict = Depends(require_role("manager"))
):
    # Get sales analytics
    return {
        "message": "Manager analytics",
        "employee": current_employee["email"]
    }
"""
