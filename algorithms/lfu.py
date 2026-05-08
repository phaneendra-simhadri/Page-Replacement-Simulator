from typing import List, Optional


def simulate_lfu(reference_string: List[int], num_frames: int, aging_interval: int = 3) -> List[dict]:
    """
    LFU with Aging page replacement algorithm.

    Core logic  (mirrors lfu_with_aging reference implementation):
    ─────────────────────────────────────────────────────────────
    • frames  : list of pages currently in memory (insertion order).
    • freq    : dict  page → access-frequency counter.
    • time    : dict  page → timestamp of last access (for LRU tie-break).
    • t       : global monotonic clock, incremented at the START of every step
                BEFORE any aging/hit/fault logic runs.

    Aging
    ─────
    Every `aging_interval` steps (when i > 0 and i % aging_interval == 0),
    ALL pages currently in frames have their frequency HALVED (floor division),
    with a minimum of 1.  This prevents frequently-used-but-stale pages from
    blocking eviction forever.

    Hit  (page already in frames)
    ──────────────────────────────
        freq[page] += 1
        time[page]  = t          ← refresh last-access stamp

    Fault  (page not in frames)
    ─────────────────────────────
        Case A – empty slot exists:
            append page; freq[page] = 1; time[page] = t

        Case B – frames full:
            Step 1 → min_freq = min frequency among in-frame pages
            Step 2 → candidates = all pages whose freq == min_freq
            Step 3 → victim = candidate with the SMALLEST time  (LRU tie-break)
            Evict victim; load page with freq=1, time=t

    Verified against reference implementation with:
        pages = [2, 3, 2, 1, 5, 2, 4, 5], capacity = 3, aging_interval = 3

    Expected per-step output:
        Step 1 : page=2  frames=[2]       Fault  freq={2:1}
        Step 2 : page=3  frames=[2,3]     Fault  freq={2:1, 3:1}
        Step 3 : page=2  frames=[2,3]     Hit    freq={2:2, 3:1}
        Step 4 : page=1  frames=[2,3,1]   Fault  AGED→{2:1,3:1}  freq={2:1,3:1,1:1}
        Step 5 : page=5  frames=[2,1,5]   Fault  evict=3          freq={2:1,1:1,5:1}
        Step 6 : page=2  frames=[2,1,5]   Hit    freq={2:2,1:1,5:1}
        Step 7 : page=4  frames=[2,5,4]   Fault  AGED→{2:1,1:1,5:1} evict=1
        Step 8 : page=5  frames=[2,5,4]   Hit    freq={2:1,5:2,4:1}
        Faults=5  Hits=3  HitRatio=0.375
    """

    frames: list = []    # pages currently in memory
    freq:   dict = {}    # page → frequency
    time:   dict = {}    # page → last-access timestamp (for LRU tie-break)

    fault_count = 0
    hit_count   = 0
    t           = 0      # global time counter

    steps = []

    for i, page in enumerate(reference_string):

        # ── 1. Advance clock ──────────────────────────────────────────────────
        t += 1

        # ── 2. Aging: halve all in-frame frequencies every aging_interval steps
        aged = aging_interval > 0 and i > 0 and i % aging_interval == 0
        if aged:
            for p in frames:
                freq[p] = max(1, freq[p] // 2)

        # ── 3a. HIT: page is already in frames ───────────────────────────────
        if page in frames:
            hit_count     += 1
            freq[page]    += 1       # increment frequency
            time[page]     = t       # refresh last-access stamp
            hit            = True
            replaced       = None

        # ── 3b. FAULT: page is NOT in frames ─────────────────────────────────
        else:
            fault_count += 1
            hit          = False

            if len(frames) < num_frames:
                # ── Case A: empty slot available ──────────────────────────────
                frames.append(page)
                freq[page] = 1
                time[page] = t
                replaced   = None

            else:
                # ── Case B: frames are full — must evict ─────────────────────

                # Step 1: minimum frequency among current frames
                min_freq = min(freq[p] for p in frames)

                # Step 2: all pages tied at that minimum
                candidates = [p for p in frames if freq[p] == min_freq]

                # Step 3: LRU tie-break → evict the one accessed LEAST recently
                victim = min(candidates, key=lambda x: time[x])

                # Evict victim, load new page
                frames.remove(victim)
                del freq[victim]
                del time[victim]

                frames.append(page)
                freq[page] = 1
                time[page] = t
                replaced   = victim

        # ── 4. Build snapshot for this step ──────────────────────────────────
        # Pad with None so every step has the same frame-count width in the UI
        frame_snapshot = frames[:] + [None] * (num_frames - len(frames))

        # freq_map: str(page) → frequency for every page in frames.
        # Keys are strings so JSON round-trip is exact (JSON keys are always strings).
        # JS lookup: freqMap[String(f)] matches perfectly.
        freq_map = {str(p): freq[p] for p in frames}

        steps.append({
            'step':        i + 1,
            'page':        page,
            'frames':      frame_snapshot,
            'hit':         hit,
            'replaced':    replaced,
            'fault_count': fault_count,
            'hit_count':   hit_count,
            'freq_map':    freq_map,   # shown as amber badges in the table
            'aged':        aged,       # highlights the row with ⚡ Aged tag
        })

    return steps