# 🏪 AI-Powered Grocery Store Simulation

A complete grocery store ecosystem featuring **dual AI agents** (pricing optimization vs. customer behavior) with employee dashboard monitoring.

## 🎯 Overview

This project simulates a realistic grocery store where:
- **Pricing AI** (Q-learning) optimizes product prices to maximize profit
- **Customer AI** (Q-learning) makes purchasing decisions based on price, quality, and preferences
- **Employees** monitor the AI battle through a real-time dashboard
- **Feedback Loop** demonstrates emergent market behavior

## 🤖 AI Agents

### 1. Pricing Agent (`AgentPricing.py`)
- **Algorithm**: Q-learning reinforcement learning
- **Objective**: Maximize profit by finding optimal prices
- **Features**:
  - 10 demand levels × 3 price actions
  - Elasticity-based demand modeling
  - Profit rewards with price change penalties
  - Learns to increase prices on high demand, decrease on low demand

### 2. Customer Agents (`CustomerAgent.py`)
- **Algorithm**: Q-learning with utility functions
- **Population**: 50 diverse shoppers with varied traits
- **Features**:
  - Price sensitivity (0.3 - 0.9)
  - Brand loyalty (0.1 - 0.6)
  - Budget constraints ($50 - $300)
  - Exploration vs exploitation decisions
  - Learning from purchase satisfaction

## 🚀 Quick Start

### Prerequisites
```bash
# Python 3.12+
# PostgreSQL running on localhost:5432
```

### 1. Setup Database
```bash
# Database: postgres
# Password: 1234
# Tables created automatically on first run
```

### 2. Install Dependencies
```bash
pip install fastapi uvicorn sqlalchemy psycopg2-binary pandas numpy
```

### 3. Start Backend
```bash
python3 main.py
# Server runs on http://localhost:8000
```

### 4. Access Systems

**Customer Website**
```
http://localhost:8000/static/index.html
```

**Employee Dashboard**
```
http://localhost:8000/static/employee.html
Login: admin@grocery.com
Password: admin123
```

**API Documentation**
```
http://localhost:8000/docs
```

## 🎮 Running Simulations

### Full Ecosystem Simulation
```bash
python3 simulation_runner.py
```
**Runs**: 14-day simulation with pricing AI vs customer AI  
**Output**: Daily revenue, profit margins, sales patterns, AI learning progress

### Customer Behavior Demo
```bash
python3 CustomerAgent.py
```
**Demonstrates**: 50 customers shopping for 7 days

### Pricing AI Demo
```bash
python3 test_pricing.py
```
**Shows**: Q-learning training, pricing recommendations, demand response

### Store Metrics Dashboard
```bash
python3 check_metrics.py
```
**Displays**: Current inventory, product sales, pricing opportunities

## 📊 Database Schema

**16 Tables**:
- `products` - 27 items (milk, bread, eggs, etc.)
- `categories` - 19 categories (Dairy, Bakery, Produce, etc.)
- `stores` - 4 Texas locations
- `store_inventory` - Stock levels per store
- `customers` - Customer accounts
- `shopping_carts` - Active carts
- `orders`, `order_items` - Purchase history
- `employees` - Staff with JWT authentication
- *+ 7 more tables for relationships*

## 🔐 Authentication

**JWT-based security** with role-based access:
- **Admin**: Full access to all metrics
- **Manager**: Store-level analytics
- **Employee**: Basic product viewing

**Default Admin Account**:
```
Email: admin@grocery.com
Password: admin123
```

## 📈 Key Features

### 1. Dynamic Pricing
- AI learns optimal prices through trial and error
- Responds to demand elasticity
- Balances profit vs. sales volume

### 2. Customer Simulation
- 50 unique AI customers with diverse preferences
- Learn brand loyalty from satisfaction
- Budget-conscious purchasing decisions
- Realistic shopping frequency (15% daily)

### 3. Employee Dashboard
- Real-time inventory tracking
- Top product performance
- Quick actions for simulations
- Secure JWT authentication

### 4. Market Dynamics
- Pricing changes affect customer purchases
- Customer behavior influences pricing decisions
- Emergent market equilibrium
- Realistic economic feedback loops

## 📁 Project Structure

```
MarioClone/
├── main.py                    # FastAPI backend (663 lines)
├── AgentPricing.py           # Q-learning pricing agent (271 lines)
├── CustomerAgent.py          # Customer behavior simulation (484 lines)
├── simulation_runner.py      # Integrated simulation (327 lines)
├── employee_auth.py          # Auth reference documentation
├── test_pricing.py           # Pricing demo script
├── check_metrics.py          # Metrics dashboard
├── GROCERY_METRICS_GUIDE.md  # Retail strategy guide
├── static/
│   ├── index.html           # Customer storefront
│   └── employee.html        # Employee dashboard
└── frontend/                # React TypeScript UI
```

## 🧪 Testing

### Test Authentication
```bash
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@grocery.com","password":"admin123"}'
```

### Test Protected Endpoint
```bash
curl http://localhost:8000/api/employee/dashboard \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

### Run Full Test Suite
```bash
# Test pricing AI
python3 test_pricing.py

# Test customer behavior
python3 CustomerAgent.py

# Test integrated simulation
python3 simulation_runner.py
```

## 🔍 Monitoring Results

### What to Watch
- **Revenue Trends**: Does pricing AI find profitable equilibrium?
- **Customer Satisfaction**: Do customers adapt or leave?
- **Price Evolution**: Which products stabilize vs. fluctuate?
- **Profit Margins**: Does AI improve margins over time?

### Expected Behaviors
- High-demand products: Prices increase
- Low-demand products: Prices decrease (markdown)
- Loss leaders: Some items priced at cost to drive traffic
- Brand loyalty: Repeat customers less price-sensitive

## 💡 Future Enhancements

- [ ] WebSocket real-time dashboard updates
- [ ] Historical charts (Chart.js/D3.js)
- [ ] A/B testing different pricing strategies
- [ ] Seasonal demand patterns
- [ ] Competitor pricing integration
- [ ] Customer segmentation analytics
- [ ] Inventory prediction ML model

## 🐛 Troubleshooting

**Database Connection Failed**
```bash
# Check PostgreSQL is running
sudo systemctl status postgresql

# Verify password in main.py
DATABASE_URL = "postgresql://postgres:1234@localhost/postgres"
```

**Import Errors**
```bash
pip install --upgrade fastapi uvicorn sqlalchemy psycopg2-binary pandas numpy
```

**Port Already in Use**
```bash
# Kill process on port 8000
lsof -ti:8000 | xargs kill -9
```

---

**Built with**: FastAPI • PostgreSQL • Q-learning • Reinforcement Learning • JWT Auth

**AI Agents**: 1 Pricing Agent + 50 Customer Agents = Market Dynamics ✨
