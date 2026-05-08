# Page Replacement Algorithm Visualizer

## Executive Summary

This is an **interactive educational application** that visualizes memory management page replacement algorithms in Operating Systems. The visualizer implements four classical algorithms—**FIFO, LRU, LFU, and Optimal**—providing step-by-step simulation with metrics like hit ratio, fault ratio, and Bélády's anomaly detection.

**Target Audience:** Students, educators, and OS researchers  
**Key Features:** Real-time simulation, algorithm comparison, interactive UI, Bélády's anomaly detection

---

## Table of Contents

1. [Background Study](#background-study)
2. [Problem Statement](#problem-statement)
3. [OS Concepts Covered](#os-concepts-covered)
4. [Design Methodology](#design-methodology)
5. [Setup & Installation](#setup--installation)
6. [API Reference](#api-reference)
7. [Algorithm Explanations](#algorithm-explanations)
8. [Performance Metrics](#performance-metrics)

---

## Background Study

### What is Page Replacement?

In modern operating systems with **Virtual Memory**, the CPU addresses logical memory through a **Memory Management Unit (MMU)**, which translates logical page numbers to physical frame numbers. When a process requests a page that is not in physical memory (RAM), a **page fault** occurs, and the OS must:

1. Fetch the page from disk (slow operation)
2. Decide which frame (if full) to evict
3. Update page tables

The decision of _which frame to evict_ is determined by **page replacement algorithms**—the focus of this project.

### Why Page Replacement Matters

- **Performance Impact:** Page faults are 100,000+ times slower than memory access (disk I/O vs. CPU clock cycles)
- **Resource Optimization:** Intelligent algorithms reduce faults, improving system throughput
- **OS Design:** Understanding trade-offs between algorithms is fundamental to OS design
- **Real-World Applications:** Linux uses variants of LRU; databases implement custom strategies

### Design Methodology

This project follows a **modular, layered architecture**:

```
┌──────────────────────────────┐
│   Frontend (HTML/JS)         │  User Interaction & Visualization
│   - Interactive Controls     │
│   - Real-time Charts         │
│   - Step-by-Step Animation   │
└──────────────┬───────────────┘
               │ HTTP/REST API
┌──────────────▼───────────────┐
│   FastAPI Backend            │  Algorithm Orchestration
│   - Request Validation       │
│   - Algorithm Selection      │
│   - Metrics Calculation      │
└──────────────┬───────────────┘
               │ Imports
┌──────────────▼───────────────┐
│   Algorithm Package          │  Pure Algorithm Implementation
│   - fifo.py                  │
│   - lru.py                   │
│   - lfu.py                   │
│   - optimal.py               │
└──────────────────────────────┘
```

**Design Principles:**

- **Separation of Concerns:** Algorithm logic is isolated from API/UI logic
- **Reusability:** Algorithms can be imported independently
- **Extensibility:** New algorithms can be added without modifying core backend
- **Stateless Processing:** Each request is independent; no session management needed
- **Type Safety:** Pydantic models ensure request/response validation

---

## Problem Statement

**Challenge:** Educate students on page replacement algorithms with visual, interactive feedback.

**Constraints:**

- Support multiple algorithms simultaneously
- Enable algorithm comparison and performance analysis
- Detect anomalies (Bélády's anomaly in FIFO)
- Provide step-by-step trace for understanding
- No external dependencies for frontend (minimize setup complexity)

**Solution Scope:**

- Simulate 4 classical page replacement algorithms
- Generate step-by-step execution traces
- Compare performance across algorithms
- Detect and highlight anomalies

---

## OS Concepts Covered

### 1. Memory Management & Virtual Memory

- **Logical vs. Physical Memory:** Processes use logical addresses; MMU translates to physical
- **Pages & Frames:** Logical memory divided into pages; physical memory into frames
- **Page Tables:** Data structure mapping pages to frames
- **Page Faults:** Occurs when page not in physical memory

### 2. Page Replacement Policies

Each algorithm represents a different **eviction strategy** for full memory:

| Algorithm | Strategy                           | Best Case                   | Worst Case                |
| --------- | ---------------------------------- | --------------------------- | ------------------------- |
| FIFO      | Evict oldest page                  | Low overhead                | Anomaly possible          |
| LRU       | Evict least recently used          | Good temporal locality      | History tracking overhead |
| LFU       | Evict least frequently used        | Good for frequency patterns | Rare pages accumulate     |
| Optimal   | Evict page used furthest in future | Best performance            | Requires future knowledge |

### 3. Key Metrics

- **Page Fault:** Request for page not in memory → high penalty
- **Page Hit:** Request for page in memory → fast access
- **Hit Ratio:** (Hits / Total References) × 100%
- **Fault Ratio:** (Faults / Total References) × 100%
- **Bélády's Anomaly:** FIFO anomaly where more frames → more faults

### 4. Reference String

A sequence of page requests: `[1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5]`

---

## Project Structure

```
page_replacement_visualizer/
├── main.py              ← FastAPI backend + API endpoints
├── requirements.txt     ← Python dependencies (fastapi, uvicorn, pydantic)
├── index.html           ← Single-file React-free frontend
├── README.md            ← This file
├── DESIGN_METHODOLOGY.md ← Detailed design documentation
├── CONCEPTS.md          ← OS Memory Management theory
└── algorithms/
    ├── __init__.py      ← Algorithm registry
    ├── fifo.py          ← First-In-First-Out implementation
    ├── lru.py           ← Least Recently Used implementation
    ├── lfu.py           ← Least Frequently Used implementation
    └── optimal.py       ← Optimal (clairvoyant) implementation
```

---

## Setup & Installation

### 1. Install Python Dependencies

```bash
pip install -r requirements.txt
```

**Requirements:**

- `fastapi>=0.110.0` – Modern async web framework
- `uvicorn[standard]>=0.29.0` – ASGI server
- `pydantic>=2.0.0` – Data validation & serialization

### 2. Run Backend Server

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

- `--reload` – Auto-restart on file changes (development)
- `--host 0.0.0.0` – Listen on all network interfaces
- `--port 8000` – Default API port

**Verification:** Open http://localhost:8000/docs for interactive Swagger documentation.

### 3. Open Frontend

Simply open `index.html` in any modern browser. Ensure the API Base URL is set to `http://localhost:8000`.

Alternatively, serve locally:

```bash
python -m http.server 8080
# then open http://localhost:8080
```

---

## API Reference

### `POST /simulate`

Run a single algorithm and get step-by-step simulation data.

**Request body:**

```json
{
  "reference_string": [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5],
  "num_frames": 3,
  "algorithm": "LRU"
}
```

**Supported algorithms:** `FIFO`, `LRU`, `LFU`, `OPTIMAL`

**Response:**

```json
{
  "algorithm": "LRU",
  "reference_string": [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5],
  "num_frames": 3,
  "steps": [
    {
      "step": 1,
      "page": 1,
      "frames": [1, null, null],
      "hit": false,
      "replaced": null,
      "fault_count": 1,
      "hit_count": 0
    },
    {
      "step": 2,
      "page": 2,
      "frames": [1, 2, null],
      "hit": false,
      "replaced": null,
      "fault_count": 2,
      "hit_count": 0
    }
    // ...
  ],
  "total_faults": 8,
  "total_hits": 4,
  "hit_ratio": 0.3333,
  "fault_ratio": 0.6667
}
```

**Example curl:**

```bash
curl -X POST http://localhost:8000/simulate \
  -H "Content-Type: application/json" \
  -d '{
    "reference_string": [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5],
    "num_frames": 3,
    "algorithm": "FIFO"
  }'
```

---

### `POST /compare`

Run all four algorithms simultaneously and get comparative results plus insights.

**Request body:** (same as `/simulate`, `algorithm` field is ignored)

```json
{
  "reference_string": [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5],
  "num_frames": 3,
  "algorithm": "FIFO"
}
```

**Response:**

```json
{
  "results": [
    {
      "algorithm": "FIFO",
      "total_faults": 9,
      "total_hits": 3,
      "hit_ratio": 0.25,
      "fault_ratio": 0.75,
      "steps": [ ... ]
    },
    { "algorithm": "LRU", ... },
    { "algorithm": "LFU", ... },
    { "algorithm": "OPTIMAL", ... }
  ],
  "beladys_anomaly_detected": true,
  "insights": [
    "OPTIMAL performed best with 7 page faults (41.7% hit ratio).",
    "FIFO had the most faults: 9 (25.0% hit ratio).",
    "LRU is 1 fault(s) away from the theoretical optimal.",
    "FIFO uses 2 more fault(s) than the Optimal algorithm..."
  ]
}
```

**Example curl:**

```bash
curl -X POST http://localhost:8000/compare \
  -H "Content-Type: application/json" \
  -d '{
    "reference_string": [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5],
    "num_frames": 3,
    "algorithm": "FIFO"
  }'
```

---

## Algorithm Notes

| Algorithm   | Strategy                           | Anomaly                         | Practical Use                   |
| ----------- | ---------------------------------- | ------------------------------- | ------------------------------- |
| **FIFO**    | Evict oldest loaded page           | Susceptible to Bélády's anomaly | Simple, but suboptimal          |
| **LRU**     | Evict least recently used          | No                              | Close to optimal in practice    |
| **LFU**     | Evict least frequently used        | No                              | Good for skewed access patterns |
| **Optimal** | Evict page used furthest in future | No                              | Theoretical benchmark only      |

### Bélády's Anomaly

Only FIFO can exhibit this: adding more physical frames increases page faults.
Use the **Bélády Demo** tab to observe this on the classic reference string `1 2 3 4 1 2 5 1 2 3 4 5`.

---

## Frontend Features

- **Simulate tab** — step-by-step frame animation with play/pause/prev/next controls
- **Compare tab** — side-by-side metrics + Chart.js bar charts for all 4 algorithms
- **Step Table tab** — full tabular breakdown of every reference step
- **Bélády Demo tab** — line chart of FIFO/LRU/Optimal faults vs frame count; red dots mark anomaly points

---

## Presets

| Preset           | Reference String          | Frames | Purpose                                           |
| ---------------- | ------------------------- | ------ | ------------------------------------------------- |
| Classic (Belady) | `1 2 3 4 1 2 5 1 2 3 4 5` | 3      | Standard textbook example; shows Bélády's anomaly |
| Thrashing Demo   | `1 2 3 1 2 3 1 2 3 1 2 3` | 2      | Extreme working set vs frame mismatch             |
| Locality Pattern | `1 2 1 1 3 1 2 4 1 2 5 1` | 3      | Demonstrates temporal locality (LRU advantage)    |

---

## Algorithm Explanations

### 1. FIFO (First-In-First-Out)

**Algorithm:**

```
When memory is full and a page fault occurs:
  - Evict the page that was loaded first (oldest)
  - Load the new page
```

**Implementation Details:**

- Uses a queue to track page load order
- Time Complexity: O(n) per fault
- Space Complexity: O(m) where m = num_frames

**Pros:**

- Simple to implement
- Minimal overhead (just queue maintenance)
- Fair to all pages

**Cons:**

- **Bélády's Anomaly:** More frames can → more faults
- No consideration for page usage patterns
- Often produces worse results than LRU

**Real Example:**

```
Reference: [1, 2, 3, 4, 1, 2, 5]
Frames: 3

Step 1: Load 1       → [1, -, -]      Fault
Step 2: Load 2       → [1, 2, -]      Fault
Step 3: Load 3       → [1, 2, 3]      Fault
Step 4: Load 4       → [2, 3, 4]      Fault (evict 1, oldest)
Step 5: Hit 1        → [2, 3, 4]      Hit (1 not loaded!)
        Actually Load 1 → [3, 4, 1]   Fault (1 not there, evict 2)
Step 6: Hit 2        → [4, 1, 2]      Fault (evict 3)
Step 7: Load 5       → [1, 2, 5]      Fault (evict 4)

Total: 6 Faults, 1 Hit
```

---

### 2. LRU (Least Recently Used)

**Algorithm:**

```
When memory is full and a page fault occurs:
  - Evict the page that was least recently used (referenced furthest in past)
  - Load the new page
```

**Implementation Details:**

- Uses OrderedDict to track recency
- On hit: move accessed page to end (most recent)
- Time Complexity: O(n) per operation (but amortized O(1) with proper data structures)
- Space Complexity: O(m) where m = num_frames

**Pros:**

- Exploits **temporal locality** principle
- Performance close to Optimal in real workloads
- No anomalies (monotonically improves with more frames)
- Often used in CPU caches and OS virtual memory

**Cons:**

- More complex than FIFO
- Requires tracking access time for each page
- Higher CPU/memory overhead than FIFO

**Real Example:**

```
Reference: [1, 2, 3, 4, 1, 2, 5]
Frames: 3

Step 1: Load 1       → [1, -, -]      Fault (most recent: 1)
Step 2: Load 2       → [1, 2, -]      Fault (most recent: 2)
Step 3: Load 3       → [1, 2, 3]      Fault (most recent: 3)
Step 4: Load 4       → [2, 3, 4]      Fault (evict 1, least recent)
Step 5: Hit 1        → [3, 4, 1]      Fault (evict 2, which is now least recent)
Step 6: Hit 2        → [4, 1, 2]      Fault (evict 3)
Step 7: Load 5       → [1, 2, 5]      Fault (evict 4)

Total: 6 Faults, 1 Hit (Note: Same as FIFO for this example)
```

---

### 3. LFU (Least Frequently Used)

**Algorithm:**

```
When memory is full and a page fault occurs:
  - Evict the page with lowest access frequency
  - If tied: evict the one with earliest timestamp (least recent among LFU)
  - Load the new page
```

**Implementation Details:**

- Maintains frequency counter for each page
- Tracks order of first access for tie-breaking
- Time Complexity: O(m) per fault (iterate frames to find min frequency)
- Space Complexity: O(m)

**Pros:**

- Works well for **skewed access patterns**
- Prevents "cold" pages (rarely used) from staying
- Good for caching scenarios with popularity distribution

**Cons:**

- Complex implementation
- Cannot adapt quickly to changing patterns
- Frequency grows unbounded (might need periodic reset)

**Real Example:**

```
Reference: [1, 1, 1, 2, 2, 3, 4, 5]
Frames: 2

Step 1: Load 1       → [1, -]  Freq: {1:1}   Fault
Step 2: Hit 1        → [1, -]  Freq: {1:2}   Hit
Step 3: Hit 1        → [1, -]  Freq: {1:3}   Hit
Step 4: Load 2       → [1, 2]  Freq: {1:3, 2:1} Fault
Step 5: Hit 2        → [1, 2]  Freq: {1:3, 2:2} Hit
Step 6: Load 3       → [1, 3]  Freq: {1:3, 3:1} Fault (evict 2, freq=2<1:freq=3)
Step 7: Load 4       → [1, 4]  Freq: {1:3, 4:1} Fault
Step 8: Load 5       → [1, 5]  Freq: {1:3, 5:1} Fault

Total: 6 Faults, 2 Hits
```

---

### 4. Optimal (Clairvoyant)

**Algorithm:**

```
When memory is full and a page fault occurs:
  - Look at the FUTURE reference string
  - Evict the page that will be used furthest in the future
  - Load the new page
```

**Implementation Details:**

- Requires knowledge of future references (unrealistic!)
- Scans remaining reference string for each page
- Time Complexity: O(m × n) per fault
- Space Complexity: O(m)

**Pros:**

- **Best possible performance** (theoretical lower bound)
- Used as benchmark to evaluate other algorithms
- Demonstrates ideal case for understanding trade-offs

**Cons:**

- **Impossible to implement in real systems** (doesn't know the future!)
- Only practical for offline optimization/analysis
- Extremely high computational cost

**Real Example:**

```
Reference: [1, 2, 3, 4, 1, 2, 5]
Frames: 3

Step 1: Load 1       → [1, -, -]                Fault (future: [2,3,4,1,2,5])
Step 2: Load 2       → [1, 2, -]                Fault (future: [3,4,1,2,5])
Step 3: Load 3       → [1, 2, 3]                Fault (future: [4,1,2,5])
Step 4: Load 4       → [1, 2, 4]                Fault (evict 3; furthest use)
        (3 used at ∞, 1 at step 5, 2 at step 6, 4 in frame)
Step 5: Hit 1        → [1, 2, 4]                Hit (future: [2,5])
Step 6: Hit 2        → [1, 2, 4]                Hit (future: [5])
Step 7: Load 5       → [1, 2, 5]                Fault (evict 4; not in future)

Total: 4 Faults, 2 Hits (Best possible!)
```

---

## Performance Metrics

### Hit Ratio

$$\text{Hit Ratio} = \frac{\text{Number of Page Hits}}{\text{Total References}} \times 100\%$$

- Higher is better
- Reflects how efficiently the algorithm utilizes physical memory

### Fault Ratio

$$\text{Fault Ratio} = \frac{\text{Number of Page Faults}}{\text{Total References}} \times 100\%$$

- Lower is better
- Note: Hit Ratio + Fault Ratio = 1.0

### Example Metrics

For reference string `[1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5]` with 3 frames:

| Algorithm | Faults | Hits | Hit Ratio | Fault Ratio |
| --------- | ------ | ---- | --------- | ----------- |
| FIFO      | 9      | 3    | 25.0%     | 75.0%       |
| LRU       | 8      | 4    | 33.3%     | 66.7%       |
| LFU       | 8      | 4    | 33.3%     | 66.7%       |
| Optimal   | 7      | 5    | 41.7%     | 58.3%       |

---

## Bélády's Anomaly

### What is it?

In most page replacement algorithms, increasing the number of frames should **never increase** the number of page faults—it's intuitive. However, **FIFO violates this principle**.

### Mathematical Definition

For a given reference string $R$ and page replacement algorithm $A$:

$$\text{Anomaly exists if: } f_A(R, m) < f_A(R, m+1)$$

where $f_A(R, m)$ = faults with algorithm $A$ on reference string $R$ with $m$ frames.

### Example: Classic Bélády Reference String

Reference: `[1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5]`

| Frames | FIFO Faults | LRU Faults | Note                   |
| ------ | ----------- | ---------- | ---------------------- |
| 1      | 12          | 12         | Every ref is a fault   |
| 2      | 10          | 8          | FIFO increases!        |
| 3      | 9           | 8          | FIFO increases!        |
| 4      | 10          | 7          | FIFO increases!        |
| 5      | 5           | 5          | FIFO finally decreases |

With FIFO, frames 1→2→3 increases faults (9→10), demonstrating the anomaly!

### Why Does This Happen?

FIFO's decision is based purely on **load order**, not on **usage pattern**. When you add a frame:

1. A page that was evicted might now stay loaded
2. But this page might be referenced much later
3. Other actively-used pages get evicted earlier
4. Result: **more faults overall**

---

## How to Use This Project

### For Learning

1. **Start with FIFO:** Understand the simplest algorithm first
2. **Compare with LRU:** Observe how recency improves performance
3. **Run the Bélády Demo:** See the anomaly in action
4. **Experiment:** Try different reference strings and frame counts

### For Teaching

- Use the interactive UI to demonstrate concepts in class
- Show Swagger docs (`/docs`) to explain REST API design
- Highlight the code structure as an example of clean, modular Python

### For Research

- Extend the algorithms (add Working Set, Segment Replacement)
- Implement new visualization options
- Generate synthetic workloads to study performance characteristics

---

## Code Quality & Design

### Architecture Benefits

- **Modularity:** Algorithms isolated in separate files
- **Extensibility:** Add new algorithms without modifying existing code
- **Testability:** Each algorithm can be tested independently
- **Maintainability:** Clear separation between logic, API, and UI

### Technologies & Rationale

| Component       | Technology | Rationale                                     |
| --------------- | ---------- | --------------------------------------------- |
| Backend         | FastAPI    | Modern, fast, async-ready, auto-docs          |
| Async Server    | Uvicorn    | Lightweight ASGI server, supports concurrency |
| Data Validation | Pydantic   | Type-safe request/response handling           |
| Frontend        | Vanilla JS | No build step, instant viewing, educational   |
| Charts          | Chart.js   | Simple, dependency-light visualization        |

---

## References & Further Reading

1. **Classic Operating Systems Textbooks:**
   - Operating Systems Concepts (Silberschatz, Galvin, Gagne) - Chapters on Memory Management
   - Modern Operating Systems (Tanenbaum) - Virtual Memory

2. **Academic Papers:**
   - Bélády, L. A. (1966). "A Study of Replacement Algorithms for Virtual-Storage Computer Systems"
   - Robinson, J. T. (1976). "Some Analysis Techniques for Memory Management Algorithms"

3. **Online Resources:**
   - Page Replacement Algorithms: https://www.geeksforgeeks.org/page-replacement-algorithms-in-operating-systems/
   - Bélády's Anomaly: https://en.wikipedia.org/wiki/B%C3%A9l%C3%A1dy%27s_anomaly

---

## License & Attribution

This educational project is designed for learning purposes. Feel free to extend, modify, and redistribute.

**Created as:** Course assignment demonstrating OS Memory Management concepts.

---

## Support & Contributions

For questions, issues, or suggestions:

- Review the code comments and docstrings
- Check the API documentation at `http://localhost:8000/docs`
- Examine the algorithm implementations in `algorithms/` folder
