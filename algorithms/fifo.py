from typing import List, Optional

def simulate_fifo(reference_string: List[int], num_frames: int) -> List[dict]:
    frames: List[Optional[int]] = [None] * num_frames
    queue: List[int] = []
    fault_count = 0
    hit_count = 0
    steps = []
    for i, page in enumerate(reference_string):
        hit = page in frames
        replaced = None
        if hit:
            hit_count += 1
        else:
            fault_count += 1
            if len(queue) < num_frames:
                empty_idx = frames.index(None)
                frames[empty_idx] = page
            else:
                oldest = queue.pop(0)
                replaced = oldest
                idx = frames.index(oldest)
                frames[idx] = page
            queue.append(page)
        steps.append({'step': i + 1, 'page': page, 'frames': list(frames), 'hit': hit, 'replaced': replaced, 'fault_count': fault_count, 'hit_count': hit_count})
    return steps