#!/bin/bash

echo "[Pipeline Step 1/2] Compiling low-level C++ probability binary..."
g++ roll.cpp -o roll_engine

echo "[Pipeline Step 2/2] Launching real-time Python Web server stream..."
streamlit run app.py
