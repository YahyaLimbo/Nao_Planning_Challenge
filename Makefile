.PHONY: help venv robot validate generate compare dry-run run

help:
	@echo "make venv       planner venv + link to a Python 2.7 that has NAOqi"
	@echo "make robot      headless NAOqi robot from Choregraphe (optional)"
	@echo "make generate   algorithm A writes choreography/out/plan.json"
	@echo "make validate   check an existing plan (PLAN=...)"
	@echo "make compare    BFS / DFS / uniform cost / A* on the same gaps"
	@echo "make dry-run    walk the plan without a robot"
	@echo "make run        perform the plan (NAO_IP=... NAO_PORT=...)"

PLAN     ?= choreography/out/plan.json
PY3      ?= $(if $(wildcard .venv/bin/python),.venv/bin/python,python3)
PY2      ?= .venv/bin/python2
NAO_IP   ?= 127.0.0.1
NAO_PORT ?= 9559

venv:
	bash ./scripts/setup_venv.sh

robot:
	./scripts/start_robot.sh

validate:
	PYTHONPATH=src $(PY3) -m planner.plan --validate $(PLAN)

generate:
	PYTHONPATH=src $(PY3) -m planner.plan -o choreography/out/plan.json

compare:
	PYTHONPATH=src $(PY3) -m planner.compare

dry-run: generate
	$(PY2) src/executor/run_choreography.py $(PLAN) --dry-run

run: generate
	$(PY2) src/executor/run_choreography.py $(PLAN) --ip $(NAO_IP) --port $(NAO_PORT)
