import asyncio
import ccxt.pro as ccxt
import time
import sys
import os

# Allow importing from project root
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from data.trade_data import TradeData
from data.order_book_data import OrderBookData
from data.api_fetcher import APIFetcher
from config.feeds_config import EXCHANGES_TO_TRACK, STALE_THRESHOLDS, DEFAULT_STALE_THRESHOLD

class CentralizedWatchdog:
    """
    3. Monitors the "Heartbeat" (timestamp of last received data) for every symbol.
    """
    def __init__(self, data_objects):
        self.data_objects = data_objects

    async def run(self):
        print("[WATCHDOG] Started.")
        while True:
            for obj in self.data_objects:
                threshold = STALE_THRESHOLDS.get(obj.exchange_id, DEFAULT_STALE_THRESHOLD)
                if obj.is_stale(threshold):
                    print(f"[WATCHDOG][STALE] {obj.exchange_id} {obj.symbol} "
                          f"({type(obj).__name__}) - Last seen {time.time() - obj.last_received_at:.1f}s ago")
            await asyncio.sleep(30) # Check every 30 seconds

async def stream_trades(exchange, symbol, trade_obj, fetcher: APIFetcher):
    """
    Streaming loop with Hybrid Recovery using APIFetcher.
    """
    print(f"[TRADES] Starting stream for {exchange.id} {symbol}")
    while True:
        try:
            # 1. Hybrid Recovery: Patch gaps via REST API since the last successful data point
            # On first run, trade_obj.last_timestamp_ms is None, so it does nothing (or we can backfill)
            if trade_obj.last_timestamp_ms:
                await fetcher.fetch_trades(symbol, trade_obj, since=trade_obj.last_timestamp_ms)
            
            # 2. WebSocket streaming
            while True:
                trades = await exchange.watch_trades(symbol)
                for trade in trades:
                    trade_obj.update(trade)
                    # print(f"[TRADE][{trade_obj.exchange_id}] {trade_obj.symbol}: "
                    #       f"{trade_obj.side.upper()} {trade_obj.amount} @ {trade_obj.price}")
        except Exception as e:
            print(f"[TRADES][ERROR] {exchange.id} {symbol}: {e}")
            await asyncio.sleep(5) # Cooldown before reconnection

async def stream_order_book(exchange, symbol, ob_obj, fetcher: APIFetcher):
    """
    Streaming loop with Depth=30 and 200ms Cadence control.
    """
    print(f"[OB] Starting stream for {exchange.id} {symbol}")
    DEPTH = 30
    CADENCE_SEC = 0.2
    
    while True:
        try:
            # 1. Initial sync via REST
            await fetcher.fetch_order_book(symbol, ob_obj)
            
            # 2. WebSocket streaming
            while True:
                # CCXT will manage the snapshot + deltas internally. 
                # Passing limit=30 ensures we only process the top 30 levels.
                order_book = await exchange.watch_order_book(symbol, limit=DEPTH)
                ob_obj.update(order_book)
                # if ob_obj.bids and ob_obj.asks:
                #     best_bid = max(ob_obj.bids.keys())
                #     best_ask = min(ob_obj.asks.keys())
                #     print(f"[OB][{ob_obj.exchange_id}] {ob_obj.symbol}: "
                #           f"Bid {best_bid} | Ask {best_ask} (Lag: {ob_obj.ts_delta_observation_ms}ms)")
        except Exception as e:
            print(f"[OB][ERROR] {exchange.id} {symbol}: {e}")
            await asyncio.sleep(5)

async def main():
    """
    Master asyncio.gather() to stream from multiple exchanges and symbols in a single loop.
    """
    if not EXCHANGES_TO_TRACK:
        print("No exchanges configured in config/feeds_config.py")
        return

    tasks = []
    all_data_objects = []
    exchanges = {}

    for exchange_id, symbols in EXCHANGES_TO_TRACK.items():
        if not symbols:
            continue
            
        try:
            exchange_class = getattr(ccxt, exchange_id)
            exchange = exchange_class({'options': {'defaultType': 'future'}})
            exchanges[exchange_id] = exchange
            
            # 4. Initialize the decoupled APIFetcher for this exchange
            fetcher = APIFetcher(exchange)
        except Exception as e:
            print(f"Failed to instantiate {exchange_id}: {e}")
            continue

        for symbol in symbols:
            trade_obj = TradeData(exchange_id, symbol)
            ob_obj = OrderBookData(exchange_id, symbol)
            
            all_data_objects.append(trade_obj)
            all_data_objects.append(ob_obj)
            
            tasks.append(stream_trades(exchange, symbol, trade_obj, fetcher))
            tasks.append(stream_order_book(exchange, symbol, ob_obj, fetcher))

    watchdog = CentralizedWatchdog(all_data_objects)
    tasks.append(watchdog.run())

    print(f"Initializaing {len(tasks)} concurrent tasks for {len(exchanges)} exchanges...")
    
    try:
        await asyncio.gather(*tasks)
    except KeyboardInterrupt:
        print("Shutting down...")
    finally:
        for exchange in exchanges.values():
            await exchange.close()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
