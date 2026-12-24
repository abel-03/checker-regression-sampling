"""Локальный прототип регрессионного сравнения двух версий чекера (v1 vs v2).

Задача: вернуть 1-based позицию любого максимального элемента массива.
Чекер v1 принимает любой максимум, чекер v2 (с намеренной ошибкой) — только первый.
Скрипт запускает три короткие программы как отдельные процессы, прогоняет их ответы
через обе версии чекера и выводит таблицу с ожидаемым вердиктом и расхождениями.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
SOLUTIONS_DIR = BASE_DIR / "solutions"
CHECKERS_DIR = BASE_DIR / "checkers"


@dataclass(frozen=True)
class TestCase:
    test_id: str
    nums: tuple[int, ...]
    description: str


@dataclass(frozen=True)
class SolutionSpec:
    name: str
    path: Path
    description: str


@dataclass(frozen=True)
class RunResult:
    test_id: str
    nums: list[int]
    solution: str
    output: str
    expected: str
    verdict_v1: str
    verdict_v2: str
    diff: bool
    diff_kind: str


SOLUTIONS: tuple[SolutionSpec, ...] = (
    SolutionSpec(
        name="first_max",
        path=SOLUTIONS_DIR / "first_max.py",
        description="позиция первого максимума",
    ),
    SolutionSpec(
        name="last_max",
        path=SOLUTIONS_DIR / "last_max.py",
        description="позиция последнего максимума",
    ),
    SolutionSpec(
        name="always_two",
        path=SOLUTIONS_DIR / "always_two.py",
        description="всегда отвечает 2",
    ),
)

# Набор из 6 тестов:
# - T1 ([7, 1, 7]) — пример из постановки задачи от научного руководителя;
# - T2 ([4, 4, 4]) — пример со слайда 2 презентации;
# - T3–T6 дополняют набор до 6 тестов (3 решения × 6 тестов = 18 прогонов, 4 расхождения).
TEST_CASES: tuple[TestCase, ...] = (
    TestCase("T1", (7, 1, 7), "два максимума на краях (пример из задания)"),
    TestCase("T2", (4, 4, 4), "все элементы равны (пример со слайда 2)"),
    TestCase("T3", (2, 5, 1, 5), "два максимума, первый на позиции 2"),
    TestCase("T4", (1, 9, 3), "единственный максимум на позиции 2"),
    TestCase("T5", (5,), "один элемент (проверка границ)"),
    TestCase("T6", (-10, -3, -20, -1), "отрицательные числа, единственный максимум в конце"),
)


def expected_verdict(nums: tuple[int, ...], raw_output: str) -> str:
    """Эталонный вердикт по условию задачи: любая 1-based позиция максимума."""
    tokens = raw_output.strip().split()
    if len(tokens) != 1:
        return "WA"
    try:
        pos = int(tokens[0])
    except ValueError:
        return "WA"
    if not (1 <= pos <= len(nums)):
        return "WA"
    return "OK" if nums[pos - 1] == max(nums) else "WA"


def run_solution(solution_path: Path, nums: tuple[int, ...], timeout: float = 5.0) -> str:
    """Запускает программу-решение в отдельном процессе и возвращает её stdout."""
    stdin_data = " ".join(map(str, nums)) + "\n"
    proc = subprocess.run(
        [sys.executable, str(solution_path)],
        input=stdin_data,
        text=True,
        capture_output=True,
        timeout=timeout,
        check=False,
    )
    if proc.returncode != 0:
        return f"RE({proc.returncode})"
    return proc.stdout.strip()


def run_checker(
    checker_path: Path,
    nums: tuple[int, ...],
    output: str,
    timeout: float = 5.0,
) -> str:
    """Запускает чекер в отдельном процессе и возвращает вердикт (OK / WA)."""
    input_str = " ".join(map(str, nums))
    proc = subprocess.run(
        [sys.executable, str(checker_path), "--input", input_str, "--output", output],
        text=True,
        capture_output=True,
        timeout=timeout,
        check=True,
    )
    return proc.stdout.strip()


def classify_diff(verdict_v1: str, verdict_v2: str) -> tuple[bool, str]:
    if verdict_v1 == verdict_v2:
        return False, "совпадает"
    if verdict_v1 == "OK" and verdict_v2 == "WA":
        return True, "РАСХОЖДЕНИЕ (OK -> WA)"
    return True, f"РАСХОЖДЕНИЕ ({verdict_v1} -> {verdict_v2})"


def run_experiment(test_cases: tuple[TestCase, ...] = TEST_CASES) -> list[RunResult]:
    checker_v1 = CHECKERS_DIR / "checker_v1.py"
    checker_v2 = CHECKERS_DIR / "checker_v2.py"
    results: list[RunResult] = []

    for tc in test_cases:
        for sol in SOLUTIONS:
            output = run_solution(sol.path, tc.nums)
            exp = expected_verdict(tc.nums, output)
            v1 = run_checker(checker_v1, tc.nums, output)
            v2 = run_checker(checker_v2, tc.nums, output)
            has_diff, diff_kind = classify_diff(v1, v2)
            results.append(
                RunResult(
                    test_id=tc.test_id,
                    nums=list(tc.nums),
                    solution=sol.name,
                    output=output,
                    expected=exp,
                    verdict_v1=v1,
                    verdict_v2=v2,
                    diff=has_diff,
                    diff_kind=diff_kind,
                )
            )
    return results


def format_table(headers: list[str], rows: list[list[str]]) -> str:
    widths = [len(h) for h in headers]
    for row in rows:
        for idx, cell in enumerate(row):
            widths[idx] = max(widths[idx], len(cell))

    def render_border(sep: str = "-") -> str:
        return "+" + "+".join(sep * (w + 2) for w in widths) + "+"

    def render_row(values: list[str]) -> str:
        return "| " + " | ".join(val.ljust(widths[i]) for i, val in enumerate(values)) + " |"

    lines = [
        render_border("-"),
        render_row(headers),
        render_border("="),
    ]
    for row in rows:
        lines.append(render_row(row))
    lines.append(render_border("-"))
    return "\n".join(lines)


def print_report(results: list[RunResult]) -> None:
    headers = ["Тест", "Массив", "Решение", "Ответ", "Ожидаемый", "v1", "v2", "Сравнение v1 vs v2"]
    rows = [
        [
            r.test_id,
            str(r.nums),
            r.solution,
            r.output,
            r.expected,
            r.verdict_v1,
            r.verdict_v2,
            r.diff_kind,
        ]
        for r in results
    ]

    print("Сравнение чекеров v1 (любой максимум) и v2 (только первый максимум)")
    print(format_table(headers, rows))
    print()

    summary_headers = ["Решение", "Прогонов", "Ожид. OK", "v1 OK", "v2 OK", "Расхождений"]
    summary_rows: list[list[str]] = []
    for sol in SOLUTIONS:
        sol_res = [r for r in results if r.solution == sol.name]
        summary_rows.append(
            [
                sol.name,
                str(len(sol_res)),
                str(sum(1 for r in sol_res if r.expected == "OK")),
                str(sum(1 for r in sol_res if r.verdict_v1 == "OK")),
                str(sum(1 for r in sol_res if r.verdict_v2 == "OK")),
                str(sum(1 for r in sol_res if r.diff)),
            ]
        )

    print("Сводка по решениям:")
    print(format_table(summary_headers, summary_rows))

    total_runs = len(results)
    total_diffs = sum(1 for r in results if r.diff)
    print(f"\nИтого: {total_runs} прогонов, {total_diffs} расхождений.")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Локальный прогон двух версий чекера (v1 vs v2) на контрольных решениях."
    )
    parser.add_argument(
        "--single",
        action="store_true",
        help="Прогнать только один тест [7, 1, 7] из исходного задания.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Вывести результаты в формате JSON.",
    )
    args = parser.parse_args()

    cases = TEST_CASES[:1] if args.single else TEST_CASES
    results = run_experiment(cases)

    if args.json:
        print(json.dumps([asdict(r) for r in results], ensure_ascii=False, indent=2))
    else:
        print_report(results)


if __name__ == "__main__":
    main()
