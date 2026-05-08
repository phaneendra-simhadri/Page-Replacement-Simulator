from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, validator
from typing import List, Optional
import logging
from algorithms import simulate_fifo, simulate_lru, simulate_lfu, simulate_optimal, ALGORITHMS
import uvicorn
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)
app = FastAPI(title='Page Replacement Algorithm Visualizer', description="Interactive visualizer for FIFO, LRU, LFU, and Optimal page replacement algorithms. Provides step-by-step simulation, algorithm comparison, and automatic detection of Bélády's anomaly.", version='1.0.0', docs_url='/docs', redoc_url='/redoc', openapi_url='/openapi.json')
app.add_middleware(CORSMiddleware, allow_origins=['*'], allow_methods=['*'], allow_headers=['*'])
logger.info('Page Replacement Algorithm Visualizer API initialized')

class SimulateRequest(BaseModel):
    reference_string: List[int] = Field(..., example=[1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5], description='Sequence of page numbers being referenced', min_items=1, max_items=10000)
    num_frames: int = Field(..., ge=1, le=20, example=3, description='Number of physical memory frames (1-20)')
    algorithm: str = Field(..., example='LRU', description='Page replacement algorithm: FIFO, LRU, LFU_AGING, LFU_NO_AGING, or OPTIMAL')

    @validator('reference_string')
    def validate_reference_string(cls, v):
        if not all((isinstance(x, int) and x > 0 for x in v)):
            raise ValueError('All page numbers must be positive integers')
        return v

    @validator('algorithm')
    def validate_algorithm(cls, v):
        valid_algorithms = list(ALGORITHMS.keys())
        if v.upper() not in valid_algorithms:
            raise ValueError(f'Algorithm must be one of: {', '.join(valid_algorithms)}')
        return v.upper()

class Step(BaseModel):
    step: int = Field(..., description='1-based step number')
    page: int = Field(..., description='Page number being referenced at this step')
    frames: List[Optional[int]] = Field(..., description='Current frame contents (None = empty)')
    hit: bool = Field(..., description='True if page was in memory (hit), False if fault')
    replaced: Optional[int] = Field(None, description='Page that was evicted (None if no eviction)')
    fault_count: int = Field(..., description='Cumulative page fault count')
    hit_count: int = Field(..., description='Cumulative page hit count')
    freq_map: Optional[dict] = Field(None, description='LFU: page→frequency snapshot for pages in frames')
    aged: Optional[bool] = Field(None, description='LFU: True if aging decay occurred before this step')

class SimulationResult(BaseModel):
    algorithm: str = Field(..., description='Algorithm used (FIFO, LRU, LFU_AGING, LFU_NO_AGING, or OPTIMAL)')
    reference_string: List[int] = Field(..., description='Input reference string')
    num_frames: int = Field(..., description='Number of frames used')
    steps: List[Step] = Field(..., description='Step-by-step simulation trace')
    total_faults: int = Field(..., description='Total page faults')
    total_hits: int = Field(..., description='Total page hits')
    hit_ratio: float = Field(..., description='Hit ratio as decimal (0.0-1.0)')
    fault_ratio: float = Field(..., description='Fault ratio as decimal (0.0-1.0)')

class CompareResult(BaseModel):
    results: List[SimulationResult] = Field(..., description='Results for each algorithm')
    beladys_anomaly_detected: bool = Field(..., description="Was Bélády's anomaly detected?")
    insights: List[str] = Field(..., description='Human-readable performance analysis')

def build_result(algorithm: str, reference_string: List[int], num_frames: int) -> dict:
    try:
        algo_func = ALGORITHMS[algorithm]
        steps = algo_func(reference_string, num_frames)
        total = len(reference_string)
        last_step = steps[-1] if steps else {}
        total_faults = last_step.get('fault_count', 0)
        total_hits   = last_step.get('hit_count', 0)
        hit_ratio    = round(total_hits  / total, 4) if total > 0 else 0.0
        fault_ratio  = round(total_faults / total, 4) if total > 0 else 0.0
        logger.info(f'Algorithm {algorithm} executed: {total_faults} faults, {total_hits} hits, {hit_ratio * 100:.1f}% hit ratio')
        # Return a plain dict — avoids Pydantic v2 stripping Optional fields (freq_map, aged)
        return {
            'algorithm':        algorithm,
            'reference_string': reference_string,
            'num_frames':       num_frames,
            'steps':            steps,          # raw dicts with freq_map & aged intact
            'total_faults':     total_faults,
            'total_hits':       total_hits,
            'hit_ratio':        hit_ratio,
            'fault_ratio':      fault_ratio,
        }
    except Exception as e:
        logger.error(f'Error executing algorithm {algorithm}: {str(e)}')
        raise

def detect_beladys_anomaly(reference_string: List[int]) -> bool:
    try:
        logger.info("Detecting Bélády's anomaly...")
        prev_faults = None
        for f in range(1, 9):
            steps = simulate_fifo(reference_string, f)
            last_step = steps[-1] if steps else None
            if last_step is None:
                faults = 0
            elif isinstance(last_step, dict):
                faults = last_step.get('fault_count', 0)
            else:
                faults = last_step.fault_count if hasattr(last_step, 'fault_count') else 0
            logger.debug(f'FIFO with {f} frames: {faults} faults')
            if prev_faults is not None and faults > prev_faults:
                logger.info(f"Bélády's anomaly detected: faults increased from {prev_faults} to {faults}")
                return True
            prev_faults = faults
        logger.info("No Bélády's anomaly detected")
        return False
    except Exception as e:
        logger.error(f"Error detecting Bélády's anomaly: {str(e)}")
        return False

