"""
Integrated Grocery Store Simulation
Combines pricing AI with customer behavior AI to simulate a complete grocery store ecosystem.

This simulation demonstrates:
1. Pricing Agent (AgentPricing) - Optimizes prices using Q-learning
2. Customer Agents (CustomerPopulation) - React to prices and make purchases
3. Feedback Loop - Pricing decisions affect customer behavior, sales affect pricing
"""

import sys
import time
from datetime import datetime, timedelta
import random
import pandas as pd
from AgentPricing import PricingAgent
from CustomerAgent import CustomerAgent, CustomerPopulation


class GroceryStoreSimulation:
    """Main simulation orchestrator combining pricing and customer agents"""
    
    def __init__(self, num_customers=50, simulation_days=30):
        self.num_customers = num_customers
        self.simulation_days = simulation_days
        
        # Initialize sample products (in real scenario, load from database)
        self.products = self._create_sample_products()
        
        # Initialize pricing agents for each product
        self.pricing_agents = {}
        for product in self.products:
            self.pricing_agents[product['id']] = PricingAgent(
                product_id=product['id'],
                initial_price=product['price'],
                cost=product['cost']
            )
        
        # Initialize customer population
        self.customers = CustomerPopulation(num_customers)
        
        # Track simulation metrics
        self.daily_metrics = []
        self.sales_history = []
        
    def _create_sample_products(self):
        """Create sample product catalog"""
        return [
            {
                'id': 1,
                'name': 'Fresh Milk (1 Gallon)',
                'price': 3.99,
                'cost': 2.50,
                'category': 'Dairy',
                'quality': 0.85
            },
            {
                'id': 2,
                'name': 'Organic Eggs (12 ct)',
                'price': 4.99,
                'cost': 3.20,
                'category': 'Dairy',
                'quality': 0.90
            },
            {
                'id': 3,
                'name': 'Whole Wheat Bread',
                'price': 2.49,
                'cost': 1.30,
                'category': 'Bakery',
                'quality': 0.75
            },
            {
                'id': 4,
                'name': 'Bananas (per lb)',
                'price': 0.59,
                'cost': 0.30,
                'category': 'Produce',
                'quality': 0.80
            },
            {
                'id': 5,
                'name': 'Ground Beef (1 lb)',
                'price': 5.99,
                'cost': 4.20,
                'category': 'Meat',
                'quality': 0.88
            },
            {
                'id': 6,
                'name': 'Potato Chips',
                'price': 3.49,
                'cost': 1.80,
                'category': 'Snacks',
                'quality': 0.70
            },
            {
                'id': 7,
                'name': 'Orange Juice (64 oz)',
                'price': 4.29,
                'cost': 2.80,
                'category': 'Beverages',
                'quality': 0.82
            },
            {
                'id': 8,
                'name': 'Cheddar Cheese (8 oz)',
                'price': 3.79,
                'cost': 2.40,
                'category': 'Dairy',
                'quality': 0.86
            }
        ]
    
    def run_day(self, day_number):
        """Simulate a single day of store operations"""
        print(f"\n{'='*60}")
        print(f"DAY {day_number} - {datetime.now().strftime('%Y-%m-%d')}")
        print(f"{'='*60}")
        
        # Step 1: Update prices based on previous day's performance
        if day_number > 1:
            self._update_prices_from_demand()
        
        # Display current prices
        print("\n📊 Current Prices:")
        for product in self.products:
            agent = self.pricing_agents[product['id']]
            print(f"  {product['name']}: ${agent.current_price:.2f} (Cost: ${product['cost']:.2f})")
        
        # Step 2: Customers shop
        print(f"\n🛒 Customers Shopping (Population: {self.num_customers})...")
        sales_results = self.customers.simulate_shopping_day(self.products)
        
        # Step 3: Analyze results
        total_revenue = sales_results['total_revenue']
        total_transactions = sales_results['total_transactions']
        total_items = sales_results['total_items_sold']
        
        print(f"\n💰 Daily Results:")
        print(f"  Revenue: ${total_revenue:.2f}")
        print(f"  Transactions: {total_transactions}")
        print(f"  Items Sold: {total_items}")
        print(f"  Avg Transaction: ${total_revenue/max(total_transactions, 1):.2f}")
        
        # Calculate profit
        total_cost = sum(
            sales_results['product_sales'].get(p['id'], 0) * p['cost']
            for p in self.products
        )
        profit = total_revenue - total_cost
        
        print(f"  Total Cost: ${total_cost:.2f}")
        print(f"  Profit: ${profit:.2f}")
        print(f"  Margin: {(profit/max(total_revenue, 0.01))*100:.1f}%")
        
        # Step 4: Update pricing agents with demand data
        print(f"\n🤖 Pricing AI Learning...")
        for product in self.products:
            product_id = product['id']
            units_sold = sales_results['product_sales'].get(product_id, 0)
            
            # Feed demand to pricing agent
            agent = self.pricing_agents[product_id]
            old_price = agent.current_price
            
            # Update agent (this would normally be done through the fit/predict cycle)
            # For this simulation, we'll manually update based on performance
            demand_level = agent.calculate_demand_level(units_sold)
            
            if units_sold > 0:
                avg_revenue = units_sold * agent.current_price
                avg_cost = units_sold * product['cost']
                reward = avg_revenue - avg_cost
                
                print(f"  {product['name']}: {units_sold} sold, demand level {demand_level}, reward ${reward:.2f}")
        
        # Record metrics
        self.daily_metrics.append({
            'day': day_number,
            'revenue': total_revenue,
            'transactions': total_transactions,
            'items_sold': total_items,
            'profit': profit,
            'margin': (profit/max(total_revenue, 0.01))*100
        })
        
        self.sales_history.append(sales_results)
        
        return sales_results
    
    def _update_prices_from_demand(self):
        """Update prices based on previous day's demand"""
        if not self.sales_history:
            return
        
        prev_day = self.sales_history[-1]
        
        for product in self.products:
            product_id = product['id']
            agent = self.pricing_agents[product_id]
            units_sold = prev_day['product_sales'].get(product_id, 0)
            
            # Simple pricing logic: increase if high demand, decrease if low
            demand_level = agent.calculate_demand_level(units_sold)
            
            if demand_level >= 8:  # High demand
                agent.current_price = min(agent.current_price * 1.05, agent.initial_price * 1.5)
            elif demand_level <= 3:  # Low demand
                agent.current_price = max(agent.current_price * 0.95, product['cost'] * 1.1)
    
    def run_simulation(self):
        """Run complete multi-day simulation"""
        print("\n" + "="*60)
        print("🏪 GROCERY STORE SIMULATION STARTING")
        print("="*60)
        print(f"\nConfiguration:")
        print(f"  Products: {len(self.products)}")
        print(f"  Customers: {self.num_customers}")
        print(f"  Simulation Days: {self.simulation_days}")
        print(f"\nAgent Types:")
        print(f"  🤖 Pricing AI: {len(self.pricing_agents)} Q-learning agents")
        print(f"  👥 Customer AI: {self.num_customers} RL-based shoppers")
        
        # Run simulation
        for day in range(1, self.simulation_days + 1):
            self.run_day(day)
            time.sleep(0.5)  # Brief pause for readability
        
        # Show final summary
        self._print_summary()
    
    def _print_summary(self):
        """Print simulation summary statistics"""
        print("\n" + "="*60)
        print("📈 SIMULATION SUMMARY")
        print("="*60)
        
        df = pd.DataFrame(self.daily_metrics)
        
        print(f"\n💰 Financial Performance:")
        print(f"  Total Revenue: ${df['revenue'].sum():.2f}")
        print(f"  Total Profit: ${df['profit'].sum():.2f}")
        print(f"  Avg Daily Revenue: ${df['revenue'].mean():.2f}")
        print(f"  Avg Daily Profit: ${df['profit'].mean():.2f}")
        print(f"  Avg Margin: {df['margin'].mean():.1f}%")
        
        print(f"\n📊 Sales Metrics:")
        print(f"  Total Transactions: {df['transactions'].sum()}")
        print(f"  Total Items Sold: {df['items_sold'].sum()}")
        print(f"  Avg Daily Transactions: {df['transactions'].mean():.1f}")
        print(f"  Avg Items per Transaction: {df['items_sold'].sum()/df['transactions'].sum():.1f}")
        
        # Product performance
        print(f"\n🏆 Top Selling Products:")
        product_totals = {}
        for day_sales in self.sales_history:
            for product_id, qty in day_sales['product_sales'].items():
                product_totals[product_id] = product_totals.get(product_id, 0) + qty
        
        sorted_products = sorted(product_totals.items(), key=lambda x: x[1], reverse=True)
        for product_id, total_qty in sorted_products[:5]:
            product = next(p for p in self.products if p['id'] == product_id)
            revenue = total_qty * self.pricing_agents[product_id].current_price
            print(f"  {product['name']}: {total_qty} units, ${revenue:.2f} revenue")
        
        # Pricing evolution
        print(f"\n💲 Pricing Evolution:")
        for product in self.products[:5]:  # Show first 5
            agent = self.pricing_agents[product['id']]
            change = ((agent.current_price - agent.initial_price) / agent.initial_price) * 100
            print(f"  {product['name']}: ${agent.initial_price:.2f} → ${agent.current_price:.2f} ({change:+.1f}%)")
        
        # Customer insights
        print(f"\n👥 Customer Insights:")
        customer_stats = self.customers.get_population_stats()
        print(f"  Avg Customer Satisfaction: {customer_stats['avg_satisfaction']:.2%}")
        print(f"  Avg Shopping Frequency: {customer_stats['avg_purchases']/self.simulation_days:.2f} trips/day")
        print(f"  Total Customer Spending: ${customer_stats['total_spent']:.2f}")


def main():
    """Run the integrated simulation"""
    
    # Configuration
    NUM_CUSTOMERS = 50
    SIMULATION_DAYS = 14  # 2 weeks
    
    print("\n" + "🤖 "*20)
    print("AI vs AI: Pricing Optimization vs Customer Behavior")
    print("🤖 "*20)
    
    # Create and run simulation
    sim = GroceryStoreSimulation(
        num_customers=NUM_CUSTOMERS,
        simulation_days=SIMULATION_DAYS
    )
    
    sim.run_simulation()
    
    print("\n✅ Simulation complete!")
    print("\n💡 Next Steps:")
    print("  1. View results in the employee dashboard: http://localhost:8000/static/employee.html")
    print("  2. Check API documentation: http://localhost:8000/docs")
    print("  3. Review customer behavior in CustomerAgent.py")
    print("  4. Analyze pricing strategy in AgentPricing.py")


if __name__ == "__main__":
    main()
