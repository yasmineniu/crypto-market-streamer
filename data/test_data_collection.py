import asyncio
import ccxt.pro as ccxt
import time
import sys
import os

# Allow importing from data directory and config
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from data.trade_data import TradeData
from data.order_book_data import OrderBookData
from config.feeds_config import EXCHANGES_TO_TRACK

async def main():
    if not EXCHANGES_TO_TRACK:
        print("No exchanges configured in EXCHANGES_TO_TRACK.")
        return

    for exchange_id, symbols in EXCHANGES_TO_TRACK.items():
        if not symbols:
            print(f"[{exchange_id}] No symbols configured.")
            continue
            
        try:
            exchange_class = getattr(ccxt, exchange_id)
            exchange = exchange_class({'options': {'defaultType': 'future'}})
        except Exception as e:
            print(f"Failed to instantiate {exchange_id}: {e}")
            continue

        for symbol in symbols:
            print(f"\n=== Testing {exchange_id} {symbol} ===")

            # Test Trades
            print(f"--- {exchange_id} Trades ---")
            try:
                trades = await exchange.watch_trades(symbol, limit=1)
                if trades:
                    trade_obj = TradeData(exchange_id, symbol)
                    trade_obj.update(trades[0])
                    print(f"Trade Data: {trade_obj.to_dict()}")
            except Exception as e:
                print(f"Trade Error: {e}")

            # Test Order Book
            print(f"--- {exchange_id} Order Book ---")
            try:
                order_book = await exchange.watch_order_book(symbol, limit=5)
                if order_book:
                    ob_obj = OrderBookData(exchange_id, symbol)
                    ob_obj.update(order_book)
                    print(f"Order Book Data (truncated): {str(ob_obj.to_dict())[:200]}...")
            except Exception as e:
                print(f"Order Book Error: {e}")

        await exchange.close()


if __name__ == "__main__":
    asyncio.run(main())
