import asyncio
import random
import time
import logging
from typing import AsyncGenerator, Dict, Any

# Configure logger
logger = logging.getLogger(__name__)

# Base exchange rates for pairs
BASE_RATES = {
    "USD/EUR": 0.9200,
    "EUR/GBP": 0.8500,
    "GBP/USD": 1.2787,  # Tuned slightly so the starter triangle is mathematically stable
}

# Fixed simulated bid-ask spread
SPREAD = 0.0002

async def simulate_market_feed(delay: float = 0.05) -> AsyncGenerator[Dict[str, Any], None]:
    """
    Simulates a continuous high-frequency market feed for key currency pairs.
    
    Generates realistic bid/ask ticks with random fluctuations around a baseline rate,
    while periodically injecting artificial price slips to guarantee arbitrage extraction.
    
    Args:
        delay (float): The sleep delay between simulated ticks in seconds.
        
    Yields:
        dict: A payload representing a currency tick:
              {'timestamp': float, 'pair': str, 'bid': float, 'ask': float}
    """
    logger.info("Starting simulated high-frequency market feed.")
    pairs = list(BASE_RATES.keys())
    
    # Track current simulated rates starting from baselines
    current_rates = BASE_RATES.copy()
    tick_count = 0
    
    while True:
        # Choose a random currency pair to update
        pair = random.choice(pairs)
        tick_count += 1
        
        # 1. Normal State: Add random walk fluctuation (-0.05% to +0.05% of base rate)
        fluctuation_pct = random.uniform(-0.0005, 0.0005)
        current_rates[pair] *= (1.0 + fluctuation_pct)
        
        mid = current_rates[pair]
        
        # 2. Anomaly State: Every 40 ticks, shock one pair to force an arbitrage loop
        if tick_count % 40 == 0:
            # Randomly create a massive 0.4% spike or drop to trigger Loop A or Loop B
            anomaly_direction = random.choice([0.004, -0.004])
            mid *= (1.0 + anomaly_direction)
            logger.debug(f"⚠️ Artificial anomaly injected into {pair}!")
            
        # Calculate bid and ask rates using the spread
        bid = round(mid - SPREAD / 2, 5)
        ask = round(mid + SPREAD / 2, 5)
        
        tick = {
            "timestamp": time.time(),
            "pair": pair,
            "bid": bid,
            "ask": ask
        }
        
        logger.debug(f"Generated tick: {tick}")
        yield tick
        
        await asyncio.sleep(delay)