def generate_insights(results: List[SimulationResult]) -> List[str]:
    try:
        logger.info('Generating insights from results...')
        insights = []
        sorted_by_faults = sorted(results, key=lambda r: r.total_faults)
        best = sorted_by_faults[0]
        worst = sorted_by_faults[-1]
        insights.append(f'{best.algorithm} performed best with {best.total_faults} page faults ({best.hit_ratio * 100:.1f}% hit ratio).')
        insights.append(f'{worst.algorithm} had the most faults: {worst.total_faults} ({worst.fault_ratio * 100:.1f}% fault ratio).')
        optimal = next((r for r in results if r.algorithm == 'OPTIMAL'), None)
        lru = next((r for r in results if r.algorithm == 'LRU'), None)
        if optimal and lru:
            gap = lru.total_faults - optimal.total_faults
            if gap == 0:
                insights.append('LRU achieved optimal performance on this reference string!')
            else:
                efficiency = (1 - gap / optimal.total_faults) * 100 if optimal.total_faults > 0 else 0
                insights.append(f'LRU is {gap} fault(s) away from optimal ({efficiency:.1f}% efficiency).')
        fifo = next((r for r in results if r.algorithm == 'FIFO'), None)
        if optimal and fifo:
            gap = fifo.total_faults - optimal.total_faults
            insights.append(f'FIFO uses {gap} more fault(s) than Optimal — showing the cost of ignoring recency/frequency information.')
        logger.info(f'Generated {len(insights)} insights')
        return insights
    except Exception as e:
        logger.error(f'Error generating insights: {str(e)}')
        return ['Unable to generate insights due to an error.']

def generate_insights_from_dicts(results: list) -> List[str]:
    """Same as generate_insights but works with plain dicts returned by build_result."""
    try:
        logger.info('Generating insights from result dicts...')
        insights = []
        sorted_by_faults = sorted(results, key=lambda r: r['total_faults'])
        best  = sorted_by_faults[0]
        worst = sorted_by_faults[-1]
        insights.append(f'{best["algorithm"]} performed best with {best["total_faults"]} page faults ({best["hit_ratio"] * 100:.1f}% hit ratio).')
        insights.append(f'{worst["algorithm"]} had the most faults: {worst["total_faults"]} ({worst["fault_ratio"] * 100:.1f}% fault ratio).')
        optimal = next((r for r in results if r['algorithm'] == 'OPTIMAL'), None)
        lru     = next((r for r in results if r['algorithm'] == 'LRU'), None)
        if optimal and lru:
            gap = lru['total_faults'] - optimal['total_faults']
            if gap == 0:
                insights.append('LRU achieved optimal performance on this reference string!')
            else:
                efficiency = (1 - gap / optimal['total_faults']) * 100 if optimal['total_faults'] > 0 else 0
                insights.append(f'LRU is {gap} fault(s) away from optimal ({efficiency:.1f}% efficiency).')
        fifo = next((r for r in results if r['algorithm'] == 'FIFO'), None)
        if optimal and fifo:
            gap = fifo['total_faults'] - optimal['total_faults']
            insights.append(f'FIFO uses {gap} more fault(s) than Optimal — showing the cost of ignoring recency/frequency information.')
        logger.info(f'Generated {len(insights)} insights')
        return insights
    except Exception as e:
        logger.error(f'Error generating insights from dicts: {str(e)}')
        return ['Unable to generate insights due to an error.']



@app.get('/', tags=['Health Check'])
def root():
    logger.debug('Health check request')
    return {'message': 'Page Replacement Algorithm Visualizer API', 'version': '1.0.0', 'status': 'running', 'endpoints': {'docs': '/docs', 'simulate': '/simulate', 'compare': '/compare'}}

@app.post('/simulate', tags=['Simulation'])
def simulate(request: SimulateRequest):
    try:
        logger.info(f'Simulate request: algorithm={request.algorithm}, frames={request.num_frames}, string_length={len(request.reference_string)}')
        algo = request.algorithm.upper()
        if algo not in ALGORITHMS:
            logger.warning(f'Invalid algorithm requested: {algo}')
            raise HTTPException(status_code=400, detail={'error': 'Invalid algorithm', 'provided': algo, 'valid_options': list(ALGORITHMS.keys())})
        result = build_result(algo, request.reference_string, request.num_frames)
        logger.info(f'Simulation completed successfully')
        return result
    except ValueError as e:
        logger.error(f'Validation error: {str(e)}')
        raise HTTPException(status_code=422, detail=str(e))
    except Exception as e:
        logger.error(f'Unexpected error in simulate: {str(e)}')
        raise HTTPException(status_code=500, detail='Internal server error during simulation')

@app.post('/compare', tags=['Comparison'])
def compare(request: SimulateRequest):
    try:
        logger.info(f'Compare request: frames={request.num_frames}, string_length={len(request.reference_string)}')
        results = []
        for algo_name in ALGORITHMS.keys():
            logger.debug(f'Running comparison for {algo_name}')
            result = build_result(algo_name, request.reference_string, request.num_frames)
            results.append(result)
        anomaly = detect_beladys_anomaly(request.reference_string)
        insights = generate_insights_from_dicts(results)
        logger.info(f'Comparison completed: anomaly={anomaly}')
        return {'results': results, 'beladys_anomaly_detected': anomaly, 'insights': insights}
    except ValueError as e:
        logger.error(f'Validation error: {str(e)}')
        raise HTTPException(status_code=422, detail=str(e))
    except Exception as e:
        logger.error(f'Unexpected error in compare: {str(e)}')
        raise HTTPException(status_code=500, detail='Internal server error during comparison')
if __name__ == '__main__':
    logger.info('Starting Page Replacement Algorithm Visualizer')
    logger.info('API Documentation: http://localhost:8000/docs')
    uvicorn.run('main:app', host='0.0.0.0', port=8000, reload=True)