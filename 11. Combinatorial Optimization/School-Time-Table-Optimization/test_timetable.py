import copy
import contextlib
import io
import random
import unittest
from unittest.mock import patch
from collections import Counter

import main

days = main.EXAMPLE_DAYS
periods = main.EXAMPLE_TIME_SLOTS

def verify(result, schedule):
    busy = set()
    loads = Counter()
    limits = Counter()
    for entry in schedule:
        limits[entry['teacher'], entry['subject']] += entry['work_load']
    for grade in main.GRADES:
        classes = result[grade]
        assert Counter(lesson['subject'] for lesson in classes) == main.SUBJECT_UNITS
        assert len({(lesson['day'], lesson['time_slot']) for lesson in classes}) == len(classes)
        for lesson in classes:
            assert lesson['day'] in days and lesson['time_slot'] in periods
            key = lesson['teacher'], lesson['day'], lesson['time_slot']
            assert key not in busy
            busy.add(key)
            loads[lesson['teacher'], lesson['subject']] += 1
    assert not (loads-limits)

class TimetableTests(unittest.TestCase):
    def test_bundled_schedule_and_optimization(self):
        original = copy.deepcopy(main.EXAMPLE_SCHEDULE)
        result = main.generate_timetable(main.EXAMPLE_SCHEDULE, periods, days)
        verify(result, original)
        assert original == main.EXAMPLE_SCHEDULE
        optimizer = main.TimetableOptimization(result, days, periods)
        improved = 0
        for seed in range(25):
            random.seed(seed)
            for _ in range(20):
                neighbor = optimizer.apply_move_within_neighborhood(result)
                assert neighbor != result
                verify(neighbor, original)
            with contextlib.redirect_stdout(io.StringIO()):
                optimum = optimizer.variable_neighborhood_search(100)
            verify(optimum, original)
            assert optimizer.evaluate_timetable(optimum) <= optimizer.evaluate_timetable(result)
            improved += optimizer.evaluate_timetable(optimum) < optimizer.evaluate_timetable(result)
        assert improved == 25
        assert result == main.generate_timetable(original, periods, days)

    def test_generated_feasible_workloads(self):
        # Generate feasible workloads by first creating conflict-free assignments.
        rng = random.Random(529)
        subjects = [subject for subject, units in main.SUBJECT_UNITS.items() for _ in range(units)]
        for _ in range(100):
            capacities = Counter()
            course_orders = [rng.sample(subjects,len(subjects)) for grade in main.GRADES]
            for index, offered in enumerate(zip(*course_orders)):
                teachers = rng.sample(range(3 + index % 8), len(main.GRADES))
                capacities.update(zip(teachers, offered))
            offered = [dict(teacher=name,subject=subject,work_load=count)
                       for (name,subject),count in capacities.items()]
            rng.shuffle(offered)
            verify(main.generate_timetable(offered, periods, days), offered)

    def test_small_cases_against_exhaustive_search(self):
        requirements = {"Algebra": 1, "Physics": 1}
        teachers = ("A", "B", "C")
        slots = ("P1", "P2")
        lessons = [(grade, subject) for grade in main.GRADES for subject in requirements]

        def feasible(limits, index=0, occupied=frozenset()):
            if index == len(lessons):
                return True
            grade, subject = lessons[index]
            for teacher in teachers:
                key = (teacher, subject)
                if limits[key] == 0:
                    continue
                for slot in slots:
                    resources = {("teacher", teacher, slot), ("grade", grade, slot)}
                    if resources & occupied:
                        continue
                    remaining = limits.copy()
                    remaining[key] -= 1
                    if feasible(remaining, index + 1, occupied | resources):
                        return True
            return False

        rng = random.Random(190)
        with patch.object(main, "SUBJECT_UNITS", requirements):
            for case in range(120):
                capacities = {(teacher, subject): rng.randrange(3)
                              for subject in requirements for teacher in teachers}
                supplied = [
                    dict(teacher=teacher, subject=subject, work_load=units)
                    for (teacher, subject), units in capacities.items()
                ]
                with self.subTest(case=case):
                    if feasible(capacities):
                        result = main.generate_timetable(supplied, slots, ["Day"])
                        used = set()
                        loads = Counter()
                        for grade, assignments in result.items():
                            self.assertEqual(Counter(row["subject"] for row in assignments),
                                             requirements)
                            self.assertEqual(len({row["time_slot"] for row in assignments}), 2)
                            for row in assignments:
                                key = row["teacher"], row["time_slot"]
                                self.assertNotIn(key, used)
                                used.add(key)
                                loads[row["teacher"], row["subject"]] += 1
                        self.assertFalse(loads - Counter(capacities))
                    else:
                        with self.assertRaises(ValueError):
                            main.generate_timetable(supplied, slots, ["Day"])

    def test_infeasible_inputs(self):
        original = main.EXAMPLE_SCHEDULE
        for staff, times, workdays, reason in [
            ([entry for entry in original if entry['subject'] != 'Arabic'], periods, days, 'Arabic'),
            ([dict(entry, work_load=0) if entry['subject']=='Counseling' else entry for entry in original], periods, days, 'Counseling'),
            ([dict(teacher='One', subject=subject, work_load=3*units)
              for subject,units in main.SUBJECT_UNITS.items()], periods, days, 'capacity'),
            (original, periods[:-1], days, 'too few'),
            (original, periods+[periods[0]], days, 'unique'),
        ]:
            try:
                main.generate_timetable(staff,times,workdays)
            except ValueError as exc:
                assert reason in str(exc), exc
            else:
                raise AssertionError(reason)

    def test_conflicts_and_empty_slots(self):
        helper = main.Timetable([], ['A','B'], ['Day'])
        teacher = {'teacher':'T','subject':'Math'}
        assert helper.assign_timeslot(teacher,'8th')
        assert not helper.is_valid_assignment(teacher,'Day','A','6th')[0]
        assert helper.assign_timeslot(teacher,'6th')
        assert helper.assignment['6th'][0]['time_slot'] == 'B'
        assert not helper.assign_timeslot(teacher,'7th')

    def test_import_safe_printing(self):
        result = main.generate_timetable(main.EXAMPLE_SCHEDULE, periods, days)
        with contextlib.redirect_stdout(io.StringIO()) as output:
            main.print_timetable(result)
        assert 'Timetable for 6th Grade' in output.getvalue()


if __name__ == "__main__":
    unittest.main()
