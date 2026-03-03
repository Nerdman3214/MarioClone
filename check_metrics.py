#!/usr/bin/env python3
"""
Query your grocery store API to see real pricing metrics
like Walmart/HEB would track
"""
import requests
import pandas as pd
from sqlalchemy import create_engine, text

API_BASE_URL = "http://localhost:8000/api"
DATABASE_URL = "postgresql://postgres:1234@localhost:5432/postgres"

def get_api(endpoint):
    """Get data from API"""
    response = requests.get(f"{API_BASE_URL}{endpoint}")
    if response.status_code == 200:
        return response.json()
    else:
        print(f"API Error: {response.status_code}")
        return []

def query_db(query):
    """Query database directly"""
    engine = create_engine(DATABASE_URL)
    with engine.connect() as conn:
        result = conn.execute(text(query))
        return pd.DataFrame(result.fetchall(), columns=result.keys())

print("=" * 80)
print("GROCERY STORE PRICING DASHBOARD")
print("=" * 80)

# 1. Product Overview
print("\n📦 PRODUCT OVERVIEW")
print("-" * 80)
products_data = get_api("/products")
if products_data and 'products' in products_data:
    df = pd.DataFrame(products_data['products'])
elif products_data:
    df = pd.DataFrame(products_data)
else:
    df = pd.DataFrame()
if len(df) > 0:
    print(f"Total Products: {len(df)}")
    print(f"Price Range: ${df['price'].min():.2f} - ${df['price'].max():.2f}")
    print(f"Average Price: ${df['price'].mean():.2f}")
    print(f"Median Price: ${df['price'].median():.2f}")
    
    print("\n💰 Most Expensive Products:")
    top_5 = df.nlargest(5, 'price')[['name', 'price']]
    for idx, row in top_5.iterrows():
        print(f"  • {row['name']}: ${row['price']:.2f}")
else:
    print("No products found")

# 2. Category Analysis
print("\n\n📂 CATEGORY ANALYSIS")
print("-" * 80)
categories_data = get_api("/categories")
if categories_data and 'categories' in categories_data:
    cat_df = pd.DataFrame(categories_data['categories'])
elif categories_data:
    cat_df = pd.DataFrame(categories_data)
else:
    cat_df = pd.DataFrame()

if len(cat_df) > 0:
    print(f"Total Categories: {len(cat_df)}")
    
    # Get products per category
    category_stats = query_db("""
        SELECT 
            c.name as category,
            COUNT(p.id) as product_count,
            AVG(p.price) as avg_price,
            MIN(p.price) as min_price,
            MAX(p.price) as max_price
        FROM categories c
        LEFT JOIN products p ON c.id = p.category_id
        GROUP BY c.name
        ORDER BY product_count DESC
    """)
    
    print("\nProducts by Category:")
    for idx, row in category_stats.iterrows():
        if row['product_count'] > 0:
            print(f"  • {row['category']}: {int(row['product_count'])} products")
            print(f"    Price range: ${row['min_price']:.2f} - ${row['max_price']:.2f} (avg: ${row['avg_price']:.2f})")

# 3. Store Inventory
print("\n\n🏪 STORE INVENTORY")
print("-" * 80)
stores_data = get_api("/stores")
if stores_data and 'stores' in stores_data:
    stores_list = stores_data['stores']
elif stores_data:
    stores_list = stores_data
else:
    stores_list = []

if stores_list:
    print(f"Total Stores: {len(stores_list)}")
    
    store_inventory = query_db("""
        SELECT 
            s.name as store,
            COUNT(DISTINCT si.product_id) as unique_products,
            SUM(si.quantity) as total_units,
            SUM(si.quantity * p.price) as inventory_value
        FROM stores s
        LEFT JOIN store_inventory si ON s.id = si.store_id
        LEFT JOIN products p ON si.product_id = p.id
        GROUP BY s.name
        ORDER BY inventory_value DESC
    """)
    
    print("\nInventory by Store:")
    for idx, row in store_inventory.iterrows():
        print(f"  • {row['store']}")
        unique_prods = int(row['unique_products']) if row['unique_products'] and not pd.isna(row['unique_products']) else 0
        total_units = int(row['total_units']) if row['total_units'] and not pd.isna(row['total_units']) else 0
        inv_value = float(row['inventory_value']) if row['inventory_value'] and not pd.isna(row['inventory_value']) else 0.0
        print(f"    Products: {unique_prods}")
        print(f"    Total Units: {total_units}")
        print(f"    Inventory Value: ${inv_value:.2f}")

# 4. Pricing Recommendations (What your AI would optimize)
print("\n\n🤖 AI PRICING OPPORTUNITIES")
print("-" * 80)
print("These products could benefit from dynamic pricing:")

# Check for high-inventory items (potential price reduction)
high_inventory = query_db("""
    SELECT 
        p.name,
        p.price,
        SUM(si.quantity) as total_inventory,
        COUNT(si.store_id) as num_stores
    FROM products p
    JOIN store_inventory si ON p.id = si.product_id
    GROUP BY p.id, p.name, p.price
    HAVING SUM(si.quantity) > 100
    ORDER BY total_inventory DESC
    LIMIT 5
""")

if len(high_inventory) > 0:
    print("\n⚠️  High Inventory (Consider Price Reduction):")
    for idx, row in high_inventory.iterrows():
        price = float(row['price'])
        print(f"  • {row['name']}: {int(row['total_inventory'])} units @ ${price:.2f}")
        print(f"    AI Suggestion: Drop to ${price * 0.85:.2f} (-15%) to boost sales")

# 5. Summary Metrics
print("\n\n📊 SUMMARY METRICS (Like Walmart/HEB Dashboard)")
print("-" * 80)

total_products = len(df) if len(df) > 0 else 0
total_stores = len(stores_list) if stores_list else 0
avg_price = df['price'].mean() if len(df) > 0 else 0
total_inventory_value = (store_inventory['inventory_value'].sum() 
                         if len(store_inventory) > 0 else 0)

print(f"""
Business Overview:
  • Total Products: {total_products}
  • Total Stores: {total_stores}
  • Total Inventory Value: ${total_inventory_value:,.2f}
  • Average Product Price: ${avg_price:.2f}

Key Insights:
  • Your AI model can optimize pricing for {total_products} products
  • Focus on high-inventory items to reduce carrying costs
  • Monitor price elasticity by category
  • Track sales velocity to identify fast/slow movers
""")

print("\n" + "=" * 80)
print("💡 TIP: Run your AgentPricing model on specific products to optimize pricing!")
print("   Example: python3 test_pricing.py")
print("=" * 80)
