# EvoTac Lab

EvoTac Lab is a tic-tac-toe AI playground built with Python. The project combines:

- a classic game engine
- three agent strategies
- a genetic algorithm that evolves play behavior
- a Tkinter desktop interface
- chart generation for experiment analysis

## Project Layout

```text
.
|-- assets/
|   `-- charts/
|-- scripts/
|   |-- generate_charts.py
|   `-- smoke_test.py
|-- src/
|   `-- evotac/
|       |-- __init__.py
|       |-- agents.py
|       |-- game.py
|       |-- genetic_algorithm.py
|       `-- ui.py
|-- LICENSE
|-- main.py
`-- requirements.txt
```

## Requirements

- Python 3.9+
- Tkinter
- Matplotlib

Install the external dependency with:

```bash
pip install -r requirements.txt
```

## Run

Launch the desktop app:

```bash
python main.py
```

Run the smoke test:

```bash
python scripts/smoke_test.py
```

Generate experiment charts:

```bash
python scripts/generate_charts.py
```

Generated images are stored in `assets/charts/`.

## Implemented Agents

- `AgenteAleatorio`: picks any valid move at random
- `AgenteHeuristico`: uses fixed rules such as win, block, center and corners
- `AgenteGenetico`: scores moves using a chromosome evolved by the genetic algorithm

## Genetic Algorithm Features

- tournament selection
- elitism
- mutation with bounded intensity
- four crossover strategies:
  - single-point
  - two-point
  - uniform
  - arithmetic

## License

This project is available under the MIT License. See [LICENSE](LICENSE).
