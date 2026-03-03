# Real Grocery Store Pricing Metrics
# What Walmart, HEB, and other retailers actually track

## 1. KEY PERFORMANCE INDICATORS (KPIs)

### Profitability Metrics:
- **Gross Margin**: (Price - Cost) / Price
  Example: Milk at $3.99 with $2.50 cost = 37.3% margin
  
- **Contribution Margin**: Revenue - Variable Costs
  High-volume items (bread, milk) vs high-margin items (organics, prepared foods)

- **Price Elasticity**: How demand changes with price
  * Elastic items (price sensitive): Milk, eggs, bread, produce
  * Inelastic items (less sensitive): Medicine, baby formula, specialty items

### Inventory Metrics:
- **Inventory Turnover**: How quickly products sell
  * Perishables: 2-7 days (dairy, meat, produce)
  * Dry goods: 30-90 days (canned goods, pasta)
  
- **Stockout Rate**: How often items are out of stock
  Target: <2% for high-demand items

- **Shrinkage**: Product loss from spoilage, damage, theft
  Industry average: 1.5-2% of sales

### Demand Metrics:
- **Sales Velocity**: Units sold per day/week
- **Basket Size**: Average items per transaction
- **Attachment Rate**: Items bought together (beer + chips)


## 2. PRICING STRATEGIES USED BY WALMART/HEB

### Loss Leaders:
- Sell popular items at cost or below to drive store traffic
- Examples: Rotisserie chicken ($4.99), milk, eggs
- Make profit on other items customers buy during visit

### Category Management:
- **Essential/Staples** (Low margin, high volume): 10-20% margin
  * Milk, bread, eggs, water
  
- **Premium/Organic** (High margin, lower volume): 30-50% margin
  * Organic produce, specialty cheese, prepared meals
  
- **Private Label** (Store brand, medium margin): 25-35% margin
  * HEB brand, Great Value (Walmart)

### Dynamic Pricing:
- **Time-based**: 
  * Morning: Full price (breakfast items)
  * Evening: Markdowns on bakery/deli (day-old)
  
- **Demand-based**: Your AI model does this!
  * High demand → Higher prices
  * Low demand → Promotions/discounts
  
- **Competitive**: 
  * Price matching against competitors
  * Zone pricing (different prices by location)

### Markdown Strategy (Perishables):
- 3 days to expiration: 20% off
- 2 days to expiration: 30% off
- 1 day to expiration: 50% off
- Day of expiration: 75% off or donate


## 3. WHAT YOUR AI MODEL LEARNED (From test_pricing.py results)

✓ **Low Demand (50 units)**: Dropped price $3.99 → $2.99
  * Real-world equivalent: Slow-moving inventory clearance
  * Retail action: Run promotion, bundle deals, or feature in ad

✓ **Normal Demand (150 units)**: Maintained price at $3.99
  * Real-world equivalent: Steady state pricing
  * Retail action: Monitor competitors, maintain inventory

✓ **High Demand (250 units)**: Raised price $3.99 → $4.99
  * Real-world equivalent: Supply shortage or seasonal demand
  * Retail action: Maximize profit during high-demand periods


## 4. METRICS YOU SHOULD TRACK IN YOUR API

Here's what to add to your grocery store API to match real systems:

### Product-Level:
```sql
SELECT 
    product_name,
    current_price,
    cost_per_unit,
    (current_price - cost_per_unit) / current_price * 100 as margin_pct,
    units_sold_last_30_days,
    revenue_last_30_days,
    inventory_on_hand,
    days_until_expiration
FROM products
```

### Category-Level:
```sql
SELECT 
    category,
    COUNT(*) as num_products,
    AVG(margin_pct) as avg_margin,
    SUM(revenue) as total_revenue,
    SUM(units_sold) as total_units
FROM products
GROUP BY category
```

### Store-Level:
```sql
SELECT 
    store_name,
    total_daily_transactions,
    average_basket_size,
    average_transaction_value,
    inventory_turnover_rate,
    stockout_incidents
FROM stores
```


## 5. REAL-WORLD EXAMPLES

### Walmart Strategies:
- "Everyday Low Prices" (EDLP): Consistent pricing, few sales
- Bulk buying power → Lower costs → Lower prices
- High inventory turnover (30-45 days average)

### HEB Strategies:
- Mix of EDLP and promotional pricing
- Strong private label (HEB brand = 30% margin vs 15% national brands)
- Local pricing (Texas-specific products, regional preferences)
- Heavy markdowns on perishables to reduce waste

### Target Strategies:
- "Cheap Chic": Higher margins on trendy items
- Loss leaders on essentials
- Focus on basket size over individual item profit


## 6. DASHBOARD METRICS (What managers look at daily)

### Morning Report:
- Yesterday's sales vs forecast
- Stockouts needing immediate reorder
- Perishables expiring today (markdown alerts)

### Weekly Review:
- Category performance (which categories over/under-performing)
- Price changes by competitors
- Promotional effectiveness

### Monthly Analysis:
- Inventory turnover by category
- Shrinkage rates
- Profit margins by department
- Customer traffic patterns


## 7. YOUR NEXT STEPS

To make your API more realistic, consider adding:

1. **Expiration tracking**: 
   - Add expiration_date to products table
   - Auto-markdown logic for approaching expiration

2. **Competitor pricing**:
   - Track competitor prices
   - Trigger price adjustments when undercut

3. **Demand forecasting**:
   - Seasonal patterns (ice cream in summer, soup in winter)
   - Day-of-week patterns (busy weekends)

4. **Promotion engine**:
   - Bundle deals (buy 2 get 1 free)
   - Loyalty discounts
   - Digital coupons

5. **Inventory alerts**:
   - Low stock warnings
   - Overstock alerts (excess inventory)
   - Auto-reorder triggers
