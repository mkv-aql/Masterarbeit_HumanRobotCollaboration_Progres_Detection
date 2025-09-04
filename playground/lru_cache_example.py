__author__ = 'mkv-aql'
from functools import lru_cache # for lru_cache

# Example 1: Fibonacci sequence
@lru_cache(maxsize=128)
def fibonacci(n):
    if n <= 1:
        return n
    return fibonacci(n-1) + fibonacci(n-2)

# Example 2: Factorial
@lru_cache(maxsize=128)
def factorial(n):
    if n == 0:
        return 1
    return n * factorial(n-1)

# Example 3: Ackermann function
@lru_cache(maxsize=128)
def ackermann(m, n):
    if m == 0:
        return n + 1
    if n == 0:
        return ackermann(m - 1, 1)
    return ackermann(m - 1, ackermann(m, n - 1))

# Example 4: Collatz sequence
@lru_cache(maxsize=128)
def collatz(n):
    if n == 1:
        return 1
    if n % 2 == 0:
        return collatz(n // 2)
    return collatz(3 * n + 1)

# Example 5: Tribonacci sequence
@lru_cache(maxsize=128)
def tribonacci(n):
    if n == 0:
        return 0
    if n == 1 or n == 2:
        return 1
    return tribonacci(n-1) + tribonacci(n-2) + tribonacci(n-3)

# Example 6: Tetranacci sequence
@lru_cache(maxsize=128)
def tetranacci(n):
    if n == 0:
        return 0
    if n == 1 or n == 2 or n == 3:
        return 1
    return tetranacci(n-1) + tetranacci(n-2) + tetranacci(n-3) + tetranacci(n-4)

# Example 7: Pentanacci sequence
@lru_cache(maxsize=128)
def pentanacci(n):
    if n == 0:
        return 0
    if n == 1 or n == 2 or n == 3 or n == 4:
        return 1
    return pentanacci(n-1) + pentanacci(n-2) + pentanacci(n-3) + pentanacci(n-4) + pentanacci(n-5)

# testing the functions
for i in range(40):
    print(fibonacci(i), end=' ')
    print()