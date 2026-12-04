# School-Time-Table-Optimization
Final project of optimization


Below we can see the result

<img src="./images/result.png" alt="result">

## Run the scheduler

Run these commands from this project directory with Python 3.

```bash
python3 main.py
python3 -m unittest -v
```

The scheduler and tests use the Python standard library. The generator enforces
weekly subject requirements, teacher workloads, and conflicts. The local search
minimizes the sum of teaching days and gaps between a teacher's classes.

## Compare with Pyomo

Install `pyomo`, `highspy`, and `matplotlib` in your notebook environment, then
open `int/int.ipynb` and run all cells. Both methods use the same staffing
assignments. The notebook reports the solver's termination status alongside the
score so that a time-limited result can be distinguished from a proven optimum.
