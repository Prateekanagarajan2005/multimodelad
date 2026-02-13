"""week3_load_test.py
Concurrent load test: Submit 5 image generation requests in parallel
and monitor server responsiveness and latency.

Usage:
    python week3_load_test.py

Requires:
    - FastAPI server running on http://127.0.0.1:8000
    - Celery worker running (with --pool=solo or Redis/multi-worker)
"""
import requests
import concurrent.futures
import time
import json
from typing import Dict, List, Tuple

API_URL = 'http://127.0.0.1:8000'
CONCURRENT_REQUESTS = 5
POLLING_INTERVAL = 1  # second
MAX_WAIT_TIME = 60  # seconds


def submit_job(req_num: int, brief: str) -> Tuple[int, str, float]:
    """Submit a single job and return (req_num, job_id, submit_time_ms)"""
    start = time.time()
    try:
        resp = requests.post(
            f'{API_URL}/generate',
            json={'brief': brief, 'persona': 'Professional', 'platform': 'instagram'},
            timeout=5
        )
        elapsed = (time.time() - start) * 1000
        
        if resp.status_code == 200:
            data = resp.json()
            job_id = data.get('job_id')
            print(f"[REQ {req_num}] Job submitted: {job_id[:8]}... ({elapsed:.1f}ms)")
            return req_num, job_id, elapsed
        else:
            print(f"[REQ {req_num}] Error {resp.status_code}: {resp.text}")
            return req_num, None, elapsed
    except Exception as e:
        elapsed = (time.time() - start) * 1000
        print(f"[REQ {req_num}] Exception: {e}")
        return req_num, None, elapsed


def poll_job(job_id: str, req_num: int) -> Dict:
    """Poll job status until completion or timeout"""
    start = time.time()
    while time.time() - start < MAX_WAIT_TIME:
        try:
            resp = requests.get(f'{API_URL}/jobs/{job_id}', timeout=5)
            if resp.status_code == 200:
                data = resp.json()
                status = data.get('status')
                elapsed = (time.time() - start) * 1000
                
                if status in ['completed', 'failed']:
                    print(f"[POLL {req_num}] {status.upper()} in {elapsed:.1f}ms")
                    return {'job_id': job_id, 'status': status, 'elapsed_ms': elapsed, 'data': data}
        except Exception as e:
            print(f"[POLL {req_num}] Poll error: {e}")
        
        time.sleep(POLLING_INTERVAL)
    
    # Timeout
    elapsed = (time.time() - start) * 1000
    print(f"[POLL {req_num}] TIMEOUT after {elapsed:.1f}ms")
    return {'job_id': job_id, 'status': 'timeout', 'elapsed_ms': elapsed}


def run_load_test():
    """Submit N concurrent requests and track responsiveness"""
    briefs = [
        "A sleek modern laptop on a minimalist desk",
        "A cup of specialty coffee with latte art",
        "A minimalist plant pot with green succulent",
        "A luxury watch on marble background",
        "A wireless headphone with modern design",
    ]
    
    print(f"=== WEEK 3 LOAD TEST: {CONCURRENT_REQUESTS} Concurrent Image Requests ===\n")
    
    # Phase 1: Submit all jobs concurrently
    print(f"Phase 1: Submitting {CONCURRENT_REQUESTS} requests...")
    job_ids = {}
    submit_times = []
    
    with concurrent.futures.ThreadPoolExecutor(max_workers=CONCURRENT_REQUESTS) as executor:
        futures = [executor.submit(submit_job, i, briefs[i]) for i in range(CONCURRENT_REQUESTS)]
        for future in concurrent.futures.as_completed(futures):
            req_num, job_id, elapsed = future.result()
            if job_id:
                job_ids[req_num] = job_id
                submit_times.append(elapsed)
    
    print(f"\nPhase 1 Results:")
    print(f"- Successfully submitted: {len(job_ids)}/{CONCURRENT_REQUESTS}")
    print(f"- Avg submit time: {sum(submit_times) / len(submit_times):.1f}ms")
    print(f"- Min: {min(submit_times):.1f}ms, Max: {max(submit_times):.1f}ms\n")
    
    # Phase 2: Poll all jobs concurrently
    print(f"Phase 2: Polling for completion...")
    poll_results = {}
    poll_times = []
    
    with concurrent.futures.ThreadPoolExecutor(max_workers=CONCURRENT_REQUESTS) as executor:
        futures = [executor.submit(poll_job, jid, req_num) for req_num, jid in job_ids.items()]
        for future in concurrent.futures.as_completed(futures):
            result = future.result()
            poll_results[result['job_id']] = result
            poll_times.append(result['elapsed_ms'])
    
    print(f"\nPhase 2 Results:")
    completed = sum(1 for r in poll_results.values() if r['status'] == 'completed')
    failed = sum(1 for r in poll_results.values() if r['status'] == 'failed')
    timed_out = sum(1 for r in poll_results.values() if r['status'] == 'timeout')
    
    print(f"- Completed: {completed}")
    print(f"- Failed: {failed}")
    print(f"- Timed out: {timed_out}")
    print(f"- Avg poll time: {sum(poll_times) / len(poll_times):.1f}ms")
    print(f"- Min: {min(poll_times):.1f}ms, Max: {max(poll_times):.1f}ms\n")
    
    # Summary
    print("=== RESPONSIVENESS CHECK ===")
    all_completed_quickly = all(r['elapsed_ms'] < 60000 for r in poll_results.values())
    no_timeouts = timed_out == 0
    
    if all_completed_quickly and no_timeouts and completed == CONCURRENT_REQUESTS:
        print("✓ PASS: Server remained responsive, all jobs completed quickly.")
    else:
        if timed_out > 0:
            print(f"✗ FAIL: {timed_out} job(s) timed out — server may be hanging.")
        if failed > 0:
            print(f"✗ FAIL: {failed} job(s) failed — check worker logs.")
        if completed < CONCURRENT_REQUESTS:
            print(f"✗ PARTIAL: Only {completed}/{CONCURRENT_REQUESTS} completed.")
    
    print("\nTest complete. Check assets folder for generated files.")


if __name__ == '__main__':
    run_load_test()
