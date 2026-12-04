import copy
import random
from collections import Counter, defaultdict, deque
from itertools import product


GRADES = ('6th', '7th', '8th')
SUBJECT_UNITS = {
    'Math': 4, 'Literature': 4, 'Counseling': 1, 'Sciences': 3,
    'Arabic': 2, 'Religious': 1, 'English': 2, 'Social-studies': 2,
    'Business&Technology': 1,
}


class Timetable:
    def __init__(self, schedule, time_slots, days):
        self.schedule = schedule
        self.time_slots = time_slots
        self.days = days
        self.assignment = {grade: [] for grade in GRADES}
        self.available_slots = {grade: list(product(days, time_slots)) for grade in GRADES}

    def assign_timeslot(self, teacher_info, grade):
        for day, time_slot in self.available_slots[grade]:
            valid, _ = self.is_valid_assignment(teacher_info, day, time_slot, grade)
            if valid:
                self.assignment[grade].append({
                    'teacher': teacher_info['teacher'],
                    'subject': teacher_info['subject'],
                    'day': day,
                    'time_slot': time_slot,
                })
                self.available_slots[grade].remove((day, time_slot))
                return True
        return False

    def is_valid_assignment(self, teacher_info, day, time_slot, grade):
        if day not in self.days or time_slot not in self.time_slots:
            return False, "Unknown day or time slot."
        for other_grade, assignments in self.assignment.items():
            for lesson in assignments:
                if (lesson['day'], lesson['time_slot']) != (day, time_slot):
                    continue
                if other_grade == grade:
                    return False, f"{grade} already has a class at {day} - {time_slot}."
                if lesson['teacher'] == teacher_info['teacher']:
                    return False, f"{lesson['teacher']} already teaches {other_grade} then."
        return True, None


def allocate_teachers(schedule, slot_count):
    """Allocate weekly lessons using an integral flow from subjects to teachers."""
    capacities = Counter()
    for entry in schedule:
        units = entry['work_load']
        if not isinstance(units, int) or units < 0:
            raise ValueError("Teacher workloads must be nonnegative integers.")
        if entry['subject'] in SUBJECT_UNITS:
            capacities[entry['subject'], entry['teacher']] += units

    source, sink = object(), object()
    residual = defaultdict(dict)

    def edge(start, end, capacity):
        residual[start][end] = capacity
        residual[end][start] = 0

    for subject, units in SUBJECT_UNITS.items():
        edge(source, ('subject', subject), units * len(GRADES))

    teacher_capacity = Counter()
    for (subject, teacher), capacity in capacities.items():
        edge(('subject', subject), ('teacher', teacher), capacity)
        teacher_capacity[teacher] += capacity
    for teacher, capacity in teacher_capacity.items():
        edge(('teacher', teacher), sink, min(capacity, slot_count))

    while True:
        parent = {source: None}
        queue = deque([source])
        while queue and sink not in parent:
            start = queue.popleft()
            for end, capacity in residual[start].items():
                if capacity > 0 and end not in parent:
                    parent[end] = start
                    queue.append(end)
        if sink not in parent:
            break

        end = sink
        while end != source:
            start = parent[end]
            residual[start][end] -= 1
            residual[end][start] += 1
            end = start

    shortages = {
        node[1]: remaining for node, remaining in residual[source].items() if remaining
    }
    if shortages:
        details = ', '.join(f"{subject}: {units}" for subject, units in shortages.items())
        raise ValueError(f"Insufficient teacher capacity for weekly lessons ({details}).")

    teachers_by_subject = defaultdict(list)
    for subject, teacher in capacities:
        assigned = residual['teacher', teacher]['subject', subject]
        teachers_by_subject[subject].extend([teacher] * assigned)
    return teachers_by_subject


