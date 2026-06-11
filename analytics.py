import logging
import time
from typing import Dict, Optional, Tuple

# Configure logger
logger = logging.getLogger(__name__)

class ArbitrageDetector:
    """
    Detects triangular arbitrage opportunities among three currency pairs:
    USD/EUR, EUR/GBP, and GBP/USD using mathematically accurate order-book execution.
    """
    
    def __init__(self, profit_threshold: float = 0.0001) -> None:
        """
        Initializes the ArbitrageDetector with a profit threshold.
        
        Args:
            profit_threshold (float): The minimum profit ratio (e.g., 0.0001 for 0.01%)
                                      required to flag an arbitrage opportunity.
        """
        self.profit_threshold = profit_threshold
        # Cache of latest rates: {pair: {'bid': float, 'ask': float, 'timestamp': float}}
        self._prices: Dict[str, Dict[str, float]] = {}
        
    def update_price(self, pair: str, bid: float, ask: float, timestamp: Optional[float] = None) -> None:
        """
        Updates the stored rates for a given currency pair.
        
        Args:
            pair (str): The currency pair identifier (e.g., "USD/EUR").
            bid (float): The current bid price.
            ask (float): The current ask price.
            timestamp (float, optional): The timestamp of the tick. Defaults to current system time.
        """
        ts = timestamp if timestamp is not None else time.time()
        self._prices[pair] = {
            "bid": bid,
            "ask": ask,
            "timestamp": ts
        }
        logger.debug("Updated price for %s: Bid=%.5f, Ask=%.5f at timestamp %.4f", pair, bid, ask, ts)
        
    def check_loop(self) -> Optional[Tuple[str, float]]:
        """
        Calculates if a triangular arbitrage mismatch exists.
        
        Triangular loops analyzed:
        1. Loop A (USD -> EUR -> GBP -> USD):
           Convert USD to EUR (1 / ask) -> Convert EUR to GBP (1 / ask) -> Sell GBP for USD (bid)
        2. Loop B (USD -> GBP -> EUR -> USD):
           Convert USD to GBP (1 / ask) -> Sell GBP for EUR (bid) -> Sell EUR for USD (bid)
           
        Returns:
            tuple (str, float): Description of the profitable loop and its profit ratio if
                                the profit exceeds the threshold. Otherwise, returns None.
        """
        required_pairs = {"USD/EUR", "EUR/GBP", "GBP/USD"}
        if not required_pairs.issubset(self._prices.keys()):
            logger.debug("Insufficient price data to check triangular loop. Missing: %s", required_pairs - self._prices.keys())
            return None
            
        usd_eur = self._prices["USD/EUR"]
        eur_gbp = self._prices["EUR/GBP"]
        gbp_usd = self._prices["GBP/USD"]
        
        # Prevent division by zero errors if any initialization tick is exactly 0
        if usd_eur["ask"] == 0.0 or eur_gbp["ask"] == 0.0 or gbp_usd["ask"] == 0.0:
            return None
            
        # 🔄 Loop A: USD -> EUR -> GBP -> USD
        # Start with 1 USD -> Buy EUR (1/ask) -> Buy GBP (1/ask) -> Sell GBP back to USD (bid)
        rate_a = (1.0 / usd_eur["ask"]) * (1.0 / eur_gbp["ask"]) * gbp_usd["bid"]
        profit_a = rate_a - 1.0
        
        # 🔄 Loop B: USD -> GBP -> EUR -> USD
        # Start with 1 USD -> Buy GBP (1/ask) -> Sell GBP for EUR (bid) -> Sell EUR back to USD (bid)
        rate_b = (1.0 / gbp_usd["ask"]) * eur_gbp["bid"] * usd_eur["bid"]
        profit_b = rate_b - 1.0
        
        # Check Execution Path A
        if profit_a > self.profit_threshold:
            msg = (
                f"ARBITRAGE DETECTED! Loop A (USD -> EUR -> GBP -> USD) | "
                f"Rates: USD/EUR ask={usd_eur['ask']:.5f}, EUR/GBP ask={eur_gbp['ask']:.5f}, "
                f"GBP/USD bid={gbp_usd['bid']:.5f} | Profit Ratio: {profit_a:.6%}"
            )
            logger.info(msg)
            return ("USD -> EUR -> GBP -> USD", profit_a)
            
        # Check Execution Path B
        if profit_b > self.profit_threshold:
            msg = (
                f"ARBITRAGE DETECTED! Loop B (USD -> GBP -> EUR -> USD) | "
                f"Rates: GBP/USD ask={gbp_usd['ask']:.5f}, EUR/GBP bid={eur_gbp['bid']:.5f}, "
                f"USD/EUR bid={usd_eur['bid']:.5f} | Profit Ratio: {profit_b:.6%}"
            )
            logger.info(msg)
            return ("USD -> GBP -> EUR -> USD", profit_b)
            
        logger.debug("Checked loops. Loop A profit: %.6f%%, Loop B profit: %.6f%%. No arbitrage.", profit_a * 100, profit_b * 100)
        return None

    @property
    def prices(self) -> Dict[str, Dict[str, float]]:
        """
        Returns the current cached price data.
        """
        return self._prices