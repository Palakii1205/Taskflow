from algorithms import (
    insertion_sort,
    binary_search,
    linear_search
)


def check(case_name, result, expected):

    if result == expected:
        print(f"PASS: {case_name}")

    else:
        print(
            f"FAIL: {case_name} "
            f"— expected {expected}, got {result}"
        )


# 1. Empty list

records = []

insertion_sort(records, "value")

check(
    "Insertion sort empty list",
    records,
    []
)


# 2. Single element

records = [
    {"value": 10}
]

insertion_sort(records, "value")

check(
    "Insertion sort single element",
    records,
    [{"value": 10}]
)


# 3. Binary first

records = [
    {"value": 10},
    {"value": 20},
    {"value": 30},
    {"value": 40},
    {"value": 50}
]

check(
    "Binary search first",
    binary_search(records, 10, "value"),
    0
)


# 4. Binary middle

check(
    "Binary search middle",
    binary_search(records, 30, "value"),
    2
)


# 5. Binary last

check(
    "Binary search last",
    binary_search(records, 50, "value"),
    4
)


# 6. Binary not found

check(
    "Binary search missing",
    binary_search(records, 100, "value"),
    -1
)


# 7. Linear search

check(
    "Linear search",
    linear_search(records, 30, "value"),
    2
)