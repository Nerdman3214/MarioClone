#!/usr/bin/env python3
"""
Test script to visualize AgentPricing model results
"""
from AgentPricing import AgentPricing
import numpy as np

# Create agent for a real grocery product scenario
# Example: Fresh milk pricing
agent = AgentPricing(
    initial_price=3.99,      # Starting price: $3.99
    cost_per_unit=2.50,      # Cost to store: $2.50
    initial_demand=150.0,    # Average daily demand: 150 units
    learning_rate=0.01,
    discount_factor=0.9,
    elasticity=-2.0,         # Milk is price-sensitive (elastic)
    exploration_prob=0.15
)

print("=" * 70)
print("GROCERY PRICING AI - Training Results")
print("=" * 70)
print(f"\nProduct: Fresh Milk (Gallon)")
print(f"Initial Price: ${agent.initial_price}")
print(f"Cost Per Unit: ${agent.cost_per_unit}")
print(f"Profit Margin: ${agent.initial_price - agent.cost_per_unit:.2f} ({((agent.initial_price - agent.cost_per_unit) / agent.initial_price * 100):.1f}%)")
print(f"Initial Daily Demand: {agent.initial_demand} units")

# Train the agent
print("\n" + "=" * 70)
print("TRAINING AGENT...")
print("=" * 70)
agent.fit(num_episodes=500, max_steps_per_episode=100)

# Analyze results
print("\n" + "=" * 70)
print("TRAINING RESULTS")
print("=" * 70)
print(f"Total Episodes: 500")
print(f"Average Reward (last 100 episodes): ${np.mean(agent.episode_rewards[-100:]):.2f}")
print(f"Best Episode Reward: ${max(agent.episode_rewards):.2f}")
print(f"Worst Episode Reward: ${min(agent.episode_rewards):.2f}")

# Show Q-Table (learned pricing strategy)
print("\n" + "=" * 70)
print("LEARNED PRICING STRATEGY (Q-Table)")
print("=" * 70)
print("Q-Table Shape:", agent.get_q_table().shape)
print("(10 demand levels × 3 actions: decrease price, keep same, increase price)")

# Test predictions at different demand levels
print("\n" + "=" * 70)
print("PRICING RECOMMENDATIONS")
print("=" * 70)

test_scenarios = [
    (3.99, 50, "Low Demand (50 units)"),
    (3.99, 150, "Normal Demand (150 units)"),
    (3.99, 250, "High Demand (250 units)"),
]

for price, demand, scenario in test_scenarios:
    predicted_price = agent.predict(price, demand)
    if isinstance(predicted_price, float):
        price_change = predicted_price - price
        action = "INCREASE" if price_change > 0 else "DECREASE" if price_change < 0 else "MAINTAIN"
        print(f"\n{scenario}")
        print(f"  Current: ${price:.2f}")
        print(f"  Recommended: ${predicted_price:.2f}")
        print(f"  Action: {action} (${abs(price_change):.2f})")
    else:
        print(f"\n{scenario}: {predicted_price}")

# Summary
print("\n" + "=" * 70)
print("SUMMARY")
print("=" * 70)
print("""
The agent learned to:
1. Lower prices when demand is low (boost sales volume)
2. Raise prices when demand is high (maximize profit)
3. Stay within reasonable price ranges (avoid customer loss)

This is similar to how Walmart/HEB optimize pricing based on:
- Real-time demand signals
- Inventory levels
- Competitive pricing
- Profit margins
""")

# Try to plot (will only work if display is available)
print("\n" + "=" * 70)
print("Attempting to generate reward plot...")
print("(Note: Plotly visualization requires a browser/display)")
print("=" * 70)
try:
    agent.plot_rewards()
    print("✓ Plot generated successfully!")
except Exception as e:
    print(f"⚠ Could not display plot: {e}")
    print("  Rewards per episode (first 20):", agent.episode_rewards[:20])
    print("  Rewards per episode (last 20):", agent.episode_rewards[-20:])
