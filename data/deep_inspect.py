import asyncio
import ccxt.pro as ccxt
import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from config.feeds_config import EXCHANGES_TO_TRACK

async def inspect_info(exchange_id):
    symbols = EXCHANGES_TO_TRACK.get(exchange_id)
    if not symbols: return
    
    try:
        exchange_class = getattr(ccxt, exchange_id)
        # Coinbase doesn't support 'future' defaultType in ccxt.pro easily, using default
        options = {'defaultType': 'future'} if exchange_id != 'coinbase' else {}
        exchange = exchange_class({'options': options})
        print(f"--- Deep Inspection: {exchange_id} ---")
        symbol = symbols[0]
        
        try:
            ob = await asyncio.wait_for(exchange.watch_order_book(symbol), timeout=15)
            info = ob.get('info', {})
            print(f"[{exchange_id}] Standard Nonce: {ob.get('nonce')}")
            print(f"[{exchange_id}] Standard Checksum: {ob.get('checksum')}")
            
            if isinstance(info, dict):
                print(f"[{exchange_id}] Raw 'info' keys: {list(info.keys())}")
                # Search for interesting keys in a case-insensitive way if needed, but let's stick to known ones first
                interesting_keys = ['seq', 'sequence', 'u', 'U', 'cid', 'checksum', 'ts', 'timestamp', 'version', 'update_id', 'lastUpdateId']
                found_interesting = {k: info[k] for k in interesting_keys if k in info}
                if found_interesting:
                    print(f"[{exchange_id}] Interesting 'info' fields: {found_interesting}")
                else:
                    print(f"[{exchange_id}] Raw 'info' snippet: {str(info)[:300]}")
            else:
                print(f"[{exchange_id}] Raw 'info' type {type(info)}: {str(info)[:300]}")
                
        except asyncio.TimeoutError:
            print(f"[{exchange_id}] OB Watch timed out.")
        except Exception as e:
            print(f"[{exchange_id}] OB Error: {e}")
            
        await exchange.close()
    except Exception as e:
        print(f"General Error testing {exchange_id}: {e}")

async def main():
    for eid in ['kraken', 'bitget', 'coinbase']:
        await inspect_info(eid)

if __name__ == "__main__":
    asyncio.run(main())
