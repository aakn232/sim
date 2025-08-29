# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.
You must respond only in Korean.

## Project Overview

This repository contains a manufacturing simulation framework with an ambitious goal: **automated simulation generation using ontology-based reasoning**. The system leverages SWRL (Semantic Web Rule Language) rules and Pellet reasoner to automatically extract process information from manufacturing ontologies and generate SimPy-based manufacturing simulations.

### System Architecture

The project follows a 4-layer architecture:

```
1. Input Layer: JSON/YAML input sources (BOM, routing data)
2. Knowledge & Reasoning Layer: OWL ontology + SWRL rules + Pellet reasoner
3. Object Generation Layer: Auto-generated simulation objects from inferred knowledge
4. Execution Layer: Automatic execution of generated simulation objects
```

```mermaid
graph TD
    subgraph Input Layer
        A[Input Sources JSON/YAML] --> B[Input Handler]
    end

    subgraph Knowledge & Reasoning Layer
        B --> C[Manufacturing Ontology]
        D[SWRL Rule Set] --> E[SWRL Inference Engine]
        C --> E
    end

    subgraph Simulation Object Generation Layer
        E --> F[Simulation Object Generator]
        F --> G[Process Mapper]
        F --> H[Resource Mapper]
        F --> I[Workflow Mapper]
        G --> J[Executable Process Object Instances]
        H --> K[Executable Resource Object Instances]
        I --> L[Executable Flow Structure Objects]
    end

    subgraph Direct Simulation Execution Layer
        J --> M[SimPy Simulation Engine]
        K --> M
        L --> M
        M --> N[Automatic Result Derivation]
    end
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
4. **Technology Stack and Tools**: Refer to [Key Technologies](#key-technologies)

## Core Architecture Components

### 1. Simulation Framework (`src/`)
- **Processes** (`src/Processes/`): Manufacturing process implementations
  - `base_process.py`: Abstract base class for all manufacturing processes
  - `manufacturing_process.py`: Basic manufacturing operations
  - `assembly_process.py`: Assembly operations
  - `transport_process.py`: Material transport between stations
  - `quality_control_process.py`: Quality control checks
  - `supply.py`: Material supply management with threshold-based automatic replenishment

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

### 3. Ontology System (`onto_scenario/`)
The ontology system implements the core innovation of the framework:
- **Manufacturing Ontology**: OWL classes for Process, Resource, Product hierarchies
- **SWRL Rules**: Logic rules for inferring process sequences, resource allocation, buffer mapping
- **Input Handler**: JSON/BOM parser that populates ontology instances
- **Reasoning Engine**: Pellet-based inference system
- **Simulation Object Generator**: Converts inferred knowledge to executable simulation objects (not code generation)
- **Technology Stack and Inference Engine Details**: Refer to [Key Technologies](#key-technologies) and [SWRL Rules Implementation Patterns](#swrl-rules-implementation-patterns)

## Critical Development Principles

### Absolute Requirements: Result Equivalence
The ontology-based simulation execution system must produce **identical simulation results** to the existing `scenario/scenario.py`

#### Critical Success Factor (Highest Priority Requirement)
- **Simulation Result Equivalence**: All simulation outputs including production volume, processing time must exactly match the existing scenario
- **Logical Equivalence**: Process sequence, resource allocation, workflow execution logic must be completely identical to existing scenario
- **System Failure if Results are Insufficient or Different**: If any results differ, the entire system must be re-evaluated

#### Verification Requirements
- **Phase-by-Phase Verification**: Execute independent unit tests upon completion of each phase
- **Integration Verification**: Complete result equivalence verification against existing scenario.py
  - Execute simulations under identical input conditions
  - Compare all production volumes, processing times, and other metrics
  - Verify accuracy of execution sequence and timing per process
- **Immediate Root Cause Analysis and Correction if Result Differences Occur**: Comprehensive review of ontology rules, inference logic, and simulation execution process if differences are found

### Mandatory Use of SWRL and Pellet Reasoner
- All inference logic must be implemented **only through SWRL rules** and **Pellet reasoner**
- **Strictly Prohibited**: Implementing inference logic directly in Python
- Mandatory use of `sync_reasoner_pellet` function
- **Detailed Implementation Patterns**: Refer to [SWRL Rules Implementation Patterns](#swrl-rules-implementation-patterns) section

### Ontology Class Hierarchy
```
ManufacturingEntity (Top Level)
├── Process (Process)
│   ├── ManufacturingProcess
│   ├── AssemblyProcess
│   ├── TransportProcess
│   └── QualityControlProcess
├── Resource (Resource)
│   ├── Machine
│   ├── Worker
│   ├── Transport
│   └── Buffer
├── Product (Product)
│   ├── RawMaterial
│   ├── SemiFinishedProduct
│   └── FinishedProduct
└── Workflow (Workflow)
    ├── ProcessChain
    ├── ParallelGroup
    └── PipelineWorkflow
