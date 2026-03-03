import torch
from torch.utils.data import DataLoader, TensorDataset
import numpy as np
from typing import Union
import plotly.express as px

class AgentPricing:
    def __init__(self, initial_price: float, cost_per_unit: float, initial_demand: float,
                 learning_rate: float = 0.01, discount_factor: float = 0.9, target_reward_increase: float = 0.1,
                 elasticity: float = -0.5, random_walk_std: float = 5.0, error_term: float = 0.05,
                 num_actions: int = 3, num_demand_levels: int = 10, exploration_prob: float = 0.1):
        self.initial_price = initial_price
        self.current_price = initial_price
        self.cost_per_unit = cost_per_unit
        self.initial_demand = initial_demand
        self.current_demand = initial_demand
        self.learning_rate = learning_rate
        self.discount_factor = discount_factor
        self.target_reward_increase = target_reward_increase
        self.elasticity = elasticity
        self.random_walk_std = random_walk_std
        self.error_term = error_term
        self.num_actions = num_actions
        self.num_demand_levels = num_demand_levels
        self.exploration_prob = exploration_prob
        
        self.price_history = [initial_price]
        self.reward_history = []
        self.isfit = False
        
        self.q_values = np.zeros((self.num_demand_levels, self.num_actions))
        self.current_demand_level = self.calculate_demand_level(initial_demand)
        self.episode_rewards = []

    def calculate_demand_level(self, demand: float) -> int:
        """Convert continuous demand to discrete demand level (0 to num_demand_levels-1)."""
        # Normalize demand relative to initial demand
        ratio = demand / self.initial_demand
        # Map to discrete levels (0.5 to 1.5 range mapped to 0 to num_demand_levels-1)
        level = int(np.clip((ratio - 0.5) * self.num_demand_levels, 0, self.num_demand_levels - 1))
        return level
        
    def calculate_reward(self, 
                         new_price: float,
                         price_fraction: float = 0.2) -> float:
        '''Calculate the reward.
        The reward during an episode is the profit 
        under a certain price (action) and demand.
        We add an error term to account for fluctuations.

        Note: if the price is either too high or too low
        with respect to the initial price, we assign a negative reward.

        Args:
            - new_price: new price of the product
            - price_fraction: penalize price variations above or below this fraction
        '''

        # If the new price is more distant from the initial price
        # than a certain value given by price_fraction
        # then assign a negative reward to penalize high price changes 
        if (new_price > self.initial_price * (1 + price_fraction) or 
            new_price < self.initial_price * (1 - price_fraction)):

            # Negative reward to penalize significant price changes
            return -1.0

        else:

            # Estimate the demand given the new price
            demand = self._calculate_demand_from_price(new_price)

            # Estimate profit given new price and demand
            profit = ((new_price - self.cost_per_unit) * 
                      demand * 
                      (1 - self.error_term))

            # Return profit as reward for the agent
            return profit

    def _calculate_demand_from_price(self, 
                                     price: float) -> float:
        '''Calculate demand as: 
              current demand + delta(demand) + random walk fluctuation = 
              current demand + elasticity * (price - current price) + random walk fluctuation

        Args:
            - price: price of the product
        '''
        demand = (self.current_demand + 
                  self.elasticity * (price - self.current_price) +
                  np.random.normal(0, self.random_walk_std))
        return max(0, demand)  # Demand cannot be negative

    def fit(self,
            num_episodes: int = 1000,
            max_steps_per_episode: int = 100) -> None:
        '''Fit the agent for a num_episodes number of episodes.

        Args:
            - num_episodes: number of episodes
            - max_steps_per_episode: max number of steps for each episode
        '''
        # For each episode
        for episode in range(num_episodes):

            # The state is the current demand level 
            state = self.current_demand_level

            # To interrupt the training procedure
            done = False

            # The reward is zero at the beginning of the episode
            episode_reward = 0

            # Keep track of the training steps
            step = 0

            # Training loop
            while not done:

                # Depending on the exploration probability
                if np.random.rand() < self.exploration_prob:

                    # Explore a new price ...
                    action = np.random.randint(self.num_actions)

                else:

                    # ... or exploit prices known to increase the reward
                    action = np.argmax(self.q_values[state])

                # Set the new price given the action (increase, decrease or leave the price as is)
                new_price = self.current_price + action - 1

                # Calculate the new demand and demand level
                new_demand = self._calculate_demand_from_price(new_price)
                new_demand_level = self.calculate_demand_level(new_demand)

                # Estimate the reward (profit) under the current action
                reward = self.calculate_reward(new_price)

                # Save the reward
                episode_reward += reward

                # Bellman equation for the Q values
                self.q_values[state, action] = (self.q_values[state, action] + 
                                                self.learning_rate * 
                                                (reward + self.discount_factor * np.max(self.q_values[new_demand_level]) -
                                                 self.q_values[state, action]))

                # Update price and demand for the next iteration
                self.current_price = new_price
                self.current_demand = new_demand
                self.current_demand_level = new_demand_level

                # Update the step counter
                step += 1

                # Exit the loop if the max number of steps was reached
                # or if the reward increased more than a certain threshold
                if step >= max_steps_per_episode or episode_reward >= self.target_reward_increase:
                    done = True

            # Save the training results for plotting
            self.episode_rewards.append(episode_reward)

        # Acknowledge the accomplishment of the training procedure
        self.isfit = True

        print("Training completed.")

    def get_q_table(self) -> np.ndarray:
        '''Return the Q table'''
        return self.q_values

    def plot_rewards(self, width=1200, height=800) -> None:
        '''Plot the cumulative rewards per episode using Plotly.

        Args:
            - width: width of the plot
            - height: height of the plot
        '''

        # Plot rewards per episode
        fig = px.line(
            self.episode_rewards, 
            title = "Rewards per episode <br><sup>Profit</sup>",
            labels = dict(index="Episodes", value="Rewards"),
            template = "plotly_dark",
            width = width, 
            height = height)

        # Style colors, font family and size 
        fig.update_xaxes(
            title_font = dict(size=32, family="Arial"))
        fig.update_yaxes(
            title_font = dict(size=32, family="Arial"))
        fig.update_layout(
            showlegend = False,
            title = dict(font=dict(size=30)),
            title_font_color = "yellow")
        fig.update_traces(
            line_color = "cyan", 
            line_width = 5)

        # Show the plot
        fig.show()

    def predict(self, 
                input_price: float, 
                input_demand: float) -> Union[float, str]:
        '''Predict the next price given an input price and demand.

        Args:
            - input_price: input price of the product
            - input_demand: input demand of the product
        '''
        # If the model was fit
        if self.isfit:

            # State equals the current demand level 
            state = self.calculate_demand_level(input_demand)

            # Identify the most profitable action from the Q values
            action = np.argmax(self.q_values[state])

            # The next price is given by the most profitable action
            prediction = input_price + action - 1

            # Return the predicted price
            return prediction

        # If the model was not fit
        else:
            return "Fit the model before asking a prediction for the next price."


# Example usage
if __name__ == "__main__":
    # Create agent
    agent = AgentPricing(
        initial_price=10.0,
        cost_per_unit=5.0,
        initial_demand=100.0,
        learning_rate=0.01,
        discount_factor=0.9
    )
    
    print("Agent created successfully!")
    print(f"Initial price: ${agent.initial_price}")
    print(f"Initial demand: {agent.initial_demand} units")
    print(f"Cost per unit: ${agent.cost_per_unit}")
    
    # Train the agent
    print("\nTraining agent...")
    agent.fit(num_episodes=100, max_steps_per_episode=50)
    
    # Make a prediction
    prediction = agent.predict(input_price=10.0, input_demand=100.0)
    print(f"\nPredicted next price: ${prediction}")
    
    # Show Q-table
    print("\nQ-Table shape:", agent.get_q_table().shape)
