import asyncio
import logging
from contextlib import asynccontextmanager
from typing import Dict, List, Any

from fastapi import FastAPI
from market_feeder import simulate_market_feed
from analytics import ArbitrageDetector

# Configure standard logging to output to console
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[logging.StreamHandler()]
)
logger = logging.getLogger(__name__)

# Global instances tracking the engine state
# Threshold set to 0.0001 (0.01% profit) to capture micro-arbitrage opportunities
detector = ArbitrageDetector(profit_threshold=0.0001)
history: List[Dict[str, Any]] = []
ticks_processed = 0
background_task: asyncio.Task = None

async def run_market_feeder_loop() -> None:
    """
    Task runner that reads from the simulated market feed, updates rates in the detector,
    and runs triangular arbitrage detection.
    """
    global ticks_processed
    logger.info("Initializing market feeder background loop...")
    try:
        # Check rates every 0.2 seconds to simulate a high-frequency environment
        async for tick in simulate_market_feed(delay=0.2):
            detector.update_price(
                pair=tick["pair"],
                bid=tick["bid"],
                ask=tick["ask"],
                timestamp=tick["timestamp"]
            )
            ticks_processed += 1
            
            result = detector.check_loop()
            if result:
                loop_name, profit = result
                opportunity = {
                    "timestamp": tick["timestamp"],
                    "loop": loop_name,
                    "profit_ratio": profit,
                    "rates": {p: d.copy() for p, d in detector.prices.items()}
                }
                history.append(opportunity)
                # Keep history size bounded
                if len(history) > 100:
                    history.pop(0)
    except asyncio.CancelledError:
        logger.info("Market feeder background task cancelled successfully.")
    except Exception as e:
        logger.error("Error in market feeder task: %s", e, exc_info=True)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Manages the lifecycle of the FastAPI application. Starts the market feed simulator
    on startup and gracefully cancels it on shutdown.
    """
    global background_task
    background_task = asyncio.create_task(run_market_feeder_loop())
    yield
    if background_task:
        background_task.cancel()
        try:
            await background_task
        except asyncio.CancelledError:
            pass
        logger.info("Shutdown completed.")

# Initialize the FastAPI app
app = FastAPI(
    title="Distributed Financial Arbitrage Engine",
    description="Foundational structure simulating a HFT feed and detecting triangular arbitrage.",
    version="1.0.0",
    lifespan=lifespan
)

@app.get("/")
async def root() -> Dict[str, Any]:
    """
    Returns the basic health check and engine stats.
    """
    return {
        "engine": "Distributed Financial Arbitrage Engine",
        "status": "Running",
        "ticks_processed": ticks_processed
    }

@app.get("/prices")
async def get_prices() -> Dict[str, Any]:
    """
    Returns the latest prices cached by the Arbitrage Detector.
    """
    return detector.prices

@app.get("/arbitrage/history")
async def get_arbitrage_history() -> List[Dict[str, Any]]:
    """
    Returns the history of detected arbitrage opportunities.
    """
    return history
