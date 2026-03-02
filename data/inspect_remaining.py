import asyncio
import ccxt.pro as ccxt
import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from config.feeds_config import EXCHANGES_TO_TRACK

async def test_exchange(exchange_id):
    symbols = EXCHANGES_TO_TRACK.get(exchange_id)
    if not symbols: return
    
    try:
        exchange_class = getattr(ccxt, exchange_id)
        # Coinbase doesn't support 'future' defaultType in ccxt.pro easily, using default
        options = {'defaultType': 'future'} if exchange_id != 'coinbase' else {}
        exchange = exchange_class({'options': options})
        print(f"--- Testing {exchange_id} ---")
        symbol = symbols[0]
        
        # Test Order Book with 10s timeout
        print(f"[{exchange_id}] Watching Order Book for {symbol}...")
        try:
            ob = await asyncio.wait_for(exchange.watch_order_book(symbol), timeout=10)
            found_keys = [k for k in ['nonce', 'checksum', 'id', 'sequence'] if k in ob]
            print(f"[{exchange_id}] OB keys: {found_keys}")
            for key in found_keys:
                print(f"  {key}: {ob[key]}")
        except asyncio.TimeoutError:
            print(f"[{exchange_id}] OB Watch timed out.")
        except Exception as e:
            print(f"[{exchange_id}] OB Error: {e}")

        # Test Trades with 10s timeout
        print(f"[{exchange_id}] Watching Trades for {symbol}...")
        try:
            trades = await asyncio.wait_for(exchange.watch_trades(symbol), timeout=10)
            if trades:
                trade = trades[0]
                found_keys = [k for k in ['id', 'nonce', 'sequence'] if k in trade]
                print(f"[{exchange_id}] Trade keys: {found_keys}")
                for key in found_keys:
                    print(f"  {key}: {trade[key]}")
        except asyncio.TimeoutError:
            print(f"[{exchange_id}] Trade Watch timed out.")
        except Exception as e:
            print(f"[{exchange_id}] Trade Error: {e}")
            
        await exchange.close()
    except Exception as e:
        print(f"General Error testing {exchange_id}: {e}")

async def main():
    # Testing the remaining exchanges
    for eid in ['kraken', 'bitget', 'coinbase']:
        await test_exchange(eid)

if __name__ == "__main__":
    asyncio.run(main())
