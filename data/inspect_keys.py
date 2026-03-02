import asyncio
import ccxt.pro as ccxt
import sys
import os

# Allow importing from project root
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from config.feeds_config import EXCHANGES_TO_TRACK

async def test_exchanges():
    # Only test a couple of exchanges to save time and output
    for exchange_id in ['binance', 'okx', 'bybit']:
        symbols = EXCHANGES_TO_TRACK.get(exchange_id)
        if not symbols: continue
        
        try:
            exchange_class = getattr(ccxt, exchange_id)
            options = {'defaultType': 'future'}
            exchange = exchange_class({'options': options})
            print(f"--- Testing {exchange_id} ---")
            
            symbol = symbols[0]
            
            # Test Order Book
            print(f"[{exchange_id}] Watching Order Book for {symbol}...")
            # Limit to 1 response to avoid hanging
            ob = await exchange.watch_order_book(symbol)
            print(f"[{exchange_id}] OB keys: {list(ob.keys())}")
            for key in ['nonce', 'checksum', 'id', 'sequence']:
                if key in ob: print(f"  {key}: {ob[key]}")
            
            # Test Trades
            print(f"[{exchange_id}] Watching Trades for {symbol}...")
            trades = await exchange.watch_trades(symbol)
            if trades:
                trade = trades[0]
                print(f"[{exchange_id}] Trade keys: {list(trade.keys())}")
                for key in ['id', 'nonce', 'sequence']:
                    if key in trade: print(f"  {key}: {trade[key]}")
            
            await exchange.close()
        except Exception as e:
            print(f"Error testing {exchange_id}: {e}")
            # Ensure it's closed
            try: await exchange.close()
            except: pass

if __name__ == "__main__":
    asyncio.run(test_exchanges())
