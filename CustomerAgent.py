"""
Customer Behavior Simulation using Reinforcement Learning

This agent simulates customer purchasing decisions based on:
- Product prices (price sensitivity)
- Budget constraints
- Product preferences and past purchases
- Promotions and discounts
- Product availability

Customers learn optimal buying strategies to maximize utility (satisfaction / cost)
"""

import numpy as np
import random
from typing import List, Dict, Tuple, Optional
import requests


class CustomerAgent:
    """
    Simulates a single customer with learning capabilities.
    
    The customer learns:
    1. Which products give best value (price vs satisfaction)
    2. When to buy (timing based on price trends)
    3. How much to buy (quantity optimization)
    """
    
    def __init__(self, 
                 customer_id: int,
                 budget: float = 200.0,
                 price_sensitivity: float = 0.7,
                 brand_loyalty: float = 0.3,
                 exploration_rate: float = 0.2,
                 learning_rate: float = 0.1,
                 discount_factor: float = 0.95):
        """
        Initialize customer agent.
        
        Args:
            customer_id: Unique customer ID
            budget: Weekly shopping budget
            price_sensitivity: 0-1, higher = more price conscious
            brand_loyalty: 0-1, higher = prefers same brands
            exploration_rate: Probability of trying new products
            learning_rate: How quickly to update preferences
            discount_factor: Future reward discount
        """
        self.customer_id = customer_id
        self.budget = budget
        self.remaining_budget = budget
        self.price_sensitivity = price_sensitivity
        self.brand_loyalty = brand_loyalty
        self.exploration_rate = exploration_rate
        self.learning_rate = learning_rate
        self.discount_factor = discount_factor
        
        # Learning components
        self.product_values = {}  # Q-values for each product
        self.purchase_history = []  # List of (product_id, price, satisfaction)
        self.preferred_products = set()  # Products bought repeatedly
        
        # Shopping state
        self.shopping_list = []  # Intended purchases
        self.cart = []  # Current cart items
        self.total_satisfaction = 0
        self.total_spent = 0
        
        # Behavioral traits (personality)
        self.needs_grocery = self._generate_needs()
        self.impulse_factor = random.uniform(0.1, 0.4)  # Impulse buying tendency
        
    def _generate_needs(self) -> Dict[str, float]:
        """Generate customer's grocery needs by category"""
        # Categories and their importance (0-1)
        return {
            'Dairy & Eggs': random.uniform(0.6, 1.0),
            'Milk & Cream': random.uniform(0.5, 1.0),
            'Fresh Fruits': random.uniform(0.4, 0.9),
            'Fresh Vegetables': random.uniform(0.4, 0.9),
            'Bakery': random.uniform(0.3, 0.8),
            'Pantry': random.uniform(0.6, 1.0),
            'Snacks': random.uniform(0.2, 0.6),
            'Beverages': random.uniform(0.3, 0.7),
            'Beef': random.uniform(0.3, 0.7),
            'Chicken': random.uniform(0.4, 0.8),
            'Seafood': random.uniform(0.2, 0.6),
            'Cheese': random.uniform(0.3, 0.6),
        }
    
    def calculate_product_utility(self, product: Dict) -> float:
        """
        Calculate utility (value) of a product to this customer.
        
        Utility = base_value - price_penalty + category_need + quality_bonus
        
        Args:
            product: Product dictionary with id, name, price, category, etc.
            
        Returns:
            Utility score (higher = more desirable)
        """
        price = float(product.get('price', 0))
        category = product.get('category_name', 'Other')
        is_organic = product.get('is_organic', False)
        
        # Base utility from category need
        category_need = self.needs_grocery.get(category, 0.3)
        base_utility = category_need * 10
        
        # Price penalty (price sensitive customers penalize expensive items more)
        reference_price = 5.0  # Average expected price
        price_penalty = self.price_sensitivity * abs(price - reference_price)
        
        # Quality bonus
        quality_bonus = 2.0 if is_organic else 0.0
        
        # Brand loyalty bonus (if previously purchased)
        product_id = product.get('id')
        loyalty_bonus = 1.5 if product_id in self.preferred_products else 0.0
        
        # Past experience (Q-value)
        experience_value = self.product_values.get(product_id, 0.0)
        
        utility = (base_utility - price_penalty + quality_bonus + 
                   loyalty_bonus + experience_value)
        
        return utility
    
    def decide_to_purchase(self, product: Dict) -> bool:
        """
        Decide whether to purchase a product.
        
        Decision based on:
        1. Budget constraint
        2. Product utility
        3. Exploration vs exploitation
        
        Args:
            product: Product details
            
        Returns:
            True if customer decides to buy
        """
        price = float(product.get('price', 0))
        
        # Budget check
        if self.remaining_budget < price:
            return False
        
        # Calculate utility
        utility = self.calculate_product_utility(product)
        
        # Exploration: randomly try new products
        if random.random() < self.exploration_rate:
            # Try it if utility > 0 and affordable
            return utility > 0
        
        # Exploitation: buy if utility exceeds threshold
        utility_threshold = 5.0  # Minimum acceptable utility
        
        # Impulse buying (random purchases of attractive items)
        if utility > 8.0 and random.random() < self.impulse_factor:
            return True
        
        return utility > utility_threshold
    
    def shop(self, products: List[Dict]) -> List[Dict]:
        """
        Simulate a shopping trip.
        
        Customer browses products and decides what to buy based on:
        - Needs
        - Budget
        - Learned preferences
        
        Args:
            products: List of available products
            
        Returns:
            List of purchased items
        """
        self.cart = []
        self.remaining_budget = self.budget
        
        # Shuffle products to simulate browsing order
        browsing_order = products.copy()
        random.shuffle(browsing_order)
        
        for product in browsing_order:
            # Check if product is available
            if not product.get('is_available', True):
                continue
            
            # Decide whether to buy
            if self.decide_to_purchase(product):
                price = float(product.get('price', 0))
                
                # Determine quantity (usually 1, sometimes more for staples)
                category = product.get('category_name', '')
                if category in ['Milk & Cream', 'Dairy & Eggs', 'Pantry']:
                    quantity = random.choice([1, 1, 1, 2])  # Occasionally buy 2
                else:
                    quantity = 1
                
                # Add to cart
                total_price = price * quantity
                if self.remaining_budget >= total_price:
                    self.cart.append({
                        'product_id': product['id'],
                        'product_name': product['name'],
                        'price': price,
                        'quantity': quantity,
                        'category': category
                    })
                    self.remaining_budget -= total_price
                    self.total_spent += total_price
        
        return self.cart
    
    def complete_purchase(self, satisfaction_scores: Optional[Dict[int, float]] = None):
        """
        Complete the purchase and update learning.
        
        Args:
            satisfaction_scores: Optional dict of {product_id: satisfaction_score}
        """
        if not self.cart:
            return
        
        # Update purchase history and learning
        for item in self.cart:
            product_id = item['product_id']
            price = item['price']
            
            # Calculate satisfaction (post-purchase evaluation)
            if satisfaction_scores and product_id in satisfaction_scores:
                satisfaction = satisfaction_scores[product_id]
            else:
                # Default: lower price = higher satisfaction (for price-sensitive)
                # Good product (utility was high) = high satisfaction
                satisfaction = random.uniform(0.6, 1.0)
            
            # Reward = satisfaction - normalized_price
            normalized_price = price / 10.0  # Normalize to 0-1 range
            reward = satisfaction - (normalized_price * self.price_sensitivity)
            
            # Update Q-value (product value estimate)
            old_value = self.product_values.get(product_id, 0.0)
            self.product_values[product_id] = (old_value + 
                                               self.learning_rate * (reward - old_value))
            
            # Build brand loyalty (repeat purchases)
            if satisfaction > 0.7:
                self.preferred_products.add(product_id)
            
            # Record in history
            self.purchase_history.append({
                'product_id': product_id,
                'price': price,
                'satisfaction': satisfaction,
                'reward': reward
            })
            
            self.total_satisfaction += satisfaction
    
    def get_stats(self) -> Dict:
        """Get customer statistics"""
        return {
            'customer_id': self.customer_id,
            'total_spent': self.total_spent,
            'total_satisfaction': self.total_satisfaction,
            'items_purchased': len(self.purchase_history),
            'preferred_products': len(self.preferred_products),
            'average_satisfaction': (self.total_satisfaction / len(self.purchase_history) 
                                    if self.purchase_history else 0),
            'budget_utilization': (self.total_spent / (self.budget * len(set(
                p['product_id'] for p in self.purchase_history))) 
                if self.purchase_history else 0)
        }
    
    def reset_weekly(self):
        """Reset for new shopping week"""
        self.remaining_budget = self.budget
        self.cart = []
        # Keep learning (product_values and preferences persist)