```

## Manufacturing Simulation Patterns

### Process Type Classification
```python
# ✅ DO: Clear class separation by process type
class ManufacturingProcess(BaseProcess):
    """Manufacturing Process: Processing raw materials to produce semi-finished/finished products"""
    def __init__(self, env, process_id, process_name, **kwargs):
        super().__init__(env, process_id, process_name, **kwargs)
        self.process_type = "manufacturing"

class AssemblyProcess(BaseProcess):
    """Assembly Process: Assembling multiple parts to produce finished products"""
    def __init__(self, env, process_id, process_name, **kwargs):
        super().__init__(env, process_id, process_name, **kwargs)
        self.process_type = "assembly"
```

### Batch Processing Optimization
- Processing based on optimal batch size
- Separation of setup time and processing time
- Waiting time optimization

### Quality Management System
```python
# ✅ DO: Systematic quality inspection
class QualityControlProcess(BaseProcess):
    def __init__(self, env, process_id, process_name, **kwargs):
        self.inspection_criteria = kwargs.get('inspection_criteria', {
            'dimensional_tolerance': 0.1,
            'surface_roughness': 1.6,
            'material_strength': 500
        })
```

### Bottleneck Process Monitoring
- Real-time waiting time calculation
- Resource utilization tracking
- Dynamic resource allocation

## Import Path Requirements

**CRITICAL**: Always use absolute imports from project root:

```python
# ✅ CORRECT - Absolute imports
from src.core.simulation_engine import SimulationEngine
from src.Resource.machine import Machine
from src.Processes.manufacturing_process import ManufacturingProcess

# ❌ INCORRECT - Relative imports
from ..core.simulation_engine import SimulationEngine
```

## SWRL Rules Implementation Patterns

### SWRL Rules Overview
SWRL (Semantic Web Rule Language) is a rule language for ontology-based inference that plays a central role in manufacturing simulation automation. All inference logic must be implemented only through SWRL rules and Pellet reasoner, and implementing inference logic directly in Python is strictly prohibited.

### Core SWRL Rule Examples
```python
# Process sequence inference rule
PROCESS_SEQUENCE_RULE = """
Process(?p1) ^ Process(?p2) ^ hasOutput(?p1, ?product) ^ hasInput(?p2, ?product)
→ followedBy(?p1, ?p2)
"""

# Resource allocation inference rule
RESOURCE_ALLOCATION_RULE = """
Process(?p) ^ requiresResource(?p, ?r) ^ hasCapacity(?r, ?cap) ^ lessThan(?load, ?cap)
→ canAllocate(?r, ?p)
"""
```

### Pellet Reasoner Configuration
```python
from owlready2 import sync_reasoner_pellet

def run_reasoning(self):
    """Execute Pellet reasoner"""
    self.reasoner(self.onto,
                 infer_property_values=True,
                 infer_data_property_values=True)
