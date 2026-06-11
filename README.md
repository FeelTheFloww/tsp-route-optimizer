# TSP Route Optimizer — Route Optimization Project

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white) ![Flask](https://img.shields.io/badge/Flask-000000?logo=flask&logoColor=white) ![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?logo=javascript&logoColor=black) ![Leaflet](https://img.shields.io/badge/Leaflet-199900?logo=leaflet&logoColor=white)

## Project Context

This project was developed in an academic setting during an intensive **two-week development cycle**, following an approach inspired by **Agile methodologies**.

The objective was to design and implement a functional application that explores different algorithmic approaches to solving the **Travelling Salesman Problem (TSP)**.

Development was organized in short iterative cycles including:

- defining the project scope and requirements
- progressively implementing optimization algorithms
- building a backend API
- creating an interactive user interface
- testing and comparing algorithm performance

The project therefore serves both a **pedagogical purpose** (implementation and analysis of optimization algorithms) and a **software engineering purpose** (building a complete functional application).

---

## Objective

The goal of the project is to build an application that allows users to:

- select multiple cities in France
- compute an optimized route visiting all selected cities
- compare different algorithmic approaches
- visualize the computed route on an interactive map

The project also highlights the trade-offs between:

- **solution optimality**
- **computation time**
- **algorithm scalability**

---

## Main Features

The application includes:

- an **interactive web interface** based on Leaflet maps
- a **Flask API** responsible for running optimization algorithms
- multiple **TSP solving algorithms**
- an integrated **web terminal**
- **API documentation** via OpenAPI / Swagger
- a **CLI mode** for local execution and experimentation

---

## Implemented Algorithms

Several approaches were implemented in order to compare their performance and behavior.

| Algorithm | Type | Optimality | Typical Scale |
|----------|------|------------|---------------|
| Brute Force | Exact | Optimal | ~11 cities |
| Branch & Bound | Exact | Optimal | ~14 cities |
| 2-opt | Heuristic | Not guaranteed | Large |
| Genetic Algorithm | Heuristic | Not guaranteed | Very large |

These approaches illustrate the differences between:

- **exact optimization algorithms**
- **heuristic methods**
- **evolutionary algorithms**

---

## System Architecture

The project is organized into several main components:

- **Frontend** – interactive web interface and visualization
- **Backend API** – Flask server responsible for computations
- **Algorithms module** – implementations of TSP solvers
- **Dataset** – French cities database
- **CLI** – command-line interface for local usage
- **Testing & benchmarks** – scripts used to evaluate performance

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/FeelTheFloww/tsp-route-optimizer.git
cd tsp-route-optimizer
```

### 2. Create and activate a virtual environment (recommended)

```bash
python -m venv venv
# Linux / Mac
source venv/bin/activate
# Windows
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirement.txt
```

### 4. Run the backend

```bash
python backend/app.py
```

The Flask server starts at `http://127.0.0.1:5000`.

### 5. Launch the frontend

Open `Site Version 1/index.html` in your browser.

A CLI mode is also available:

```bash
python CLI/CLI.py
```

---

## Documentation

Project documentation (scoping note, PO meeting notes, Branch & Bound analysis, benchmarks — in French) lives in [`docs/`](docs/). The API is described in [`openAPI.yaml`](openAPI.yaml).

---

## 🗺️ Roadmap

- [ ] Held–Karp dynamic programming as exact baseline
- [ ] Real road distances via OSRM/OpenRouteService instead of haversine
- [ ] Benchmark against Google OR-Tools
- [ ] Dockerize backend + frontend
- [ ] Simulated annealing and ant colony heuristics
