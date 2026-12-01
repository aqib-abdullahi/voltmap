# VoltMap

> A CIM-inspired, graph-native framework for modeling and analyzing electrical power distribution networks using Neo4j.

## Overview

VoltMap is an open-source research framework for representing electrical power distribution networks as property graphs. The project leverages the Neo4j graph database to model electrical assets, their connectivity, and operational relationships, enabling efficient topology traversal, connectivity analysis, load assessment, and outage studies.

VoltMap bridges the gap between traditional power system models and modern graph database technologies by adopting a lightweight, CIM-inspired graph schema suitable for research and education. A synthetic network generator produces reproducible distribution datasets, with a CIM-oriented connectivity layer (Equipment → Terminal → ConnectivityNode → Terminal → Equipment) and a derived component-level visualization graph (Equipment → ELECTRICALLY_CONNECTED → Equipment).

---

## Objectives

- Model electrical distribution networks using property graphs.
- Provide a reusable CIM-inspired graph schema.
- Support engineering analysis through Cypher queries.
- Generate synthetic distribution network datasets.
- Enable reproducible research on graph databases for power systems.

---

## Features

- CIM-inspired graph model with Terminal and ConnectivityNode connectivity layer
- Neo4j implementation (Cypher export, constraints, query library)
- Synthetic network generator (complete)
- Component-level visualization graph via `ELECTRICALLY_CONNECTED`
- Reproducible datasets (fixed random seed)
- Network validation and statistics
- Open-source research framework

---

## Graph Model

VoltMap models the following assets:

| Node | Description | CIM Equivalent |
|------|-------------|----------------|
| Substation | Distribution substation | Substation |
| Feeder | Distribution feeder | Feeder |
| ACLineSegment | Section of AC conductor | ACLineSegment |
| Pole | Utility pole supporting equipment | Pole |
| Switch | Sectionalizing switching device | Switch |
| PowerTransformer | Distribution transformer | PowerTransformer |
| EnergyConsumer | Electrical load | EnergyConsumer |
| Terminal | Electrical connection point | Terminal |
| ConnectivityNode | Electrical connectivity point | ConnectivityNode |

Relationship types:

| Relationship | Description |
|--------------|-------------|
| FEEDS | Substation → Feeder |
| CONTAINS | Feeder → ACLineSegment |
| HAS_POLE | ACLineSegment → Pole |
| MOUNTED_ON | Switch/Transformer → Pole |
| SUPPLIES | Transformer → Customer |
| HAS_TERMINAL | Equipment → Terminal |
| CONNECTED_TO | Terminal → ConnectivityNode |
| ELECTRICALLY_CONNECTED | Component → Component (derived visualization graph) |

---

## Repository Structure

```
VoltMap/
├── docs/                  # Architecture, CIM mapping, graph schema, methodology
├── generator/             # Synthetic network generator + CIM topology + exporter
├── neo4j/                 # Constraints, schema, queries, Cypher datasets
├── paper/                 # Working paper draft
├── tests/                 # Unit tests
├── generated_cim_dataset.cypher   # Exported CIM-oriented Neo4j dataset
├── generated_dataset.cypher       # Exported standard VoltMap Neo4j dataset
└── README.md
```

---

## Synthetic Network Generator (Dataset v1.0)

The generator produces reproducible synthetic distribution networks from a fixed random seed. Latest generated dataset:

| Asset | Count |
|------|------:|
| Substations | 2 |
| Feeders | 8 |
| Line Segments | 120 |
| Poles | 120 |
| Switches | 8 |
| Transformers | 24 |
| Customers | 576 |
| Connectivity Nodes | 160 |
| Terminals | 888 |

### Generate

```bash
python -m generator.generate
```

This produces `generated_dataset.cypher` (standard VoltMap graph) and `generated_cim_dataset.cypher` (CIM-oriented graph with Terminal/ConnectivityNode topology and `ELECTRICALLY_CONNECTED` projection).

### Load into Neo4j / AuraDB

The exported Cypher file contains one statement per line and is too large to paste into Neo4j Browser. Use the loader:

```python
from neo4j import GraphDatabase

driver = GraphDatabase.driver(URI, auth=(USER, PASSWORD))

with open("generated_cim_dataset.cypher", encoding="utf-8") as f:
    statements = [s.strip() + ";" for s in f.read().split(";") if s.strip() and not s.strip().startswith("//")]

with driver.session() as session:
    session.run("MATCH (n) DETACH DELETE n")
    for stmt in statements:
        session.run(stmt)

driver.close()
```

---

## Query Library

VoltMap provides Cypher queries in `neo4j/queries/`:

| File | Purpose |
|------|---------|
| `01_network_validation.cypher` | Asset counts, relationship counts, integrity checks |
| `02_topology_analysis.cypher` | Feeder structure and path analysis |
| `03_connectivity_analysis.cypher` | Connectivity node equipment lookup |
| `04_load_analysis.cypher` | Transformer load and customer allocation |
| `05_outage_analysis.cypher` | OPEN switch downstream impact |
| `06_asset_statistics.cypher` | Network-wide statistics |
| `07_planning_queries.cypher` | Distribution planning traces |
| `08_research_evaluation.cypher` | Multi-feeder comparison and OPEN switch impact |

### Example: component-level visualization

```cypher
MATCH (a)-[r:ELECTRICALLY_CONNECTED]->(b)
RETURN a, r, b LIMIT 200;
```

Click the Graph icon in Neo4j Browser to render clean series paths (`LS ── SW ── LS ── TR ── C`).

### Example: CIM topology trace

```cypher
MATCH (e)-[:HAS_TERMINAL]->(t:Terminal)-[:CONNECTED_TO]->(cn:ConnectivityNode)
<-[:CONNECTED_TO]-(t2:Terminal)<-[:HAS_TERMINAL]-(e2)
WHERE e.id <> e2.id
RETURN e, cn, e2 LIMIT 100;
```

---

## CIM Inspiration

VoltMap adopts a lightweight subset of the IEC Common Information Model (CIM).

Current mappings:

| CIM Class | VoltMap Label |
|-----------|---------------|
| Substation | Substation |
| Feeder | Feeder |
| ACLineSegment | ACLineSegment |
| Pole | Pole |
| Switch | Switch |
| PowerTransformer | PowerTransformer |
| EnergyConsumer | Customer |
| Terminal | Terminal |
| ConnectivityNode | ConnectivityNode |

The CIM topology represents electrical connectivity through Terminal and ConnectivityNode rather than direct equipment-to-equipment links, closer to standards-oriented electrical network representation.

---

## Research Scope (Current)

**In scope:**
- Connectivity and traversal queries over synthetic distribution networks
- Multi-feeder comparison
- OPEN/CLOSED switch impact on downstream connectivity
- CIM topology vs. component-level visualization graph comparison
- Reproducibility (fixed seed → identical graph)
- Basic network statistics

**Out of scope (future work):**
- Load flow / voltage drop / power flow
- Protection coordination
- Temporal / dynamic analysis
- Real utility data comparison
- GIS integration

---

## Testing

```bash
python -m pytest tests/
```

All tests pass on the current implementation.

---

## License

MIT License

---

## Citation

Citation information will be provided after the first publication.