```

### SWRL Rules Application Scope
- **Process Sequence Inference**: Automatic determination of precedence relationships between processes
- **Resource Allocation**: Automatic mapping of resources required by processes
- **Buffer Mapping**: Automatic buffer allocation for material flow
- **Quality Management**: Quality control logic based on rule verification

## Manual Ontology Simulation Verification

### Manual Data Integrity Verification
Methods for manually verifying data integrity of ontology instances:
1. **Process Information Verification**: Review all processes defined in the ontology
2. **Resource Information Verification**: Verify that all required resources are defined
3. **Product Information Verification**: Check completeness of product BOM and routing information
4. **Relationship Verification**: Verify accuracy of process-resource and process-product relationships

### Manual Verification Checklist
- [ ] Verify that process information is not missing
- [ ] Verify that resource information is completely defined
- [ ] Verify that product information is accurately entered
- [ ] Review that SWRL rules are applied correctly

### Manual Result Comparison Verification
- **Execute Existing Simulation**: Run `python scenario/scenario.py` to confirm baseline results
- **Execute Ontology-Based Simulation**: Run `python onto_scenario/onto_scenario.py` to compare results
- **Manual Comparison Items**:
  - Production Volume
  - Processing Time
  - Resource Utilization
  - Process Execution Sequence and Timing
- **Verification Methods**: Log file comparison, direct comparison of simulation output values, visualization result comparison
- **Result Recording**: Manually record verification results in a separate document or log

## Task Master AI Instructions
**Import Task Master's development workflow commands and guidelines, treat as if import is in the main CLAUDE.md file.**
@./.taskmaster/CLAUDE.md

## File Organization Logic

### Current Structure
```
manufacturing-simulation-framework/
├── src/                          # Reusable simulation framework components
│   ├── onto/                     # Ontology-based simulation framework ⭐
│   │   ├── ontology/
│   │   │   ├── manufacturing_ontology.py    # Manufacturing domain ontology
│   │   │   ├── swrl_rules.py               # Simulation-specific SWRL rules
│   │   │   └── reasoning_engine.py         # Pellet reasoner integration
│   │   ├── input_handler/
│   │   │   ├── json_parser.py              # JSON/YAML parser
│   │   │   ├── ontology_populator.py       # Ontology instance creation
│   │   │   ├── data_validator.py           # Data validation
│   │   │   └── bom_processor.py            # BOM/routing processing
│   │   ├── simulation_objects/
│   │   │   ├── object_generator.py         # Object generator
│   │   │   ├── process_mapper.py           # Process mapper
│   │   │   ├── resource_mapper.py          # Resource mapper
│   │   │   └── workflow_mapper.py          # Workflow mapper
│   │   ├── integration/
│   │   │   ├── framework_adapter.py        # Framework adapter
│   │   │   ├── parameter_mapper.py         # Parameter mapping
│   │   │   └── execution_engine.py         # Execution engine
│   │   └── validation/
│   │       ├── consistency_checker.py      # Consistency validation
│   │       ├── data_validator.py           # Data validation
│   │       └── verification_guide.md       # Manual verification guide
│   ├── core/                     # Core systems (simulation engine, resource management, etc.)
│   ├── Flow/                     # Workflow management (ProcessChain, MultiGroup, etc.)
│   ├── Processes/                # Process implementations (manufacturing, assembly, quality control, etc.)
│   ├── Resource/                 # Resource implementations (machines, buffers, workers, etc.)
│   └── utils/                    # Utilities (logging, statistics, visualization, etc.)
├── onto_scenario/               # Ontology-based simulation auto-generation system ⭐ (Independent top-level folder)
│   ├── onto_scenario.py         # Main execution file (JSON → Auto simulation)
│   ├── config/
│   │   ├── manufacturing_config.json   # Manufacturing settings
│   │   └── simulation_parameters.yaml  # Simulation parameters
│   ├── input_data/
│   │   ├── products.json         # Product definitions
│   │   ├── processes.json        # Process definitions
│   │   └── resources.json        # Resource definitions
│   ├── ontology/                # Ontology and reasoning engine
│   ├── input_handler/           # Input data processing
│   ├── simulation_objects/      # Simulation object generation
│   ├── integration/             # Existing framework integration
│   └── validation/              # Validation and quality assurance
├── scenario/                     # Existing hardcoded simulation (reference)
│   ├── scenario.py              # Main simulation execution file
│   ├── scenario_processes.py    # Process definitions
│   └── scenario_resources.py    # Resource definitions
├── log/                         # Log files
├── test/                        # Tests
├── docs/                        # Documentation
```

**Note**: Detailed roles and responsibilities of each folder are referenced in [Core Architecture Components](#core-architecture-components) section

### 📁 Folder Roles and Responsibilities

#### 🏗️ Framework Components (src/ - Reusable Core Components)
- **`src/onto/`**: Ontology-based simulation framework (Generic, reusable)
- **`src/core/`**: Existing SimPy-based framework (Maintained)
- **`src/Flow/`, `src/Processes/`, `src/Resource/`**: Simulation components
- **`src/utils/`**: Common utilities

#### 🎯 Ontology-Based Simulation (onto_scenario/ - Completely Independent)
- **Independent Top-Level Folder**: Completely separate system from scenario
- **`onto_scenario.py`**: Main execution file (JSON input → Automatic simulation)
- **`config/`, `input_data/`**: Simulation settings and input data
- **Sub-modules**: ontology/, input_handler/, simulation_objects/, integration/, validation/

#### 📊 Existing Simulation (scenario/ - Reference Only)
- **Reference Implementation**: Existing hardcoded simulation (For result comparison)
- **Maintenance Purpose**: Benchmark for ontology system verification

### Development Workflow

```mermaid
graph TD
    subgraph "Input Layer"
        A[JSON/YAML Input] --> B[onto_scenario/input_handler]
    end

    subgraph "Knowledge & Reasoning Layer"
        B --> C[onto_scenario/ontology]
        D[SWRL Rules] --> E[Pellet Reasoner]
        C --> E
    end

    subgraph "Object Generation Layer"
        E --> F[onto_scenario/simulation_objects]
        F --> G[Object Generation]
    end

    subgraph "Integration & Execution Layer"
        G --> H[onto_scenario/integration]
        H --> I[src/onto/ Framework Integration]
        I --> J[Automatic Simulation Execution]
        J --> K[Automatic Result Derivation]
    end

    subgraph "Validation Layer"
        L[scenario/ Reference Simulation] -.-> M[Manual Result Comparison Verification]
        K -.-> M
    end
