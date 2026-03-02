from typing import Optional, List, Dict, Union, Mapping
from .base_market_data import BaseMarketData

class OrderBookData(BaseMarketData):
    def __init__(self, exchange_id: str, symbol: str):
        """
        Order book data structure.
        
        Args:
            exchange_id: The exchange identifier.
            symbol: The trading pair symbol.
        """
        super().__init__(exchange_id, symbol)
        
        self.bids: Dict = {}
        self.asks: Dict = {}
        self.nonce: Optional[Union[int, str]] = None
        self.checksum: Optional[Union[int, str]] = None
        self.sequence: Optional[Union[int, str]] = None

    def update(self, order_book: Mapping):
        """
        Update the order book with new data (Snapshot).
        
        Args:
            order_book: The order book snapshot dictionary from CCXT.
        """
        self._update_timing(order_book.get('timestamp'))
        self.nonce = order_book.get('nonce')
        self.checksum = order_book.get('checksum')
        self.sequence = order_book.get('sequence') or order_book.get('info', {}).get('seq')
        
        # Sequence Integrity Check
        # For exchanges like Binance/OKX, verify nonce is increasing
        last_nonce = getattr(self, '_last_nonce', None)
        if last_nonce is not None and self.nonce is not None:
            if self.nonce < last_nonce: # Out of order (strictly less than)
                self.is_valid = False
            elif self.nonce == last_nonce: # Duplicate (optional: handle based on preference)
                pass 
        self._last_nonce = self.nonce

        # Snapshot Update: Replace full state
        self.bids = {level[0]: level[1] for level in order_book.get('bids', [])}
        self.asks = {level[0]: level[1] for level in order_book.get('asks', [])}

        # Integrity Checks
        self.is_valid = True
        
        # 1. Timestamp Thresholds
        MAX_LATENCY_MS = 2000
        MAX_GAP_MS = 2000 
        
        if abs(self.ts_delta_observation_ms) > MAX_LATENCY_MS:
            self.is_valid = False
            
        if self.ts_delta_consecutive_ms > MAX_GAP_MS:
             self.is_valid = False

        # 2. Crossed Book Check
        if self.bids and self.asks:
            best_bid = max(self.bids.keys())
            best_ask = min(self.asks.keys())
            if best_bid >= best_ask:
                self.is_valid = False
                # Note: Keeping the exception as it's a critical data error
                raise ValueError(f"Crossed book detected: Best Bid {best_bid} >= Best Ask {best_ask}")

    def to_dict(self):
        # Return sorted lists for snapshot consistency
        sorted_bids = [[price, self.bids[price]] for price in sorted(self.bids.keys(), reverse=True)]
        sorted_asks = [[price, self.asks[price]] for price in sorted(self.asks.keys())]
        
        data = super().to_dict()
        data.update({
            'bids': sorted_bids,
            'asks': sorted_asks,
            'nonce': self.nonce,
            'checksum': self.checksum,
            'sequence': self.sequence
        })
        return data