def generate_timetable(schedule, time_slots, days):
    timetable = Timetable(schedule, time_slots, days)
    slots = list(product(days, time_slots))
    if len(set(slots)) != len(slots):
        raise ValueError("Days and time slots must be unique.")
    if len(slots) < sum(SUBJECT_UNITS.values()):
        raise ValueError("There are too few time slots for the required lessons per grade.")

    teachers_by_subject = allocate_teachers(schedule, len(slots))
    lessons = defaultdict(list)
    teacher_index = {}
    for subject, units in SUBJECT_UNITS.items():
        teachers = teachers_by_subject[subject]
        for grade_index in range(len(GRADES)):
            for teacher in teachers[grade_index * units:(grade_index + 1) * units]:
                index = teacher_index.setdefault(teacher, len(teacher_index))
                lessons[grade_index, index].append((teacher, subject))

    # Each edge connects a grade to a teacher. A matching can run in one slot.
    # Pad the graph to equal degrees so removing a matching leaves another
    # regular graph, until every real lesson has been scheduled.
    size = max(len(GRADES), len(teacher_index))
    edges = [Counter() for _ in range(size)]
    teacher_degrees = Counter()
    for (grade, teacher), entries in lessons.items():
        edges[grade][teacher] = len(entries)
        teacher_degrees[teacher] += len(entries)

    grade_gaps = [
        grade for grade in range(size)
        for _ in range(len(slots) - sum(edges[grade].values()))
    ]
    teacher_gaps = [
        teacher for teacher in range(size)
        for _ in range(len(slots) - teacher_degrees[teacher])
    ]
    for grade, teacher in zip(grade_gaps, teacher_gaps):
        edges[grade][teacher] += 1

    for day, time_slot in slots:
        matched = {}

        def match(grade, visited):
            for teacher, count in edges[grade].items():
                if not count or teacher in visited:
                    continue
                visited.add(teacher)
                if teacher not in matched or match(matched[teacher], visited):
                    matched[teacher] = grade
                    return True
            return False

        for grade in range(size):
            if not match(grade, set()):
                raise RuntimeError("Could not match lessons to timetable slots.")

        for teacher, grade in matched.items():
            edges[grade][teacher] -= 1
            pending = lessons.get((grade, teacher))
            if pending:
                name, subject = pending.pop()
                timetable.assignment[GRADES[grade]].append({
                    'teacher': name, 'subject': subject, 'day': day, 'time_slot': time_slot,
                })
    return timetable.assignment


def print_timetable(timetable, days=None, time_slots=None):
    entries = [lesson for assignments in timetable.values() for lesson in assignments]
    if days is None:
        days = list(dict.fromkeys(lesson['day'] for lesson in entries))
    if time_slots is None:
        time_slots = list(dict.fromkeys(lesson['time_slot'] for lesson in entries))

    for grade, assignments in timetable.items():
        by_slot = {(lesson['day'], lesson['time_slot']): lesson for lesson in assignments}
        width = 20 + 30 * len(days)
        print(f"\nTimetable for {grade} Grade")
        print(f"{'Time Slots':<20}" + ''.join(f"{day:<30}" for day in days))
        print("=" * width)
        for time_slot in time_slots:
            cells = []
            for day in days:
                lesson = by_slot.get((day, time_slot))
                cells.append(f"{lesson['teacher']} - {lesson['subject']}" if lesson else "Available")
            print(f"{time_slot:<20}" + ''.join(f"{cell:<30}" for cell in cells))
            print("-" * width)


