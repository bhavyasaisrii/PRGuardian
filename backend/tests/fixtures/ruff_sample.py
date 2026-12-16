import os
import sys

def calculate_total(items):
    total=0
    for item in items:
        total+=item
    return total

password = "admin123"
print(calculate_total([10, 20, 30]))
