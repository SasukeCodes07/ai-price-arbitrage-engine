# High-Frequency Asynchronous Triangular Arbitrage Engine 🚀

A high-performance, concurrent data engineering pipeline built in Python using **FastAPI** and **Asyncio**. This system continuously ingests a streaming simulated real-time market data feed, caches the latest order book cross-rates in memory, and evaluates multi-directional triangular arbitrage opportunities within sub-15ms windows.

---

## 🏗️ System Architecture

The application bypasses traditional blocking execution models by utilizing an **Event-Driven Asynchronous Lifecycle**. The codebase is completely decoupled into three specialized modules:

1. **`market_feeder.py` (The Streaming Ingestion Node):** An asynchronous generator (`AsyncGenerator`) that simulates a real-time financial market exchange feed. It utilizes a mathematical random-walk model to continuously drift currency cross-rates (`USD/EUR`, `EUR/GBP`, `GBP/USD`) and periodically injects pricing anomalies to stress-test detection layers.
2. **`analytics.py` (The Quantitative Calculation Brain):** A highly optimized tracking class (`ArbitrageDetector`) that handles memory-cached pricing state matrices. It evaluates real-time transaction costs through concurrent multi-directional loops immediately upon receiving an incoming market tick.
3. **`main.py` (The Lifecycle Orchestrator):** Built on **FastAPI**, this module handles application lifespan routing. It boots non-blocking background workers on system initialization, pipes streaming payloads across components, and exposes clean REST API endpoints for data extraction.

---

## 🔢 Mathematical Execution Logic

The system scans for spatial pricing dislocations across three interconnected asset edges (**USD ➔ EUR ➔ GBP**). To maintain absolute alignment with institutional order books, calculations utilize the exact execution spread metrics (**Bid** vs **Ask**):

* **Loop A (Clockwise Matrix):** $USD \rightarrow EUR \rightarrow GBP \rightarrow USD$
  $$\text{Execution Yield} = \left(\frac{1.0}{\text{Ask}_{\text{USD/EUR}}}\right) \times \left(\frac{1.0}{\text{Ask}_{\text{EUR/GBP}}}\right) \times \text{Bid}_{\text{GBP/USD}}$$

* **Loop B (Counter-Clockwise Matrix):** $USD \rightarrow GBP \rightarrow EUR \rightarrow USD$
  $$\text{Execution Yield} = \left(\frac{1.0}{\text{Ask}_{\text{GBP/USD}}}\right) \times \text{Bid}_{\text{EUR/GBP}} \times \text{Bid}_{\text{USD/EUR}}$$

If the resulting yield ratio breaks above the parameterized `profit_threshold` (e.g., `0.0001` or `0.01%`), an immediate structural alert is logged to the console core and tracked inside a bounded historical data matrix.

---

## 💻 Tech Stack & Tooling

* **Language:** Python 3.11+
* **Framework:** FastAPI (Asynchronous Web Routing Layer)
* **Server Infrastructure:** Uvicorn (ASGI Production Web Server Implementation)
* **Concurrency:** Asyncio (Non-blocking Co-routines and Task Management)
* **Environment Control:** Python Virtual Environments (`venv`)

---