class TimetableOptimization:
    def __init__(self, timetable, days, time_slots):
        self.timetable = timetable
        self.days = days
        self.time_slots = time_slots

    def evaluate_timetable(self, timetable):
        """Count teacher-days and free periods between classes. Lower is better."""
        order = {slot: index for index, slot in enumerate(self.time_slots)}
        teacher_days = defaultdict(set)
        for assignments in timetable.values():
            for lesson in assignments:
                teacher_days[lesson['teacher'], lesson['day']].add(order[lesson['time_slot']])
        return sum(max(periods) - min(periods) + 2 - len(periods)
                   for periods in teacher_days.values())

    def apply_move_within_neighborhood(self, timetable):
        """Try moving a lesson to a free slot or swapping two lessons in a grade."""
        changed = copy.deepcopy(timetable)
        busy = {(lesson['teacher'], lesson['day'], lesson['time_slot'])
                for assignments in changed.values() for lesson in assignments}
        slots = list(product(self.days, self.time_slots))
        grades = [grade for grade, assignments in changed.items() if assignments]
        random.shuffle(grades)
        for grade in grades:
            assignments = changed[grade]
            occupied = {(lesson['day'], lesson['time_slot']): lesson for lesson in assignments}
            candidates = [(start, end) for start in occupied for end in slots if start != end]
            random.shuffle(candidates)
            for start, end in candidates:
                first, second = occupied[start], occupied.get(end)
                if second and first['teacher'] == second['teacher']:
                    continue
                if (first['teacher'], *end) in busy:
                    continue
                if second and (second['teacher'], *start) in busy:
                    continue
                first['day'], first['time_slot'] = end
                if second:
                    second['day'], second['time_slot'] = start
                return changed
        return changed

    def variable_neighborhood_search(self, max_iterations):
        best = copy.deepcopy(self.timetable)
        best_score = self.evaluate_timetable(best)
        print(f"\nScore of Primary Timetable is: {best_score}\n")
        for _ in range(max_iterations):
            candidate = self.apply_move_within_neighborhood(best)
            score = self.evaluate_timetable(candidate)
            if score < best_score:
                best, best_score = candidate, score
                print(f"\nNew Best Score: {best_score}\n")
        return best


EXAMPLE_SCHEDULE = [
    {'teacher': 'Afshari', 'subject': 'Counseling', 'work_load': 3},
    {'teacher': 'Khoshbakht', 'subject': 'Sciences', 'work_load': 6},
    {'teacher': 'Tajik', 'subject': 'Literature', 'work_load': 4},
    {'teacher': 'Naghavi', 'subject': 'Arabic', 'work_load': 6},
    {'teacher': 'Tavakoli', 'subject': 'Religious', 'work_load': 3},
    {'teacher': 'Aghavali', 'subject': 'Math', 'work_load': 8},
    {'teacher': 'Mehrafar', 'subject': 'English', 'work_load': 4},
    {'teacher': 'Saberi', 'subject': 'Social-studies', 'work_load': 4},
    {'teacher': 'Asheri', 'subject': 'Business&Technology', 'work_load': 3},
    {'teacher': 'Elyasi', 'subject': 'Sciences', 'work_load': 3},
    {'teacher': 'Rad', 'subject': 'Literature', 'work_load': 8},
    {'teacher': 'Khanmohammadi', 'subject': 'Math', 'work_load': 4},
    {'teacher': 'Mehrafar', 'subject': 'English', 'work_load': 2},
    {'teacher': 'Avarand', 'subject': 'Social-studies', 'work_load': 2},
]

EXAMPLE_DAYS = ['Saturday', 'Sunday', 'Monday', 'Tuesday', 'Wednesday']
EXAMPLE_TIME_SLOTS = ['8:00 AM - 8:45 AM', '9:10 AM - 9:50 AM', '10:15 AM - 11:00 AM', '11:20 AM - 12:10 PM']


if __name__ == '__main__':
    from time import perf_counter

    start_time = perf_counter()
    result_schedule = generate_timetable(EXAMPLE_SCHEDULE, EXAMPLE_TIME_SLOTS, EXAMPLE_DAYS)
    print(f"Generated timetable in {perf_counter() - start_time:.3f} seconds.")
    print_timetable(result_schedule, EXAMPLE_DAYS, EXAMPLE_TIME_SLOTS)

    optimizer = TimetableOptimization(result_schedule, EXAMPLE_DAYS, EXAMPLE_TIME_SLOTS)
    optimized_timetable = optimizer.variable_neighborhood_search(max_iterations=100)
    print("\nOptimized timetable")
    print_timetable(optimized_timetable, EXAMPLE_DAYS, EXAMPLE_TIME_SLOTS)
