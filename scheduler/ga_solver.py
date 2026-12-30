import random
import math
from typing import List, Dict, Any, Tuple

class GeneticAlgorithmSolver:
    def __init__(self, 
                 volunteers: List[Dict[str, Any]], 
                 interviewers: List[Dict[str, Any]], 
                 days: int = 3, 
                 slots_per_day: int = 4, 
                 rooms: int = 4, 
                 pop_size: int = 60, 
                 max_generations: int = 500, 
                 patience: int = 80):
        
        self.volunteers = volunteers
        self.interviewers = interviewers
        self.days = days
        self.slots_per_day = slots_per_day
        self.rooms = rooms
        self.total_slots = days * slots_per_day
        self.pop_size = pop_size
        self.max_generations = max_generations
        self.patience = patience

        # Build individual interview tasks from volunteer domains
        self.tasks = []
        task_id = 1
        for v in volunteers:
            domains = v.get('domains', [])
            if isinstance(domains, str):
                domains = [d.strip() for d in domains.split(',') if d.strip()]
            for d in domains:
                self.tasks.append({
                    'id': task_id,
                    'volunteer_id': v['id'],
                    'volunteer_name': v['name'],
                    'domain': d
                })
                task_id += 1

    def _evaluate_fitness(self, chromosome: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Calculates F(x) = 1000*H + 20*P1 + 10*P2 + 5*P3 + 100*P4 + 15*P5"""
        H1, H2, H3, H4 = 0, 0, 0, 0
        slot_interviewer_map = {}
        slot_volunteer_map = {}
        slot_count_map = {}

        for gene in chromosome:
            key_k = f"{gene['slot']}_{gene['interviewer_id']}"
            slot_interviewer_map[key_k] = slot_interviewer_map.get(key_k, 0) + 1

            key_v = f"{gene['slot']}_{gene['volunteer_id']}"
            slot_volunteer_map[key_v] = slot_volunteer_map.get(key_v, 0) + 1

            slot_count_map[gene['slot']] = slot_count_map.get(gene['slot'], 0) + 1

            # Availability check (H3)
            interviewer = next((i for i in self.interviewers if i['id'] == gene['interviewer_id']), None)
            if interviewer and gene['slot'] not in interviewer.get('available_slots', []):
                H3 += 1

        # Calculate Hard Clashes
        for count in slot_interviewer_map.values():
            if count > 1: H1 += (count - 1)
            
        for count in slot_volunteer_map.values():
            if count > 1: H2 += (count - 1)
            
        for count in slot_count_map.values():
            if count > self.rooms: H4 += (count - self.rooms)

        total_H = H1 + H2 + H3 + H4

        # Calculate Workload Imbalance (P4)
        domain_loads = {}
        for interviewer in self.interviewers:
            d = interviewer['domain']
            if d not in domain_loads:
                domain_loads[d] = []
            load = sum(1 for g in chromosome if g['interviewer_id'] == interviewer['id'])
            domain_loads[d].append(load)

        P4 = 0
        for d, loads in domain_loads.items():
            if loads:
                P4 += (max(loads) - min(loads))

        # Soft penalties P1, P2, P3, P5. Days are handled separately, so the last
        # slot of one day and the first slot of the next are never "back to back".
        panelist_days = {}  # (interviewer, day) -> slots
        student_days = {}   # volunteer -> {day -> slots}
        for gene in chromosome:
            day = (gene['slot'] - 1) // self.slots_per_day
            panelist_days.setdefault((gene['interviewer_id'], day), set()).add(gene['slot'])
            student_days.setdefault(gene['volunteer_id'], {}).setdefault(day, set()).add(gene['slot'])

        # P1: each interview beyond 3 in a row for a panelist
        P1 = 0
        for slots in panelist_days.values():
            run, previous = 0, None
            for slot in sorted(slots):
                run = run + 1 if previous is not None and slot == previous + 1 else 1
                if run > 3:
                    P1 += 1
                previous = slot

        # P2: no break between a student's interviews
        # P3: more than one free slot between them
        # P5: each extra day a student has to come
        P2, P3, P5 = 0, 0, 0
        for days in student_days.values():
            P5 += len(days) - 1
            for slots in days.values():
                ordered = sorted(slots)
                for a, b in zip(ordered, ordered[1:]):
                    if b - a == 1:
                        P2 += 1
                    elif b - a > 2:
                        P3 += b - a - 2

        total_F = (1000 * total_H) + (20 * P1) + (10 * P2) + (5 * P3) + (100 * P4) + (15 * P5)
        return {'total_F': total_F, 'H': total_H, 'P1': P1, 'P2': P2, 'P3': P3, 'P4': P4, 'P5': P5}

    def solve(self) -> Dict[str, Any]:
        """Runs the Genetic Algorithm evolutionary loop."""
        if not self.tasks:
            return {'error': 'No interview tasks generated. Check volunteer domain list.'}

        # 1. Initialize Population
        population = []
        for _ in range(self.pop_size):
            chromo = []
            for task in self.tasks:
                domain_ints = [i for i in self.interviewers if i['domain'] == task['domain']]
                picked_int = random.choice(domain_ints) if domain_ints else random.choice(self.interviewers)
                chromo.append({
                    **task,
                    'slot': random.randint(1, self.total_slots),
                    'interviewer_id': picked_int['id']
                })
            population.append({'chromosome': chromo, 'fitness': self._evaluate_fitness(chromo)})

        best_ever = min(population, key=lambda x: x['fitness']['total_F'])
        stagnation = 0
        history = []

        # 2. Evolution Loop
        for gen in range(1, self.max_generations + 1):
            population.sort(key=lambda x: x['fitness']['total_F'])
            
            # Elitism: Keep Top 4
            next_pop = population[:4]

            while len(next_pop) < self.pop_size:
                # Tournament Selection (k=3)
                p1 = min(random.sample(population, 3), key=lambda x: x['fitness']['total_F'])
                p2 = min(random.sample(population, 3), key=lambda x: x['fitness']['total_F'])

                # Student-Block Crossover: each volunteer's interviews are inherited
                # together from one parent, so a clash-free personal timetable survives
                from_p1 = {v['id']: random.random() < 0.5 for v in self.volunteers}
                mixed = [a if from_p1[a['volunteer_id']] else b
                         for a, b in zip(p1['chromosome'], p2['chromosome'])]
                
                # Mutation (Student-aware slot/interviewer adjustment)
                child_chromo = []
                for gene in mixed:
                    new_gene = dict(gene)
                    if random.random() < 0.02:
                        domain_ints = [i for i in self.interviewers if i['domain'] == gene['domain']]
                        picked_int = random.choice(domain_ints) if domain_ints else None
                        new_gene['slot'] = random.randint(1, self.total_slots)
                        if picked_int:
                            new_gene['interviewer_id'] = picked_int['id']
                    child_chromo.append(new_gene)

                next_pop.append({'chromosome': child_chromo, 'fitness': self._evaluate_fitness(child_chromo)})

            population = next_pop
            current_best = min(population, key=lambda x: x['fitness']['total_F'])

            if current_best['fitness']['total_F'] < best_ever['fitness']['total_F']:
                best_ever = current_best
                stagnation = 0
            else:
                stagnation += 1

            if gen % 10 == 0 or gen == 1:
                history.append({
                    'generation': gen,
                    'best_fitness': best_ever['fitness']['total_F'],
                    'hard_clashes': best_ever['fitness']['H']
                })

            if stagnation >= self.patience:
                break

        # Enrich best chromosome with human-readable attributes
        final_schedule = []
        rooms_used = {}  # slot -> number of rooms already handed out
        for g in best_ever['chromosome']:
            # Rooms are interchangeable, so assign them in order within each slot.
            # This makes it impossible for two interviews to share a room.
            rooms_used[g['slot']] = rooms_used.get(g['slot'], 0) + 1
            room = rooms_used[g['slot']] if rooms_used[g['slot']] <= self.rooms else 'Unassigned'
            interviewer = next((i for i in self.interviewers if i['id'] == g['interviewer_id']), None)
            day = math.ceil(g['slot'] / self.slots_per_day)
            slot_in_day = ((g['slot'] - 1) % self.slots_per_day) + 1
            
            final_schedule.append({
                'task_id': g['id'],
                'volunteer_id': g['volunteer_id'],
                'volunteer_name': g['volunteer_name'],
                'domain': g['domain'],
                'interviewer_id': g['interviewer_id'],
                'interviewer_name': interviewer['name'] if interviewer else 'Unassigned',
                'slot': g['slot'],
                'day': day,
                'slot_in_day': slot_in_day,
                'time_str': f"{9 + slot_in_day}:00 - {10 + slot_in_day}:00",
                'room': room
            })

        return {
            'schedule': final_schedule,
            'fitness': best_ever['fitness'],
            'history': history,
            'total_generations': gen
        }