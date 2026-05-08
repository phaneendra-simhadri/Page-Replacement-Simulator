from typing import List, Optional

# Simulate the Optimal replacement algorithm.
def simulate_optimal(reference_string: List[int], num_frames: int) -> List[dict]:
    # Initialize empty frames.
    frames: List[Optional[int]] = [None] * num_frames

    # Track running totals.
    fault_count = 0
    hit_count = 0

    # Collect per-step snapshots for the UI.
    steps = []

    # Walk through the reference string with a step index.
    for i, page in enumerate(reference_string):
        # A hit occurs if the page is already in memory.
        hit = page in frames
        replaced = None

        if hit:
            # Increment hits on a hit.
            hit_count += 1
        else:
            # Increment faults on a miss.
            fault_count += 1

            # Only consider occupied frames.
            current_pages = [f for f in frames if f is not None]

            if len(current_pages) < num_frames:
                # Place the page into the first empty frame.
                empty_idx = frames.index(None)
                frames[empty_idx] = page
            else:
                # All frames are full, choose a victim via Optimal lookahead.
                future = reference_string[i + 1:]

                # Compute the next index of page p in the future list.
                def next_use(p):
                    try:
                        # Lower index means it is used sooner.
                        return future.index(p)
                    except ValueError:
                        # Not used again, so evicting it is optimal.
                        return float('inf')

                # Evict the page with the farthest next use.
                victim = max(current_pages, key=next_use)
                replaced = victim
                idx = frames.index(victim)
                frames[idx] = page

        # Record a snapshot for this step.
        steps.append({
            'step': i + 1,
            'page': page,
            'frames': list(frames),
            'hit': hit,
            'replaced': replaced,
            'fault_count': fault_count,
            'hit_count': hit_count,
        })

    # Return the full step trace for the UI.
    return steps