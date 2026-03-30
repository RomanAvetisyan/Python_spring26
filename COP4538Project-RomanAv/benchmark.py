#run serparatly for test purposes, HW3 part 3

import random
import string
import time


class Node:
    def __init__(self, data):
        self.data = data
        self.next = None


class LinkedList:
    def __init__(self):
        self.head = None

    def append(self, name):
        new_node = Node(name)
        if not self.head:
            self.head = new_node
        else:
            current = self.head
            while current.next:
                current = current.next
            current.next = new_node

    def to_list(self):
        result = []
        current = self.head
        while current:
            result.append(current.data)
            current = current.next
        return result


def quicksort_list(arr):
    """Simple recursive quicksort on a Python list."""
    if len(arr) <= 1:
        return arr
    pivot = arr[len(arr) // 2]
    left = [x for x in arr if x < pivot]
    middle = [x for x in arr if x == pivot]
    right = [x for x in arr if x > pivot]
    return quicksort_list(left) + middle + quicksort_list(right)


def linear_search(ll: LinkedList, target: str) -> bool:
    curr = ll.head
    while curr:
        if curr.data == target:
            return True
        curr = curr.next
    return False


def binary_search_list(sorted_list, target: str) -> bool:
    low, high = 0, len(sorted_list) - 1
    while low <= high:
        mid = (low + high) // 2
        if sorted_list[mid] == target:
            return True
        elif sorted_list[mid] < target:
            low = mid + 1
        else:
            high = mid - 1
    return False


def make_random_name(length=8): # AI done
    return ''.join(random.choice(string.ascii_letters) for _ in range(length))


def main():
    # build linked list of 10k random names
    ll = LinkedList()
    for _ in range(10000):
        ll.append(make_random_name())

    # pick a target near end
    all_names = ll.to_list()
    target = all_names[-1]

    sorted_list = quicksort_list(all_names)

    # linear search time
    lin_total = 0.0
    for _ in range(1000):
        start = time.perf_counter()
        linear_search(ll, target)
        lin_total += time.perf_counter() - start
    lin_avg = (lin_total / 1000) * 1e6  # microseconds added with AI

    # binary search timing
    bin_total = 0.0
    for _ in range(1000):
        start = time.perf_counter()
        binary_search_list(sorted_list, target)
        bin_total += time.perf_counter() - start
    bin_avg = (bin_total / 1000) * 1e6  # microseconds added with AI

    speedup = lin_avg / bin_avg if bin_avg > 0 else float('inf')

    print("Search performance comparison (averaged over 1000 runs):")
    print(f"{'Method':<15}{'Avg time (µs)':>15}")
    print("" + "-" * 30)
    print(f"{'Linear':<15}{lin_avg:>15.2f}")
    print(f"{'Binary':<15}{bin_avg:>15.2f}")
    print()
    print(f"Speedup (linear / binary): {speedup:.2f}x")


if __name__ == '__main__':
    main()
