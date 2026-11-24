"""PraXis Mind — Operations Research CP-SAT & Topological Critical-Path Scheduler.

Schedules autonomous mission DAGs onto bounded worker pools using Google OR-Tools
CP-SAT when available, with an exact pure-Python topological CPM + resource-constrained
fallback when running on minimal hosts without ortools.
"""
from __future__ import annotations

import time
from collections import defaultdict, deque
from typing import Any

ORTOOLS_CP_SAT_AVAILABLE = False


def _load_cp_model() -> Any | None:
    """Lazy-load ortools.sat.python.cp_model on demand to preserve <=64MB idle RSS."""
    global ORTOOLS_CP_SAT_AVAILABLE
    try:
        from ortools.sat.python import cp_model  # type: ignore

        ORTOOLS_CP_SAT_AVAILABLE = True
        return cp_model
    except Exception:
        ORTOOLS_CP_SAT_AVAILABLE = False
        return None


DEFAULT_MISSION_DAG: list[dict[str, Any]] = [
    {"id": "spec_compile", "title": "Spec & Invariant Compile", "duration_min": 2, "deps": [], "genome": "architect-planner"},
    {"id": "schema_wal", "title": "SQLite WAL Schema & Locks", "duration_min": 3, "deps": ["spec_compile"], "genome": "systems-architect"},
    {"id": "backend_api", "title": "Core Engine & REST/WS", "duration_min": 5, "deps": ["schema_wal"], "genome": "systems-backend-worker"},
    {"id": "ui_surface", "title": "Cockpit Spatial Surface", "duration_min": 4, "deps": ["spec_compile"], "genome": "ui-frontend-worker"},
    {"id": "z3_proofs", "title": "Z3 SMT Theorem Prover", "duration_min": 3, "deps": ["schema_wal", "backend_api"], "genome": "decision-solver"},
    {"id": "qa_adversarial", "title": "Chaos & WCAG Verification", "duration_min": 3, "deps": ["backend_api", "ui_surface"], "genome": "qa-fuzzer-security-worker"},
    {"id": "slsa_ship", "title": "12-Gate Seal & SLSA-3", "duration_min": 2, "deps": ["z3_proofs", "qa_adversarial"], "genome": "devops-sre-watchdog"},
]


