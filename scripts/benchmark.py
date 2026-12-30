"""Compare a first-free heuristic with the GA on the demo dataset.

Run from anywhere: python scripts/benchmark.py
"""
import random
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app import app
from scheduler.ga_solver import GeneticAlgorithmSolver

DAYS, SLOTS_PER_DAY, ROOMS, RUNS = 3, 6, 4, 30


def first_free(solver):
    """Put each interview in the first slot and panelist that are free."""
    chromosome, per_slot, busy_panelist, busy_student = [], {}, set(), set()
    for task in solver.tasks:
        panel = [i for i in solver.interviewers if i['domain'] == task['domain']]
        options = (
            (slot, i['id'])
            for slot in range(1, solver.total_slots + 1)
            for i in panel
            if per_slot.get(slot, 0) < solver.rooms
            and slot in i['available_slots']
            and (i['id'], slot) not in busy_panelist
            and (task['volunteer_id'], slot) not in busy_student
        )
        # If nothing is free, force it into slot 1 so it is counted as a clash
        slot, panelist = next(options, (1, panel[0]['id'] if panel else None))
        per_slot[slot] = per_slot.get(slot, 0) + 1
        busy_panelist.add((panelist, slot))
        busy_student.add((task['volunteer_id'], slot))
        chromosome.append({**task, 'slot': slot, 'interviewer_id': panelist})
    return chromosome


def main():
    data = app.test_client().get('/api/sample-data').get_json()
    solver = GeneticAlgorithmSolver(data['volunteers'], data['interviewers'],
                                    DAYS, SLOTS_PER_DAY, ROOMS, 60, 300, 80)
    baseline = solver._evaluate_fitness(first_free(solver))

    runs = []
    for seed in range(RUNS):
        random.seed(seed)
        runs.append(solver.solve()['fitness'])

    print(f"{'':8}{'first-free':>12}{'GA (mean)':>12}")
    for key in ('H', 'P1', 'P2', 'P3', 'P4', 'P5', 'total_F'):
        mean = statistics.mean(r[key] for r in runs)
        print(f"{key:8}{baseline[key]:>12}{mean:>12.1f}")

    reduction = 100 * (1 - statistics.mean(r['total_F'] for r in runs) / baseline['total_F'])
    print(f"\nTotal penalty reduction: {reduction:.1f}%")
    print(f"Runs with zero hard clashes: {sum(r['H'] == 0 for r in runs)}/{RUNS}")


if __name__ == '__main__':
    main()
