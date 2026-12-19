"""Verify the teaching harness itself, not student solutions."""
import unittest
from types import SimpleNamespace
from practice import reference
from practice.check import check_task
from practice.tasks import TASKS

class LearningTests(unittest.TestCase):
    def test_reference_for_all_lessons(self):
        self.assertEqual([t.lesson for t in TASKS],[f"{i:02}" for i in range(1,13)])
        self.assertEqual(sum(len(t.cases) for t in TASKS),48)
        for task in TASKS:
            for case,passed,detail in check_task(task,reference):
                with self.subTest(lesson=task.lesson,case=case.name):
                    self.assertTrue(passed,detail)

    def test_harness_rejects_unsafe_shortcuts(self):
        # A shortcut that works for the happy path cannot pass crucial failure cases.
        broken={
            "02":lambda rows,allowed:[row["id"] for row in rows],
            "03":lambda obj,known:True,
            "05":lambda intents,allowed:("routed",list(dict.fromkeys(intents))),
            "09":lambda decision,seen:"execute",
            "12":lambda eligible,skills,experience:round(skills*.6+experience*.4,2),
        }
        for task in TASKS:
            if task.lesson not in broken:
                continue
            with self.subTest(lesson=task.lesson):
                outcomes=check_task(task,SimpleNamespace(**{task.function:broken[task.lesson]}))
                self.assertTrue(any(not ok for _,ok,_ in outcomes))

    def test_harness_rejects_mutated_inputs(self):
        def mutating(old,updates):
            old.extend(step for update in updates for step in update)
            return old
        self.assertFalse(check_task(TASKS[0],SimpleNamespace(merge_steps=mutating))[0][1])
