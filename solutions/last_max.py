"""Решение 2: возвращает 1-based позицию последнего максимального элемента массива."""

import sys


def solve(nums: list[int]) -> int:
    max_val = max(nums)
    last_pos = 1
    for idx, value in enumerate(nums, start=1):
        if value == max_val:
            last_pos = idx
    return last_pos


def main() -> None:
    nums = list(map(int, sys.stdin.read().split()))
    if not nums:
        sys.exit(1)
    print(solve(nums))


if __name__ == "__main__":
    main()