```

### Inter-Folder Dependencies

#### 🔄 Inter-Folder Dependency Structure
- **`onto_scenario/` → `src/onto/`**: Ontology system utilizes framework components
- **`onto_scenario/` → `scenario/`**: Manual result comparison verification with existing simulation
- **`src/onto/` → `src/core/`, `src/Flow/`, `src/Processes/`, `src/Resource/`**: Framework component integration
- **`scenario/` ↔ `src/`**: Existing simulation utilizes framework

#### 🎯 Development Principles
- **onto_scenario/**: Ontology-based automation system (Completely independent)
- **scenario/**: Existing hardcoded system (Reference, verification)
- **src/**: Reusable framework components (Generic)

## Architecture Insights

The project represents a sophisticated attempt to bridge manufacturing domain knowledge with automated simulation generation. Key architectural decisions:

1. **Three-Folder Separation**: Clean separation between reusable framework (src/), ontology system (onto_scenario/), and reference implementation (scenario/)
2. **Ontology Framework Integration**: src/onto/ provides reusable ontology components that onto_scenario/ utilizes
3. **Independent Ontology System**: onto_scenario/ operates as a completely independent system while leveraging the framework
4. **Semantic Web Technologies**: Using formal ontologies and logical reasoning rather than hardcoded rules
5. **SimPy Integration**: Leveraging discrete event simulation for realistic manufacturing modeling
6. **Development Approach**: Reverse engineering from working scenarios to understand ontology requirements (see [Project Overview](#project-overview))
