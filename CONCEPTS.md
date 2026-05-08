# OS Memory Management Concepts

A comprehensive guide to Operating Systems memory management, virtual memory, and page replacement algorithms.

---

## Table of Contents

1. [Memory Hierarchy](#memory-hierarchy)
2. [Virtual Memory](#virtual-memory)
3. [Paging & Page Tables](#paging--page-tables)
4. [Page Faults & Replacement](#page-faults--replacement)
5. [Locality Principles](#locality-principles)
6. [Algorithm Trade-offs](#algorithm-trade-offs)
7. [Performance Metrics](#performance-metrics)
8. [Real-World Considerations](#real-world-considerations)

---

## Memory Hierarchy

### The Problem: Memory Speed vs. Capacity

Modern computer systems face a fundamental trade-off:

```
Speed       vs       Capacity
├─ CPU Registers: Nanoseconds, ~1 KB
├─ L1 Cache:      Nanoseconds, ~32 KB
├─ L2 Cache:      ~10 ns, ~256 KB
├─ L3 Cache:      ~40 ns, ~8 MB
├─ RAM:           ~100 ns, ~16 GB
└─ Disk:          ~10 ms, ~2 TB
```

**The CPU can access memory once per nanosecond**, but:

- RAM access takes ~100 ns (100× slower)
- Disk access takes ~10 ms (10 million× slower)

### Memory Hierarchy Strategy

Systems use a **hierarchy** to provide the illusion of:

- **Fast memory** (like registers) with
- **Large capacity** (like disks)

The trick: Keep frequently-used data in fast, small memory; use slow, large memory as backup.

---

## Virtual Memory

### Physical vs. Logical Address Space

| Aspect          | Physical Memory                  | Logical Memory                                       |
| --------------- | -------------------------------- | ---------------------------------------------------- |
| **What it is**  | Actual RAM installed in computer | Address space seen by processes                      |
| **Size**        | Fixed (e.g., 8 GB)               | Can exceed physical (e.g., 4 GB process on 2 GB RAM) |
| **Addresses**   | 0x00000000 - 0xFFFFFFFF          | Process-local (0x00000000 per process)               |
| **Who sees it** | Hardware (MMU)                   | Software (process)                                   |
| **Overhead**    | None                             | Translation overhead                                 |

### Virtual Memory Benefits

1. **Isolation:** Each process thinks it has exclusive memory; protected from others
2. **Flexibility:** Process can use more memory than available (using disk)
3. **Simplicity:** Programmers don't worry about physical addresses
4. **Efficiency:** OS can manage memory dynamically

### Memory Management Unit (MMU)

The **MMU** is hardware that translates logical → physical addresses:

```
Process Issues:
    MOV r1, [0x1000]
         ↓ (logical address 0x1000)
    ↓
MMU Translation:
    Consult page table
    0x1000 → Frame 500
         ↓
Physical Access:
    RAM[500 * 4096 + offset] = value
```

**Latency:** ~2-3 additional memory accesses per translation (cached in TLB)

---

## Paging & Page Tables

### Why Paging?

Early systems used **segmentation** (variable-size regions), but:

- External fragmentation (wasted space between segments)
- Complex memory management
- Difficult to swap to disk

**Paging** divides memory into fixed-size chunks:

```
Logical Memory          Physical Memory
┌──────┐                ┌──────┐
│Page 0│◄───────────────│Frame 0│
├──────┤                ├──────┤
│Page 1│    Mapping     │Frame 1│
├──────┤◄───────────────│......│
│Page 2│                │Frame N│
└──────┘                └──────┘
   |                         |
Process Address Space    Physical RAM
(logical)                (physical)
```

### Page Table Structure

The **page table** maps logical pages to physical frames:

```
Logical Address: 0x12345
                 ├─ Page Number: 0x1 (upper bits)
                 └─ Page Offset: 0x2345 (lower bits)

Page Table Entry for Page 0x1:
    ├─ Valid Bit: 1 (page in memory)
    ├─ Frame Number: 500
    ├─ Protection Bits: read/write/execute
    ├─ Modified Bit: 0 (clean)
    └─ Referenced Bit: 1 (recently used)

Physical Address = (Frame Number << 12) | Page Offset
                 = (500 << 12) | 0x2345
                 = 0x7E42345
```

### Multi-Level Page Tables

For 64-bit systems, a single page table would need 2^64 entries (impossible).

Solution: **Multi-level paging**

```
Virtual Address: 0x123456789ABC

Level 1 (Page Directory):  [1] → address of Level 2 table
    ↓
Level 2 (Page Directory Pointer): [2] → address of Level 3 table
    ↓
Level 3 (Page Table): [3] → address of Level 4 table
    ↓
Level 4 (Page Table): [456] → Frame 789
    ↓
Page Offset: 0xABC

Physical Address = Frame 789 << 12 | 0xABC
```

**Advantage:** Only allocate page table entries for memory actually used.

### TLB (Translation Lookaside Buffer)

Looking up page table on every address translation would be slow.

Solution: **Cache page table entries** in the TLB:

```
CPU Issues Address:    0x12345000
    ↓
    ├─ Check TLB: Is page 0x12 cached?
    │   └─ YES: Return cached frame (nanoseconds)
    │
    └─ NO: Walk page table
        └─ Return frame, cache in TLB (microseconds)
```

**TLB Hit Rate:** ~98-99% (misses only on context switch or sparse accesses)

---

## Page Faults & Replacement

### What Is a Page Fault?

A **page fault** occurs when a process references a page not currently in physical memory.

```
Process: MOV r1, [0x5000]
         └─ Page 5 not in memory

Hardware:
    1. Raise Page Fault exception
    2. CPU jumps to OS fault handler
    3. OS takes over

OS Handler:
    1. Find page 5 on disk
    2. Find a free frame (or evict a page)
    3. Read page 5 from disk into frame
    4. Update page table
    5. Resume process from same instruction

Process: MOV r1, [0x5000]
         └─ Retry: Page 5 now in memory (success)
```

### Page Fault Latency

```
Instruction Execution:  ~1 nanosecond
    ↓
Page Fault:              ~10 milliseconds (disk I/O)
    ↓
Ratio:                   10 million× slower!
```

**Impact:** On workload with 1% fault rate:

- Average instruction: 0.99 × 1 ns + 0.01 × 10 ms = **100 microseconds**
- Without paging: 1 ns
- **Slowdown: 100,000×**

This demonstrates the critical importance of **minimizing page faults**.

### Page Replacement Decision

When memory is full and a new page must be loaded:

```
Physical Memory (Full)
┌─────────┐
│ Page 1  │
├─────────┤
│ Page 3  │
├─────────┤
│ Page 7  │ ◄ Which page to evict?
└─────────┘

New Page Incoming: Page 9

Decision Rule: Depends on algorithm
    FIFO:       Evict Page 1 (oldest)
    LRU:        Evict Page X (least recently used)
    LFU:        Evict Page Y (least frequently used)
    Optimal:    Evict Page Z (used furthest in future)
```

---

## Locality Principles

### Principle of Temporal Locality

**Definition:** If a memory location is referenced, it is likely to be referenced again soon.

**Example:**

```c
for (int i = 0; i < 1000000; i++) {
    sum += array[i];  // Array[i] referenced, then array[i+1], array[i+2]...
}
```

Each array element is referenced once (temporal locality for instructions).

**Implication:** Recently used pages should stay in memory.

**Algorithm:** **LRU exploits this principle.**

### Principle of Spatial Locality

**Definition:** If a memory location is referenced, nearby locations are likely to be referenced soon.

**Example:**

```c
int matrix[100][100];
for (int i = 0; i < 100; i++)
    for (int j = 0; j < 100; j++)
        sum += matrix[i][j];  // Access sequential array elements
```

Sequential array elements fit on same page (spatial locality).

**Implication:** When a page is loaded, subsequent accesses to nearby addresses are fast.

**Algorithm:** **Prefetching** loads nearby pages preemptively.

### Reference String

A **reference string** is the sequence of page requests generated by a program:

```
Program Code:
    x = array[0];      ← Page A
    y = array[100];    ← Page B
    x = x + y;         ← No page access
    print(x);          ← Page C (code for print)

Reference String: [A, B, C]

With paging (page size = 512 bytes):
    array[0] and array[100] might be on same page
    Reference String: [A, A, C]
```

**Analysis:** We analyze algorithms using reference strings to measure performance.

---

## Algorithm Trade-offs

### FIFO (First-In-First-Out)

```
Key Idea: Evict the oldest page (loaded first)

Pros:
    ✓ Simple to implement (just a queue)
    ✓ Minimal overhead (no tracking needed)
    ✓ Fair to all pages

Cons:
    ✗ Ignores page usage (actively used pages evicted)
    ✗ Bélády's Anomaly (more frames can mean more faults)
    ✗ Poor performance vs other algorithms

When to Use:
    - Educational context (simplest algorithm)
    - When memory is abundant (anomaly unlikely)
    - Never in production systems
```

### LRU (Least Recently Used)

```
Key Idea: Evict the page not used for longest time

Pros:
    ✓ Exploits temporal locality (good in practice)
    ✓ Close to optimal performance (~80-90%)
    ✓ No anomalies (monotonically improves with frames)
    ✓ Widely used in production systems

Cons:
    ✗ More complex to implement
    ✗ Tracking overhead (update on every access)
    ✗ Can't handle access pattern changes quickly

When to Use:
    ✓ General-purpose memory management
    ✓ CPU caches (L1, L2, L3)
    ✓ Virtual memory (Linux, Windows)
    ✓ Database buffer pools
```

### LFU (Least Frequently Used)

```
Key Idea: Evict the page used least frequently

Pros:
    ✓ Good for skewed access patterns
    ✓ Protects "hot" pages (frequently used)
    ✓ No anomalies

Cons:
    ✗ Complex implementation
    ✗ Can't adapt to changing patterns
    ✗ Frequency counter grows unbounded
    ✗ Tie-breaking complications

When to Use:
    ✓ CDN content caching (videos, images popular)
    ✓ Web server caches (some pages more popular)
    ✓ Database caches (query result frequency varies)
    ✗ Not recommended for general virtual memory
```

### Optimal (Clairvoyant)

```
Key Idea: Evict the page used furthest in the future

Pros:
    ✓ Theoretical minimum faults (optimal)
    ✓ Proves bounds on all other algorithms

Cons:
    ✗ Requires knowledge of the future (impossible!)
    ✗ Only works for offline analysis
    ✗ O(m × n) time complexity per fault

When to Use:
    ✓ Benchmarking other algorithms
    ✓ Offline optimization of workloads
    ✓ Theoretical analysis
    ✗ Never in actual systems (impossible)
```

### Comparison Table

| Metric                | FIFO  | LRU         | LFU         | Optimal |
| --------------------- | ----- | ----------- | ----------- | ------- |
| **Time Complexity**   | O(1)  | O(1) amort. | O(m)        | O(m×n)  |
| **Space Complexity**  | O(m)  | O(m)        | O(m)        | O(m)    |
| **Temporal Locality** | ✗     | ✓✓✓         | ✓           | ✓✓✓     |
| **Frequency Pattern** | ✗     | ✗           | ✓✓✓         | ✓✓✓     |
| **Bélády Anomaly**    | **✓** | ✗           | ✗           | ✗       |
| **Real-World Use**    | ✗     | ✓✓✓         | ✓ (limited) | ✗       |

---

## Performance Metrics

### Page Fault Rate

$$\text{Fault Rate} = \frac{\text{Number of Page Faults}}{\text{Total References}}$$

- Lower is better
- Typical: 0.1% to 1% fault rate
- Above 5%: System "thrashing" (spending more time on faults than useful work)

### Hit Ratio

$$\text{Hit Ratio} = \frac{\text{Page Hits}}{\text{Total References}} = 1 - \text{Fault Rate}$$

- Higher is better
- Target: >99% (less than 1% faults)

### Memory Utilization

$$\text{Utilization} = \frac{\text{Number of Frames Used}}{\text{Total Frames}} \times 100\%$$

- Target: 80-90% (avoiding waste while allowing flexibility)

### Working Set Model

**Working Set** = Set of pages actively used by a process

- Grows as process starts up
- Remains relatively stable during execution
- Shrinks as process finishes
- **Key insight:** Allocating frames ≥ working set size prevents thrashing

### Example: Performance Analysis

Reference String: `[1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5]`  
Frames: 3

| Metric      | FIFO | LRU   | LFU   | Optimal |
| ----------- | ---- | ----- | ----- | ------- |
| Faults      | 9    | 8     | 8     | 7       |
| Hits        | 3    | 4     | 4     | 5       |
| Hit Ratio   | 25%  | 33.3% | 33.3% | 41.7%   |
| Fault Ratio | 75%  | 66.7% | 66.7% | 58.3%   |

**Analysis:**

- LRU achieves 8/7 = 114% of optimal (close!)
- FIFO achieves 7/9 = 78% of optimal (much worse)
- LFU matches LRU (no frequency difference in this case)

---

## Real-World Considerations

### Context Switches & TLB Flushing

When the OS switches between processes:

```
Process A running
    TLB:  [Page 1 → Frame 10, Page 2 → Frame 20, ...]

Context Switch to Process B
    TLB must be flushed (different address space!)
    TLB: [Page 1 → Frame 50, Page 2 → Frame 30, ...]
         (or tagged with process ID)

Cost: ~5-10 TLB misses until B's working set is re-cached
```

**Implication:** Minimize context switches; allow threads on same process.

### Memory Pressure & Swap

When physical memory is exhausted:

```
Requested Memory: 4 GB
Available Memory: 2 GB

OS Response:
    1. Evict least-valuable pages to disk (swap)
    2. Allocate physical frames to new request
    3. Continue (but slower)

Risk: **Thrashing**
    If eviction rate > useful work rate
    System spends >90% time swapping pages
    Throughput drops to ~5% of normal
```

**Solution:** Disable swap once it becomes problematic (OOM killer).

### Page Size Trade-offs

```
Small Page Size (4 KB)
    ✓ Less internal fragmentation
    ✓ Finer-grained control
    ✗ More page table entries
    ✗ More TLB misses

Large Page Size (2 MB, 1 GB)
    ✓ Fewer page table entries
    ✓ Better TLB coverage
    ✗ More internal fragmentation
    ✗ Less flexibility

Trend: Modern systems use **mixed sizes**
    - 4 KB pages (default)
    - 2 MB "huge pages" (for large allocations)
    - 1 GB pages (rare, HPC only)
```

### NUMA (Non-Uniform Memory Access)

On multi-socket systems:

```
Socket 1 (CPU 0-3)
    ├─ Local RAM: ~50 ns
    └─ Remote RAM: ~100 ns

Socket 2 (CPU 4-7)
    ├─ Local RAM: ~50 ns
    └─ Remote RAM: ~100 ns

Implication: OS tries to place pages on socket with accessing CPU
Strategy: **NUMA-aware page placement**
```

### Huge Pages & Transparent Huge Pages (THP)

Linux uses "transparent huge pages" (THP) for better performance:

```
Traditional: 4 KB pages
    ├─ Memory: 1 GB
    └─ Number of pages: 256,000

Huge Pages: 2 MB pages
    ├─ Memory: 1 GB
    └─ Number of pages: 512

Benefits:
    ✓ Fewer TLB entries (50× reduction)
    ✓ Less page table overhead
    ✓ Fewer page faults

Trade-off:
    ✗ More memory per page
    ✗ Less granular allocation
```

### Swap Prediction

Modern systems use **swap prediction** to proactively evict pages:

```
Prediction: "Page X won't be needed for 1 second"

Action: Evict Page X to disk now

Benefit: Pre-emptive eviction reduces reactive faults
Downside: If prediction wrong, causes unexpected fault
```

---

## Conclusion: Putting It All Together

### The Complete Picture

```
Hardware:         MMU, TLB, Page Tables, Cache
                       ↑
OS Memory Manager:  Paging, page table management, page replacement
                       ↑
Application:       Request memory, perform operations

Challenges:
    1. Minimize page faults (disk I/O is slow)
    2. Balance memory allocation across processes
    3. Prevent thrashing (too much swapping)
    4. Maintain data protection (process isolation)
    5. Support many processes simultaneously

Solution: Page Replacement Algorithms
    - LRU: Best general-purpose choice
    - LFU: Specialized for skewed patterns
    - FIFO: Educational/simple systems only
    - Optimal: Theoretical benchmark
```

### Key Takeaways

1. **Virtual Memory enables** efficient, protected multi-process systems
2. **Page faults are expensive** (~10 million× slower than RAM access)
3. **Locality principles** explain why LRU works well in practice
4. **Algorithm choice matters:** 2-5× performance difference is typical
5. **LRU is the practical winner:** Used in almost all production systems
6. **No one-size-fits-all:** Different algorithms suit different workloads

---

## Further Reading

- **Silberschatz et al.** - _Operating Systems Concepts_ (Chapter 9-10)
- **Tanenbaum** - _Modern Operating Systems_ (Chapter 3)
- **Patterson & Hennessy** - _Computer Architecture_ (Chapter 5)

---

## Quiz: Test Your Understanding

1. Why is virtual memory necessary?
2. What is the difference between a page and a frame?
3. How does LRU exploit temporal locality?
4. When can Bélády's anomaly occur?
5. Why is the optimal algorithm impractical?
6. What causes thrashing?
7. How does the TLB improve performance?

**Answers:** Refer to sections above for detailed explanations.
