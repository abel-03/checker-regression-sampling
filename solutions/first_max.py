"""Решение 1: возвращает 1-based позицию первого максимального элемента массива."""

import sys


def solve(nums: list[int]) -> int:
    max_val = max(nums)
    return nums.index(max_val) + 1


def main() -> None:
    nums = list(map(int, sys.stdin.read().split()))
    if not nums:
        sys.exit(1)
    print(solve(nums))


if __name__ == "__main__":
    main()
