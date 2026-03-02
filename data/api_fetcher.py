import asyncio
import ccxt.pro as ccxt # Use pro to share the same exchange objects if needed
from .trade_data import TradeData
from .order_book_data import OrderBookData

class APIFetcher:
    """
    Independent REST API fetcher for market data.
    Decoupled from WebSocket logic for reuse in recovery, audits, or calculations.
    """
    def __init__(self, exchange):
        self.exchange = exchange

    async def fetch_trades(self, symbol: str, trade_obj: TradeData, since: int = None):
        """
        Fetches trades via REST API and updates the provided TradeData object.
        """
        try:
            print(f"[API-FETCH][{self.exchange.id}] Fetching trades for {symbol} (since={since})...")
            trades = await self.exchange.fetch_trades(symbol, since=since)
            if trades:
                for trade in trades:
                    # Only update if it's newer than what we have (if since is used)
                    if since is None or trade.get('timestamp', 0) > since:
                        trade_obj.update(trade)
                print(f"[API-FETCH][{self.exchange.id}] Successfully fetched {len(trades)} trades for {symbol}")
            return trades
        except Exception as e:
            print(f"[API-FETCH][ERROR] Failed to fetch trades for {self.exchange.id} {symbol}: {e}")
            return []

    async def fetch_order_book(self, symbol: str, ob_obj: OrderBookData):
        """
        Fetches the current order book snapshot via REST API.
        """
        try:
            print(f"[API-FETCH][{self.exchange.id}] Fetching order book snapshot for {symbol}...")
            order_book = await self.exchange.fetch_order_book(symbol)
            ob_obj.update(order_book)
            print(f"[API-FETCH][{self.exchange.id}] Successfully synced {symbol} snapshot via REST.")
            return order_book
        except Exception as e:
            print(f"[API-FETCH][ERROR] Failed to fetch order book for {self.exchange.id} {symbol}: {e}")
            return None