class CustomerPopulation:
    """Manages a population of customer agents"""
    
    def __init__(self, 
                 num_customers: int = 50,
                 api_url: str = "http://localhost:8000/api"):
        """
        Initialize customer population.
        
        Args:
            num_customers: Number of customer agents to create
            api_url: Base URL for the grocery API
        """
        self.num_customers = num_customers
        self.api_url = api_url
        self.customers = []
        self.products_cache = []
        
        # Create diverse customer population
        for i in range(num_customers):
            customer = CustomerAgent(
                customer_id=i,
                budget=random.uniform(50, 300),  # $50-$300 weekly budget
                price_sensitivity=random.uniform(0.3, 0.9),
                brand_loyalty=random.uniform(0.1, 0.6),
                exploration_rate=random.uniform(0.1, 0.3)
            )
            self.customers.append(customer)
    
    def fetch_products(self) -> List[Dict]:
        """Fetch products from API"""
        try:
            response = requests.get(f"{self.api_url}/products")
            if response.status_code == 200:
                data = response.json()
                self.products_cache = data.get('products', data)
                return self.products_cache
            else:
                print(f"API Error: {response.status_code}")
                return []
        except Exception as e:
            print(f"Failed to fetch products: {e}")
            return []
    
    def simulate_shopping_day(self) -> Dict:
        """
        Simulate one day of shopping with all customers.
        
        Returns:
            Statistics about the shopping day
        """
        if not self.products_cache:
            self.fetch_products()
        
        if not self.products_cache:
            return {'error': 'No products available'}
        
        daily_stats = {
            'total_revenue': 0,
            'total_transactions': 0,
            'total_items_sold': 0,
            'product_sales': {},  # {product_id: quantity}
            'category_sales': {},  # {category: revenue}
        }
        
        # Each customer shops with some probability
        shopping_probability = 0.15  # 15% of customers shop each day
        
        for customer in self.customers:
            if random.random() < shopping_probability:
                # Customer goes shopping
                cart = customer.shop(self.products_cache)
                
                if cart:
                    # Complete purchase
                    customer.complete_purchase()
                    
                    # Update statistics
                    daily_stats['total_transactions'] += 1
                    
                    for item in cart:
                        product_id = item['product_id']
                        quantity = item['quantity']
                        price = item['price']
                        category = item['category']
                        revenue = price * quantity
                        
                        daily_stats['total_revenue'] += revenue
                        daily_stats['total_items_sold'] += quantity
                        
                        # Track by product
                        if product_id not in daily_stats['product_sales']:
                            daily_stats['product_sales'][product_id] = 0
                        daily_stats['product_sales'][product_id] += quantity
                        
                        # Track by category
                        if category not in daily_stats['category_sales']:
                            daily_stats['category_sales'][category] = 0
                        daily_stats['category_sales'][category] += revenue
        
        return daily_stats
    
    def simulate_week(self, days: int = 7) -> List[Dict]:
        """Simulate multiple days of shopping"""
        weekly_results = []
        
        for day in range(days):
            print(f"Simulating day {day + 1}/{days}...")
            daily_stats = self.simulate_shopping_day()
            daily_stats['day'] = day + 1
            weekly_results.append(daily_stats)
        
        # Reset customers for next week
        for customer in self.customers:
            customer.reset_weekly()
        
        return weekly_results
    
    def get_population_stats(self) -> Dict:
        """Get aggregate statistics for all customers"""
        total_spent = sum(c.total_spent for c in self.customers)
        total_satisfaction = sum(c.total_satisfaction for c in self.customers)
        total_purchases = sum(len(c.purchase_history) for c in self.customers)
        
        return {
            'num_customers': self.num_customers,
            'total_spent': total_spent,
            'total_satisfaction': total_satisfaction,
            'total_purchases': total_purchases,
            'avg_spent_per_customer': total_spent / self.num_customers,
            'avg_satisfaction': (total_satisfaction / total_purchases 
                               if total_purchases > 0 else 0)
        }


