import csv
import os
import tempfile
import unittest

from app import DataStore, calculate_grade, calculate_result, filter_results


class LogicTests(unittest.TestCase):
    def test_grade_boundaries(self):
        self.assertEqual(calculate_grade(90), 5)
        self.assertEqual(calculate_grade(75), 4)
        self.assertEqual(calculate_grade(50), 3)
        self.assertEqual(calculate_grade(49.99), 2)

    def test_calculate_result(self):
        questions = [
            {"points": 2, "correct": 1},
            {"points": 3, "correct": 2},
            {"points": 5, "correct": 3},
        ]
        result = calculate_result(questions, {0: 1, 1: 3, 2: 3})
        self.assertEqual(result["correct"], 2)
        self.assertEqual(result["incorrect"], 1)
        self.assertEqual(result["points"], 7)
        self.assertEqual(result["percent"], 70.0)
        self.assertEqual(result["grade"], 3)

    def test_filter_results(self):
        results = [
            {
                "full_name": "Иванов Иван",
                "group": "ИС-21",
                "discipline": "Python",
                "grade": 5,
            },
            {
                "full_name": "Петров Пётр",
                "group": "ИС-22",
                "discipline": "Math",
                "grade": 3,
            },
        ]
        filtered = filter_results(results, "иван", "python", "5")
        self.assertEqual(filtered, [results[0]])


class DataStoreTests(unittest.TestCase):
    def test_missing_files_create_defaults_and_empty_results(self):
        with tempfile.TemporaryDirectory() as directory:
            questions_path = os.path.join(directory, "questions.csv")
            results_path = os.path.join(directory, "results.csv")
            store = DataStore(questions_path, results_path)

            questions = store.load_questions()
            results = store.load_results()

            self.assertGreater(len(questions), 0)
            self.assertEqual(results, [])
            self.assertTrue(os.path.exists(questions_path))

    def test_round_trip_results(self):
        with tempfile.TemporaryDirectory() as directory:
            store = DataStore(
                os.path.join(directory, "questions.csv"),
                os.path.join(directory, "results.csv"),
            )
            results = [
                {
                    "full_name": "Тестовый Студент",
                    "group": "Т-1",
                    "discipline": "Python",
                    "correct": 4,
                    "incorrect": 1,
                    "points": 4,
                    "total_points": 5,
                    "percent": 80.0,
                    "grade": 4,
                    "date": "2026-12-11",
                }
            ]
            store.save_results(results)
            self.assertEqual(store.load_results(), results)

    def test_invalid_question_file_is_reported(self):
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "questions.csv")
            with open(path, "w", encoding="utf-8", newline="") as file:
                writer = csv.writer(file)
                writer.writerow(["wrong", "header"])
            with self.assertRaisesRegex(RuntimeError, "Не удалось загрузить вопросы"):
                DataStore(path, os.path.join(directory, "results.csv")).load_questions()


if __name__ == "__main__":
    unittest.main()
