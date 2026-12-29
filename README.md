# Audit Review Capacity Planner

AI-assisted independent synthetic technical demonstration. An audit queue with specialist reviewers, time windows and independence restrictions cannot be scheduled solely by descending case priority. Compare a simple priority-first heuristic with a globally optimized assignment and inspect scheduled and unscheduled cases.

## Run
Python 3.12; dependencies installed once, offline runtime, no API keys.

```sh
python -m venv .venv
# Activate the environment for your OS.
pip install -r requirements.txt
python -m unittest -v
python planner.py > benchmark.json
uvicorn app:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000. Change the synthetic case count, seed, slots per reviewer and reviewer absence on days 3–5. Compare two strategies, inspect workload and specialty coverage, review unassigned cases, and export the entire selected plan.

## Architecture and formulation

```
Deterministic synthetic case generator -> explicit unit slots and eligibility
 -> priority-first greedy / exact linear assignment with unmatched dummy columns
 -> constraint-checked schedule metrics -> FastAPI JSON & CSV -> responsive planning UI
```

144 independently generated fictional cases per benchmark: four specialty labels, release day, deadline (within a five-day horizon), integer value 5–100, and possibly an excluded reviewer because of prior involvement. Six fictional reviewers with different skill sets. Each case takes one slot; each slot hosts at most one case. Eligibility requires specialty, independence and day within release/deadline. No actual staff or client records.

Greedy sorts descending value, then deadline and ID, and picks the earliest eligible slot, breaking ties by number of specialties and slot ID. Optimizer constructs N case rows and M physical plus N zero-cost dummy columns. Eligible edge cost = -value × (5N + 1) + day; prohibited edge cost = 1e9. Because total daily penalty cannot exceed 5N, minimizing total cost first maximizes captured value and then minimizes sum of assigned days. Every case can go unmatched via a dummy; invalid edges cannot be preferable. This is exact for the stated unit-slot assignment, not continuous or multi-shift scheduling. No artificial overbooking, deadline extension or bypass of exclusions.

## Reproducible benchmark

Seed 271, 144 cases, total fictional value 7,272:

| Scenario | Capacity | Greedy scheduled / value | Optimized scheduled / value |
|---|---:|---:|---:|
| Baseline |90|81 / 5,455|90 / 6,129|
| A3 absent days 3–5 |81|77 / 5,233|81 / 5,731|
| Two slots/day |60|60 / 4,403|60 / 4,706|

Across 24 independent fictional queues per scenario (seeds 1700–1723), mean captured value baseline: 5,665.25 vs 6,323.08 (11.61% higher); average wait .75 vs 1.02 days. Absence: 5,431.42 vs 5,919.54; tight capacity: 4,467.50 vs 4,798.13. Optimizer matched or exceeded greedy value in all 72 paired evaluations, consistent with the objective. More value does not automatically mean more cases or shorter waits. Workload, unscheduled reason summaries, specialty coverage and all replicated metrics are in benchmark.json.

## API

```sh
curl 'http://127.0.0.1:8000/api/plan?seed=271&n=144&capacity=3&absence=A3'
curl 'http://127.0.0.1:8000/api/plan.csv?capacity=2&method=optimal' -o plan.csv
```

Validation restricts bounds and analyst names. CSV includes all case IDs, values, restrictions, assignments and unassigned reasons. The reason hierarchy first tests time window, then skill and independence, then competing demand. It is not a counterfactual guarantee or proof a particular case deserved selection.

## Limitations and production-readiness

Intentionally simple discrete synthetic workload and known value scores. Real audits require variable duration, dependency/precedence, mandatory control coverage, uncertain costs, explicit urgency and fairness policies, leave/calendar integrations, review and override, access restrictions and independent policy approval. Captured value is a simulated priority weight, not money or demonstrated audit benefit. Do not use this tool as a staffing or disciplinary decision engine. No real automated actions or case findings. Unit and API tests, static assets and JavaScript syntax checked; live browser interactions not verified. Dependencies have their own terms.

Public technical demonstration; no license or commercial reuse grant supplied.
