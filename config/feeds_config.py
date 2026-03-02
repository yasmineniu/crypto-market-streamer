# Logic separated from the implementation
# This dictionary defines which exchanges and symbols the feed wrapper should track.

EXCHANGES_TO_TRACK = {
    'binance': ['BTC/USDT','ETH/USDT','SOL/USDT'],
    'bybit': ['BTC/USDT','ETH/USDT','SOL/USDT'],
    'okx': ['BTC/USDT:USDT','ETH/USDT:USDT','SOL/USDT:USDT'],
    'bitget': ['BTC/USDT','ETH/USDT','SOL/USDT'],
    'kraken': ['BTC/USDT','ETH/USDT','SOL/USDT'],
    'coinbase': ['BTC/USDT','ETH/USDT','SOL/USDT']
}

# Watchdog configuration: Dynamic thresholds based on exchange liquidity/frequency
STALE_THRESHOLDS = {
    'binance': 60,      # High-Frequency
    'bybit': 60,        # High-Frequency
    'okx': 60,          # High-Frequency
    'bitget': 120,      # Medium-Frequency
    'kraken': 300,      # Low-Frequency
    'coinbase': 120,    # Medium-Frequency
}

DEFAULT_STALE_THRESHOLD = 120
