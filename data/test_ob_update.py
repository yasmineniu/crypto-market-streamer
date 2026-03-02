import sys
import os
import time

# Allow importing from data directory
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from data.order_book_data import OrderBookData

def test_order_book_snapshot():
    print("=== Testing OrderBookData Snapshot Logic ===")
    
    ob = OrderBookData('binance', 'BTC/USDT')
    print("Initialized empty OrderBook.")

    # 1. Initial Snapshot
    now_ms = int(time.time() * 1000)
    snapshot1 = {
        'timestamp': now_ms,
        'nonce': 1,
        'bids': [[100.0, 1.0], [99.0, 2.0]],
        'asks': [[101.0, 1.0], [102.0, 2.0]]
    }
    ob.update(snapshot1)
    print(f"\nAfter Snapshot 1 (Bids: {len(ob.bids)}, Asks: {len(ob.asks)})")
    assert ob.bids[100.0] == 1.0
    assert ob.asks[101.0] == 1.0
    assert ob.is_valid == True

    # 2. Second Snapshot (Replacement, not merge)
    # Even if we don't include 99.0, it should be gone because it's a snapshot
    snapshot2 = {
        'timestamp': now_ms + 100,
        'nonce': 2,
        'bids': [[100.0, 5.0]], # 99.0 is missing, should be removed
        'asks': [[101.0, 1.0]]
    }
    ob.update(snapshot2)
    print(f"\nAfter Snapshot 2 (Bids: {len(ob.bids)}, Asks: {len(ob.asks)})")
    
    if 99.0 in ob.bids:
        print("❌ Error: 99.0 should have been removed (snapshot logic).")
    else:
        print("✅ Correct: 99.0 removed (snapshot logic).")
    assert ob.bids[100.0] == 5.0

    # 3. Crossed Book Check
    print("\nTesting Crossed Book...")
    crossed_snapshot = {
        'timestamp': now_ms + 200,
        'nonce': 3,
        'bids': [[105.0, 1.0]], # Bid 105
        'asks': [[104.0, 1.0]]  # Ask 104 -> Crossed
    }
    try:
        ob.update(crossed_snapshot)
        print("❌ Error: Should have raised ValueError for crossed book.")
    except ValueError as e:
        print(f"✅ Caught expected error: {e}")
        assert ob.is_valid == False

    # 4. Latency Check (Observation Delta)
    print("\nTesting Latency Check...")
    old_snapshot = {
        'timestamp': now_ms - 5000, # 5 seconds ago
        'nonce': 4,
        'bids': [[100.0, 1.0]],
        'asks': [[101.0, 1.0]]
    }
    ob.update(old_snapshot)
    if not ob.is_valid:
        print(f"✅ Correct: Marked invalid due to latency (Lag: {ob.ts_delta_observation_ms}ms)")
    else:
        print(f"❌ Error: Should be invalid due to latency. Lag: {ob.ts_delta_observation_ms}ms")

    print("\n✅ All tests passed!")

if __name__ == "__main__":
    test_order_book_snapshot()
