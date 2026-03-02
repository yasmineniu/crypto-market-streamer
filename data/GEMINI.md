# Data Module: Market Data Structures

This directory contains the core data structures used to store, validate, and process market data fetched from cryptocurrency exchanges via CCXT.

## Architecture

The module uses an object-oriented approach with a base class providing common functionality and specialized subclasses for different types of market data.

### `BaseMarketData`
The foundation for all data types. It centralizes:
- **Identification**: `exchange_id` and `symbol`.
- **Timing Metrics**:
    - `timestamp_ms`: The exchange's execution time.
    - `ts_delta_observation_ms`: **Latency** (Local arrival time - Exchange time).
    - `ts_delta_consecutive_ms`: **Gap** (Time between consecutive updates).
- **Validation**: `is_valid` flag to mark data that fails integrity or latency checks.
- **Unified Timing**: The `_update_timing()` method ensures all subclasses calculate latency and gaps consistently.

### `OrderBookData`
Specialized for handling L2 order book snapshots.
- **Storage**: Uses Python dictionaries (`self.bids`, `self.asks`) with `price` as the key for efficient access and updates.
- **Snapshot Logic**: Updates involve a **full state replacement**. If a price level is not present in the new snapshot, it is removed.
- **Integrity Checks**:
    - **Latency Threshold**: Marks data as invalid if latency exceeds 2000ms.
    - **Gap Threshold**: Marks data as invalid if the time between updates exceeds 2000ms.
    - **Crossed Book**: Raises a `ValueError` if the best bid price is greater than or equal to the best ask price.

### `TradeData`
Designed for individual trade executions.
- **Fields**: Captures `price`, `amount`, `side`, `trade_id`, and `cost`.
- **Timing**: Automatically calculates latency using the trade's execution timestamp.

## Coding Conventions & Design Patterns

The implementation follows these core patterns to ensure high performance and reliability:

- **Async-First Concurrency**: Utilizes `asyncio.gather()` to manage hundreds of concurrent WebSocket streams for multiple exchanges and symbols without blocking the event loop.
- **State-Update Pattern**: Data objects (e.g., `OrderBookData`) are long-lived. They are initialized once and then continuously updated via an `.update()` method as new messages arrive.
- **Local Heartbeat Tracking**: In addition to exchange timestamps, we track `last_received_at` locally. This allows the system to detect stale connections even if the exchange's clock is drift-free.
- **Resilient Streaming**: All streaming loops implement a "Wait-and-Retry" logic: if a connection fails, the loop catches the exception, waits 5 seconds, and automatically re-establishes the subscription.
- **Dynamic Watchdog Thresholds**: Monitoring logic is configured with exchange-specific profiles (e.g., a strict 60s timeout for Binance vs. a relaxed 300s for Kraken) to avoid false positives on low-frequency pairs.
- **Strict Typing**: All classes and methods utilize Python type hinting to improve maintainability and support static analysis.
- **Uniform Serialization**: Every data structure implements a `to_dict()` method, providing a consistent interface for downstream consumers or logging.

## Usage

### Updating Data
Data objects are typically initialized once per symbol and then updated as new data arrives from the exchange feeds:

```python
ob = OrderBookData('binance', 'BTC/USDT')
# ... on new websocket message ...
ob.update(ccxt_order_book_snapshot)
```

### Serialization
All data classes implement `to_dict()`. The `OrderBookData` implementation ensures that bids and asks are converted back into **sorted lists** (Bids descending, Asks ascending) to maintain standard order book format for downstream consumers.

## Testing
- `test_data_collection.py`: An integration test that connects to live exchanges (via `ccxt.pro`) to verify that the data structures correctly parse real-world messages.
- `test_ob_update.py`: Unit tests for the `OrderBookData` logic, covering snapshot replacement, latency detection, and crossed-book validation.


### note:
pls ignore the `feeds` directory, it is not used in the current implementation.
only modify from 'data' directory.