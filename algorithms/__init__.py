from .fifo import simulate_fifo
from .lru import simulate_lru
from .lfu import simulate_lfu
from .optimal import simulate_optimal

ALGORITHMS = {
    'FIFO': simulate_fifo,
    'LRU': simulate_lru,
    'LFU_AGING': lambda ref, frames: simulate_lfu(ref, frames, aging_interval=3),
    'LFU_NO_AGING': lambda ref, frames: simulate_lfu(ref, frames, aging_interval=0),
    'OPTIMAL': simulate_optimal
}
__all__ = ['simulate_fifo', 'simulate_lru', 'simulate_lfu', 'simulate_optimal', 'ALGORITHMS']