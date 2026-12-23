# Architecture

## Pipeline

A seeded generator creates a scene with labeled nodes, orthogonal weighted connections, blocked links, rooms, exits, stairs, equipment, and a restricted area. The renderer uses the same scene to produce PNG and SVG assets. Coordinates are diagram units. Connections are bidirectional unless marked blocked.

Question templates produce semantic specifications across object recognition, spatial reasoning, routes, obstacles, connectivity, and multi-step reasoning. A reference engine computes answers from the scene. It uses breadth-first search for reachability, Dijkstra for weighted routes, coordinate comparisons for spatial questions, and direct scene counts. NetworkX independently cross-checks path distances and reachability. Equal-distance routes use alphabetical node sequence order. Ambiguous nearest-exit questions and repeated-node multi-leg routes are rejected.

Each challenge contains six verified questions. A new question revision uses a deterministic seed derived from the scene seed and revision. Reproducing a challenge preserves the initial scene and initial tasks.

## Persistence

SQLAlchemy maps images, scene metadata, challenges, questions, answers, models, runs, results, and report snapshots into SQLite. Alembic applies migrations at startup. Evaluation results retain question and answer snapshots when a challenge is deleted or its questions are replaced. Image files live in the configured data directory.

## Evaluation

The provider boundary accepts the image and question. Only the explicitly marked mock simulator receives the reference answer. The OpenAI adapter sends the image and question to a configured vision-capable model. The service records elapsed time, available usage, response, status, and score. Request errors are stored separately from incorrect answers.

Text scoring folds case and whitespace and removes terminal periods. Numerical scoring compares decimal values. Route scoring compares ordered node labels from JSON arrays or separated text. Accuracy is correct responses divided by successfully scored responses. Request errors are excluded from the accuracy denominator and counted separately. Average latency includes all attempts.

## API

FastAPI exposes the API under `/api` with interactive documentation at `/docs`. Challenge creation, question regeneration, verification, dataset creation, evaluation, comparison, analytics, and CSV/PDF reports are available through REST. Evaluation runs are synchronous and intended for small local batches.

## Interpretation

Mock runs test the pipeline and do not measure model capability. Live performance depends on provider availability and model output. The schematics are synthetic benchmark diagrams and are unsuitable as real evacuation plans.

