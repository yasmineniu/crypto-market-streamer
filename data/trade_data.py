from typing import Optional, Dict, Union
from .base_market_data import BaseMarketData

class TradeData(BaseMarketData):
    def __init__(self, exchange_id: str, symbol: str):
        """
        Trade data structure.
        
        Args:
            exchange_id: The exchange identifier.
            symbol: The trading pair symbol.
        """
        super().__init__(exchange_id, symbol)
        
        self.price = None
        self.amount = None
        self.side = None
        self.trade_id = None
        self.cost = None
        self.sequence: Optional[Union[int, str]] = None
        
    def update(self, trade: dict):
        """
        Update with a new trade execution.
        """
        # Update timing using CCXT trade timestamp
        self._update_timing(trade.get('timestamp'))
        
        self.price = trade.get('price')
        self.amount = trade.get('amount')
        self.side = trade.get('side')
        self.trade_id = trade.get('id')
        self.cost = trade.get('cost')
        # Some exchanges provide sequence in 'info' or a direct 'sequence' field
        self.sequence = trade.get('sequence') or trade.get('info', {}).get('seq')

    def to_dict(self) -> Dict:
        data = super().to_dict()
        data.update({
            'price': self.price,
            'amount': self.amount,
            'side': self.side,
            'trade_id': self.trade_id,
            'cost': self.cost,
            'sequence': self.sequence
        })
        return data