# Example usage
if __name__ == "__main__":
    print("=" * 70)
    print("CUSTOMER BEHAVIOR SIMULATION")
    print("=" * 70)
    
    # Create population of 50 customers
    population = CustomerPopulation(num_customers=50)
    
    print(f"\n✓ Created {population.num_customers} customer agents")
    print("  Each customer has unique:")
    print("    - Budget ($50-$300/week)")
    print("    - Price sensitivity (30-90%)")
    print("    - Brand loyalty (10-60%)")
    print("    - Shopping preferences")
    
    # Simulate one week of shopping
    print("\n" + "=" * 70)
    print("SIMULATING 7-DAY SHOPPING WEEK")
    print("=" * 70)
    
    weekly_results = population.simulate_week(days=7)
    
    # Aggregate results
    total_revenue = sum(day['total_revenue'] for day in weekly_results)
    total_transactions = sum(day['total_transactions'] for day in weekly_results)
    total_items = sum(day['total_items_sold'] for day in weekly_results)
    
    print("\n" + "=" * 70)
    print("WEEKLY RESULTS")
    print("=" * 70)
    print(f"Total Revenue: ${total_revenue:.2f}")
    print(f"Total Transactions: {total_transactions}")
    print(f"Total Items Sold: {total_items}")
    print(f"Average Transaction Value: ${total_revenue / total_transactions:.2f}" 
          if total_transactions > 0 else "N/A")
    print(f"Average Items per Transaction: {total_items / total_transactions:.1f}"
          if total_transactions > 0 else "N/A")
    
    # Daily breakdown
    print("\n" + "=" * 70)
    print("DAILY BREAKDOWN")
    print("=" * 70)
    for day_data in weekly_results:
        print(f"Day {day_data['day']}: "
              f"${day_data['total_revenue']:.2f} revenue, "
              f"{day_data['total_transactions']} transactions, "
              f"{day_data['total_items_sold']} items")
    
    # Customer learning stats
    print("\n" + "=" * 70)
    print("CUSTOMER LEARNING & BEHAVIOR")
    print("=" * 70)
    pop_stats = population.get_population_stats()
    print(f"Total Customer Spending: ${pop_stats['total_spent']:.2f}")
    print(f"Average per Customer: ${pop_stats['avg_spent_per_customer']:.2f}")
    print(f"Average Satisfaction: {pop_stats['avg_satisfaction']:.2f}/1.0")
    print(f"Total Purchases: {pop_stats['total_purchases']}")
    
    # Show learning in action
    print("\n" + "=" * 70)
    print("TOP 5 CUSTOMERS BY LEARNING")
    print("=" * 70)
    top_customers = sorted(population.customers, 
                          key=lambda c: len(c.purchase_history), 
                          reverse=True)[:5]
    
    for i, customer in enumerate(top_customers, 1):
        stats = customer.get_stats()
        print(f"{i}. Customer #{stats['customer_id']}:")
        print(f"   Purchases: {stats['items_purchased']}")
        print(f"   Spent: ${stats['total_spent']:.2f}")
        print(f"   Satisfaction: {stats['average_satisfaction']:.2f}/1.0")
        print(f"   Preferred Products: {stats['preferred_products']}")
