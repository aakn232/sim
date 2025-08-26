# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.
한국어로만 대답해야해.
## Project Overview

This repository contains a manufacturing simulation framework with an ambitious goal: **automated simulation generation using ontology-based reasoning**. The system leverages SWRL (Semantic Web Rule Language) rules and Pellet reasoner to automatically extract process information from manufacturing ontologies and generate SimPy-based manufacturing simulations.

### System Architecture

The project follows a 3-layer architecture:

```
1. Input Layer: JSON/YAML input sources (BOM, routing data)
2. Knowledge & Reasoning Layer: OWL ontology + SWRL rules + Pellet reasoner 
3. Generation & Execution Layer: Auto-generated SimPy scenarios + simulation execution
```

The development approach is **reverse engineering** - starting from working scenarios to understand requirements, then building the ontology and reasoning system to automatically generate equivalent simulations.

## Key Technologies

- **SimPy**: Discrete event simulation engine
- **Owlready2**: Python library for OWL ontology manipulation and Pellet reasoning
- **SWRL**: Semantic Web Rule Language for inference rules
- **Pellet**: OWL DL reasoner for logical inference

## Commands and Development

### Running Simulations
```bash
# Run the main pipeline scenario (refrigerator manufacturing)
cd C:\Users\waati\Desktop\capstone\sim\manufacturing-simulation-framework
python scenario/scenario.py
```

### Testing
Currently no automated test framework is configured. Testing should be done by:
1. Running scenario simulations and verifying outputs
2. Validating ontology consistency using Pellet reasoner
3. Manual verification of generated simulation components

## Core Architecture Components

### 1. Simulation Framework (`src/`)
- **Processes** (`src/Processes/`): Manufacturing process implementations
  - `base_process.py`: Abstract base class for all manufacturing processes  
  - `manufacturing_process.py`: Basic manufacturing operations
  - `assembly_process.py`: Assembly operations
  - `transport_process.py`: Material transport between stations
  - `quality_control_process.py`: Quality control checks

- **Resources** (`src/Resource/`): Manufacturing resources and materials
  - `resource_base.py`: Base resource classes and types
  - `machine.py`: Manufacturing machines with capacity/failure modeling
  - `buffer.py`: Intermediate storage buffers with FIFO/LIFO policies
  - `product.py`: Raw materials, semi-finished, and finished products
  - `worker.py`: Human workers with skill modeling
  - `transport.py`: AGVs, conveyors for material handling

- **Flow Management** (`src/Flow/`): Process orchestration
  - `process_chain.py`: Sequential process chaining with `>>` operator
  - `multi_group_flow.py`: Parallel process groups with `&` operator  
  - `advanced_workflow.py`: Complex workflow patterns
  - `operators.py`: Operator overloading for workflow syntax

- **Core Systems** (`src/core/`):
  - `simulation_engine.py`: SimPy-based simulation execution engine
  - `resource_manager.py`: Resource allocation and lifecycle management
  - `material_supply_manager.py`: Automated material replenishment
  - `report_manager.py`: Simulation results reporting

### 2. Reference Scenario (`scenario/`)
The scenario folder contains a complete refrigerator manufacturing simulation that serves as the **reference implementation**:
- `scenario.py`: Main pipeline-based manufacturing scenario with 4 production lines
- `scenario_processes.py`: Process definitions specific to refrigerator manufacturing  
- `scenario_resources.py`: Resource definitions (machines, buffers, materials)

**Key insight**: This scenario demonstrates pipeline manufacturing where multiple orders flow through different stages simultaneously (vs. sequential batch processing).

### 3. Ontology System (Future Implementation)
Based on planning documents, the ontology system will include:
- **Manufacturing Ontology**: OWL classes for Process, Resource, Product hierarchies
- **SWRL Rules**: Logic rules for inferring process sequences, resource allocation, buffer mapping
- **Input Handler**: JSON/BOM parser that populates ontology instances
- **Scenario Generator**: Converts inferred knowledge to executable SimPy code

## Import Path Requirements

**CRITICAL**: Always use absolute imports from project root, not relative imports:

```python
# ✅ CORRECT - Absolute imports
from src.core.simulation_engine import SimulationEngine
from src.Resource.machine import Machine
from src.Processes.manufacturing_process import ManufacturingProcess
from src.Flow.process_chain import ProcessChain

# ❌ INCORRECT - Relative imports  
from ..core.simulation_engine import SimulationEngine
from .machine import Machine
```

The codebase uses `sys.path.insert(0, project_root)` to enable absolute imports from the project root directory.

## Development Patterns

### Process Creation Pattern
All processes inherit from `BaseProcess` and require:
- SimPy environment (`env`)
- Resource allocation (machines or workers)
- Processing time parameters
- Input/output resource mappings

```python
process = ManufacturingProcess(
    env=env,
    process_id="blanking_01", 
    process_name="Steel Blanking",
    machines=[press_machine],
    processing_time=10.0,
    input_resources={"steel_sheet": 1.0},
    output_resources={"blanked_panel": 1.0}
)
```

### Workflow Composition Pattern
Use operator overloading for intuitive workflow definition:
```python
# Sequential workflow
workflow = process1 >> process2 >> process3

# Parallel workflow  
parallel_group = process1 & process2 & process3

# Mixed workflows
complex_workflow = (process1 & process2) >> process3
```

### Resource Management Pattern
Resources are managed centrally through `AdvancedResourceManager`:
- Automatic capacity management
- Failure/maintenance modeling
- Resource allocation optimization

## Architecture Insights

The project represents a sophisticated attempt to bridge manufacturing domain knowledge with automated simulation generation. Key architectural decisions:

1. **Reverse Engineering Approach**: Starting from working scenarios to understand what information the ontology reasoning must produce
2. **Three-Layer Separation**: Clean separation between data input, knowledge reasoning, and simulation execution
3. **Semantic Web Technologies**: Using formal ontologies and logical reasoning rather than hardcoded rules
4. **SimPy Integration**: Leveraging discrete event simulation for realistic manufacturing modeling

## File Organization Logic

- `/src`: Reusable simulation framework components
- `/scenario`: Reference implementation for development guidance  
- `/onto_scenario`: Future ontology-based scenario generation (currently empty)
- `planed.txt`, `detail.md`, `System_Architecture.md`: Planning and specification documents
- `swrl_rules.pdf`: Reference SWRL rules for manufacturing reasoning

When working on ontology components, ensure consistency with the existing SimPy framework patterns and maintain the ability to generate scenarios equivalent to the reference implementation in `/scenario`.