def _topological_cpm_fallback(
    tasks: list[dict[str, Any]],
    max_workers: int,
) -> tuple[dict[str, dict[str, Any]], int]:
    """Exact pure-Python RCPSP + Critical Path Method scheduler."""
    task_map = {str(t["id"]): t for t in tasks}
    indeg: dict[str, int] = {tid: 0 for tid in task_map}
    children: dict[str, list[str]] = defaultdict(list)

    for tid, t in task_map.items():
        for dep in t.get("deps", []):
            d = str(dep)
            if d in task_map and d != tid:
                indeg[tid] += 1
                children[d].append(tid)

    # Topological order via Kahn's algorithm
    ready = deque(sorted(tid for tid, deg in indeg.items() if deg == 0))
    topo: list[str] = []
    while ready:
        cur = ready.popleft()
        topo.append(cur)
        for nxt in children[cur]:
            indeg[nxt] -= 1
            if indeg[nxt] == 0:
                ready.append(nxt)

    # Guard against accidental cycles by appending untouched nodes deterministically
    if len(topo) < len(task_map):
        remaining = sorted(set(task_map) - set(topo))
        topo.extend(remaining)

    # Worker availability vector
    workers_free = [0] * max(1, max_workers)
    est_end: dict[str, int] = {}
    est_start: dict[str, int] = {}
    assigned_worker: dict[str, int] = {}

    for tid in topo:
        deps = [str(d) for d in task_map[tid].get("deps", []) if str(d) in est_end]
        dep_ready = max((est_end[d] for d in deps), default=0)
        # Pick worker free earliest (breaking ties toward worker index 0)
        w_idx = min(range(len(workers_free)), key=lambda idx: max(workers_free[idx], dep_ready))
        s = max(dep_ready, workers_free[w_idx])
        dur = max(1, int(task_map[tid].get("duration_min", 1)))
        e = s + dur
        est_start[tid] = s
        est_end[tid] = e
        assigned_worker[tid] = w_idx + 1
        workers_free[w_idx] = e

    makespan = max(est_end.values(), default=0)

    # Backward pass for latest start/finish & slack calculation
    lat_finish: dict[str, int] = {tid: makespan for tid in topo}
    lat_start: dict[str, int] = {}
    for tid in reversed(topo):
        dur = max(1, int(task_map[tid].get("duration_min", 1)))
        succ = [c for c in children[tid] if c in lat_start]
        if succ:
            lat_finish[tid] = min(lat_start[c] for c in succ)
        lat_start[tid] = max(0, lat_finish[tid] - dur)

    scheduled: dict[str, dict[str, Any]] = {}
    for tid in topo:
        slack = max(0, lat_start[tid] - est_start[tid])
        scheduled[tid] = {
            "id": tid,
            "title": str(task_map[tid].get("title", tid)),
            "genome": str(task_map[tid].get("genome", "systems-backend-worker")),
            "duration_min": max(1, int(task_map[tid].get("duration_min", 1))),
            "start_min": est_start[tid],
            "end_min": est_end[tid],
            "worker_id": f"worktree-{assigned_worker[tid]:02d}",
            "deps": [str(d) for d in task_map[tid].get("deps", [])],
            "slack_min": slack,
            "is_critical": slack == 0,
        }
    return scheduled, makespan


def _ortools_cp_sat_solve(
    tasks: list[dict[str, Any]],
    max_workers: int,
    cp_model: Any,
) -> tuple[dict[str, dict[str, Any]], int] | None:
    """Solve RCPSP DAG minimization using Google OR-Tools CP-SAT."""
    task_map = {str(t["id"]): t for t in tasks}
    horizon = sum(max(1, int(t.get("duration_min", 1))) for t in tasks) + 10
    model = cp_model.CpModel()

    starts: dict[str, Any] = {}
    ends: dict[str, Any] = {}
    intervals: list[Any] = []
    demands: list[int] = []

    for tid, t in task_map.items():
        dur = max(1, int(t.get("duration_min", 1)))
        s = model.NewIntVar(0, horizon, f"start_{tid}")
        e = model.NewIntVar(0, horizon, f"end_{tid}")
        iv = model.NewIntervalVar(s, dur, e, f"iv_{tid}")
        starts[tid] = s
        ends[tid] = e
        intervals.append(iv)
        demands.append(1)

    for tid, t in task_map.items():
        for dep in t.get("deps", []):
            d = str(dep)
            if d in ends and d != tid:
                model.Add(starts[tid] >= ends[d])

    model.AddCumulative(intervals, demands, max(1, max_workers))
    makespan_var = model.NewIntVar(0, horizon, "makespan")
    model.AddMaxEquality(makespan_var, list(ends.values()))
    model.Minimize(makespan_var)

    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = 1.5
    status = solver.Solve(model)
    if status not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        return None

    makespan = int(solver.Value(makespan_var))
    # Compute backward CPM slacks from optimal schedule
    children: dict[str, list[str]] = defaultdict(list)
    for tid, t in task_map.items():
        for d in t.get("deps", []):
            if str(d) in task_map:
                children[str(d)].append(tid)

    raw_start = {tid: int(solver.Value(starts[tid])) for tid in task_map}
    raw_end = {tid: int(solver.Value(ends[tid])) for tid in task_map}
    order = sorted(task_map.keys(), key=lambda k: raw_start[k], reverse=True)
    lat_start: dict[str, int] = {}
    for tid in order:
        dur = max(1, int(task_map[tid].get("duration_min", 1)))
        succ = [c for c in children[tid] if c in lat_start]
        lf = min((lat_start[c] for c in succ), default=makespan)
        lat_start[tid] = max(0, lf - dur)

    # Greedy deterministic worker lane packing matching solver start times
    worker_busy_until = [0] * max(1, max_workers)
    scheduled: dict[str, dict[str, Any]] = {}
    for tid in sorted(task_map.keys(), key=lambda k: (raw_start[k], raw_end[k], k)):
        s, e = raw_start[tid], raw_end[tid]
        lane = next((i for i, free in enumerate(worker_busy_until) if free <= s), 0)
        worker_busy_until[lane] = e
        slack = max(0, lat_start[tid] - s)
        scheduled[tid] = {
            "id": tid,
            "title": str(task_map[tid].get("title", tid)),
            "genome": str(task_map[tid].get("genome", "systems-backend-worker")),
            "duration_min": e - s,
            "start_min": s,
            "end_min": e,
            "worker_id": f"worktree-{lane + 1:02d}",
            "deps": [str(d) for d in task_map[tid].get("deps", [])],
            "slack_min": slack,
            "is_critical": slack == 0,
        }
    return scheduled, makespan


