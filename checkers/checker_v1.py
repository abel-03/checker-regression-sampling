"""Чекер v1 (корректный): принимает 1-based позицию любого максимального элемента."""

import argparse


def check(nums: list[int], raw_output: str) -> str:
    if not nums:
        return "WA"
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


def main() -> None:
    parser = argparse.ArgumentParser(description="Чекер v1: любой максимум")
    parser.add_argument("--input", required=True, help="Элементы массива через пробел")
    parser.add_argument("--output", required=True, help="Ответ тестируемой программы")
    args = parser.parse_args()

    nums = list(map(int, args.input.split()))
    print(check(nums, args.output))


if __name__ == "__main__":
    main()
