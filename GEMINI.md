# Gemini Project: CCXT Data Feed

## Project Overview

This project is a Python-based data feed for cryptocurrency exchanges, utilizing the `ccxt` library. It's designed to connect to multiple exchanges, stream various types of market data (tickers, order books, trades), and process it in a structured manner.

The architecture is composed of several key components:

*   **`feeds`**: Contains wrappers for different data feeds from `ccxt`. The `BaseFeedWrapper` provides a common interface for managing connections, including a watchdog for automatic restarts.
*   **`data`**: Defines the data structures for storing market data. `BaseMarketData` is the base class, with specific implementations like `OrderBookData` for handling order book snapshots.
*   **`config`**: This directory is intended to hold configuration files, such as `feeds_config.py`, which likely specifies the exchanges and symbols to track.
*   **`utils`**: A directory for utility functions.
*   **`schema`**: This directory is likely used for defining data schemas, possibly for validation or serialization purposes.

## Building and Running

The project is designed to be run as a Python application. While there are no explicit build steps, you will need to install the required dependencies.

**1. Install Dependencies:**

It's recommended to use a virtual environment.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirement.txt
```

*TODO: The `requirement.txt` file is currently empty. It should be populated with the necessary packages, such as `ccxt`, `orjson`, and any other libraries used in the project.*

**2. Run the Data Feed:**

The `feeds/ticker_feed_wrapper.py` file contains a `main` function that demonstrates how to run the data feed. You can run it directly:

```bash
python3 feeds/ticker_feed_wrapper.py
```

This will start streaming ticker data for the exchanges and symbols defined in `config/feeds_config.py`.

## Development Conventions

*   **Asynchronous Code:** The project heavily relies on `asyncio` for handling concurrent network operations. `async/await` syntax is used throughout the codebase.
*   **Object-Oriented Design:** The code is structured using classes, with base classes providing common functionality and subclasses implementing specific logic for different data types and feeds.
*   **Type Hinting:** The code uses type hints to improve readability and allow for static analysis.
*   **Configuration:** The project uses a `config` directory for managing settings. This allows for easy modification of parameters like the exchanges and symbols to track.
*   **Error Handling:** The `BaseFeedWrapper` includes a watchdog mechanism to handle connection errors and restart the feed automatically. The code also includes `try...except` blocks for handling exceptions during data processing.
*   **Modularity:** The project is divided into several modules, each with a specific responsibility. This makes the code easier to understand, maintain, and extend.


## Additional Coding Preference
pls ignore the `feeds` directory, it is not used in the current implementation.
only modify from 'data' directory.
when you test and run the script pls activate the python virtual env in the .venv folder first.