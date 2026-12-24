"""Решение 3 (ошибочное): всегда возвращает 2 вне зависимости от входного массива."""

import sys


def solve(nums: list[int]) -> int:  # noqa: ARG001
    return 2


def main() -> None:
    _ = sys.stdin.read()
    print(solve([]))


if __name__ == "__main__":
    main()
