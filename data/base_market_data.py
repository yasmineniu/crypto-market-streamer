import time
from typing import Optional, Union, Dict

class BaseMarketData:
    def __init__(self, exchange_id: str, symbol: str):
        """
        Base class for market data.
        
        Args:
            exchange_id: The exchange identifier (e.g., 'binance').
            symbol: The trading pair symbol (e.g., 'BTC/USDT').
        """
        self.exchange_id = exchange_id
        self.symbol = symbol
        
        # Timing and Metrics
        self.timestamp: Optional[int] = None          # Exchange timestamp in seconds
        self.timestamp_ms: Optional[int] = None       # Exchange timestamp in milliseconds
        self.last_timestamp_ms: Optional[int] = None  # Previous exchange timestamp
        self.ts_delta_consecutive_ms: int = 0         # Gap between updates
        self.ts_delta_observation_ms: int = 0         # Latency (Local - Exchange)
        
        self.last_received_at: float = time.time()    # Heartbeat: Local arrival time
        self.is_valid: bool = True

    def _update_timing(self, exchange_at_ms: Optional[int]):
        """
        Updates timing metrics and calculates latency/gaps.
        """
        self.last_received_at = time.time()
        
        if exchange_at_ms is None:
            return

        received_at = int(self.last_received_at * 1000)
        
        self.timestamp_ms = exchange_at_ms
        self.timestamp = int(exchange_at_ms / 1000)
        self.ts_delta_observation_ms = received_at - exchange_at_ms
        
        if self.last_timestamp_ms:
            self.ts_delta_consecutive_ms = exchange_at_ms - self.last_timestamp_ms
        
        self.last_timestamp_ms = exchange_at_ms

    def is_stale(self, threshold_seconds: float) -> bool:
        """
        Check if the data is stale based on the heartbeat.
        """
        return (time.time() - self.last_received_at) > threshold_seconds

    def to_dict(self) -> Dict:
        return {
            'exchange_id': self.exchange_id,
            'symbol': self.symbol,
            'timestamp': self.timestamp,
            'timestamp_ms': self.timestamp_ms,
            'lag': self.ts_delta_observation_ms,
            'is_valid': self.is_valid
        }
