from typing import List, Optional
from collections import OrderedDict

def simulate_lru(reference_string: List[int], num_frames: int) -> List[dict]:
    frames: List[Optional[int]] = [None] * num_frames
    recency: OrderedDict = OrderedDict()
    fault_count = 0
    hit_count = 0
    steps = []
    for i, page in enumerate(reference_string):
        hit = page in recency
        replaced = None
        if hit:
            hit_count += 1
            recency.move_to_end(page)
        else:
            fault_count += 1
            if len(recency) < num_frames:
                empty_idx = frames.index(None)
                frames[empty_idx] = page
            else:
                lru_page, _ = recency.popitem(last=False)
                replaced = lru_page
                idx = frames.index(lru_page)
                frames[idx] = page
            recency[page] = None
        steps.append({'step': i + 1, 'page': page, 'frames': list(frames), 'hit': hit, 'replaced': replaced, 'fault_count': fault_count, 'hit_count': hit_count})
    return steps