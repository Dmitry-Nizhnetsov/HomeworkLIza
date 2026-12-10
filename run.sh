#!/bin/bash

echo "=== Test 1 ==="
cat tests/config1.txt | python -m src.main

echo "=== Test 2 ==="
cat tests/config2.txt | python -m src.main

echo "=== Test 3 ==="
cat tests/config3.txt | python -m src.main