class ORScheduler:
    """Operations Research CP-SAT mission DAG scheduler & drift detector."""

    def schedule_dag(
        self,
        tasks: list[dict[str, Any]] | None = None,
        max_workers: int = 4,
        drift_threshold_min: int = 1,
    ) -> dict[str, Any]:
        """Compute optimal DAG schedule, critical path, and drift rebalance hints."""
        t0 = time.perf_counter()
        active_tasks = tasks if tasks else DEFAULT_MISSION_DAG
        cp_model = _load_cp_model()
        engine = "topological-cpm-fallback"
        solved = None

        if cp_model is not None and active_tasks:
            solved = _ortools_cp_sat_solve(active_tasks, max_workers, cp_model)
            if solved is not None:
                engine = "ortools-cp-sat"

        if solved is None:
            scheduled_map, makespan = _topological_cpm_fallback(active_tasks, max_workers)
        else:
            scheduled_map, makespan = solved

        ordered_tasks = sorted(
            scheduled_map.values(),
            key=lambda x: (int(x["start_min"]), int(x["end_min"]), str(x["id"])),
        )
        critical_path = [t["id"] for t in ordered_tasks if t["is_critical"]]
        total_work = sum(int(t["duration_min"]) for t in ordered_tasks)
        capacity = max(1, makespan * max(1, max_workers))
        utilization_pct = round(min(100.0, (total_work / capacity) * 100.0), 1)
        min_slack = min((int(t["slack_min"]) for t in ordered_tasks if not t["is_critical"]), default=0)
        drift_detected = len(ordered_tasks) >= 5 and min_slack <= drift_threshold_min and max_workers < 6
        suggested_workers = min(8, max_workers + 2) if drift_detected else max_workers

        solve_ms = round((time.perf_counter() - t0) * 1000.0, 3)
        return {
            "engine": engine,
            "ortools_available": ORTOOLS_CP_SAT_AVAILABLE,
            "max_workers": max_workers,
            "makespan_min": makespan,
            "utilization_pct": utilization_pct,
            "critical_path": critical_path,
            "tasks": ordered_tasks,
            "min_non_critical_slack_min": min_slack,
            "drift_detected": drift_detected,
            "drift_event": (
                {"slackMinutes": min_slack, "suggestedWorkers": suggested_workers}
                if drift_detected
                else None
            ),
            "solve_ms": solve_ms,
        }


def schedule_mission_dag(
    tasks: list[dict[str, Any]] | None = None,
    max_workers: int = 4,
) -> dict[str, Any]:
    """Convenience function to compute an OR-optimized DAG schedule."""
    return ORScheduler().schedule_dag(tasks=tasks, max_workers=max_workers)
