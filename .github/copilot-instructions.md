# Manufacturing Simulation Framework - AI Agent Guidelines

## System Overview

This is a **dual-paradigm manufacturing simulation framework** that combines:

1. **Traditional SimPy-based discrete event simulation** for refrigerator production pipelines
2. **Revolutionary SWRL (Semantic Web Rule Language) ontology-driven system** for automated process generation

The codebase is documented in **Korean** with English variable names, representing a research project focused on intelligent manufacturing automation.

## Architecture Layers

### 1. Core Simulation Infrastructure (`src/core/`)
- **SimulationEngine**: SimPy wrapper with resource management
- **AdvancedResourceManager**: Capacity allocation and resource tracking
- **MaterialSupplyManager**: Automated material flow control

### 2. Process Hierarchy (`src/Processes/`)
- **BaseProcess**: 1063-line monolithic base class (⚠️ SRP violation)
- **Manufacturing/Assembly/QualityControl/Transport processes**: Specialized implementations
- All processes are SimPy generators using `yield env.timeout()` patterns

### 3. Flow Control System (`src/Flow/`)
- **ProcessChain**: Sequential chaining via `>>` operator
- **MultiProcessGroup**: Parallel execution via `&` operator  
- **AdvancedWorkflow**: Complex workflow orchestration

### 4. Ontology-Driven Intelligence (`src/onto/`)
- **Manufacturing Ontology**: OWL-based domain knowledge representation
- **SWRL Engine**: Rule parsing and automated inference
- **Process Generator**: Dynamic SimPy process creation from ontology

### 5. Resource Management (`src/Resource/`)
- **Resource**: Base class with ResourceType enum (MACHINE, WORKER, MATERIAL, etc.)
- **Buffer/Product/Material**: Specialized resource types
- Physical resource checking via `BaseProcess.check_physical_resources()`

## Critical Execution Patterns

### Traditional Pipeline Simulation
```python
# Main entry point - current preferred approach
python scenario/scenario.py

# Process chaining syntax
blanking >> drawing >> piercing  # Sequential
(unit1 & unit2) >> next_process  # Parallel then sequential
```

### Revolutionary Ontology-Driven Mode
```python
# Fully automated SWRL-based generation
python onto_scenario/ontology_scenario.py

# No manual process definition - everything inferred from rules
```

### Resource Creation Pattern
```python
from src.Resource.resource_base import Resource, ResourceType

machine = Resource(
    resource_id="machine_001", 
    name="블랭킹_머신",  # Korean naming convention
    resource_type=ResourceType.MACHINE,
    properties={"capacity": 5, "processing_time": 10}
)
```

## Development Workflows

### Running Simulations
```bash
# Pipeline-based refrigerator manufacturing (current)
python scenario/scenario.py

# SWRL ontology-driven automation (future)  
python onto_scenario/ontology_scenario.py

# Legacy unit-based processing (avoid)
python scenario_old/scenario_old.py
```

### Debugging & Analysis
- **Logging**: Use `@log_execution` decorator from `src/utils/log_util.py`
- **Visualizations**: Automatic PNG generation in `visualizations/` directory
- **SimPy debugging**: Print statements with `env.now` for timing analysis
- **Ontology debugging**: Check logs in `log/` directory for inference traces

### Adding New Processes
1. **Traditional**: Inherit from `BaseProcess`, implement `process_logic()` generator
2. **Ontology-driven**: Define SWRL rules in ontology, let system auto-generate
3. Register resources in `scenario_resources.py` 
4. Add to workflow chain in `scenario_processes.py`

## Critical Architecture Decisions

### Pipeline vs Unit-Based Processing
- **Current**: Pipeline-based (`scenario/`) enables overlapping orders across stages
- **Legacy**: Unit-based (`scenario_old/`) processes complete batches sequentially  
- **Future**: SWRL-driven removes manual configuration entirely

### BaseProcess Complexity Warning
- **1063+ lines violating Single Responsibility Principle**
- Handles: batch processing, resource consumption, output management, physical checks
- When modifying: focus on specific concerns, consider extracting mixins
- **Critical methods**: `process_logic()`, `check_physical_resources()`, batch handling

### Korean-English Hybrid Convention
- **Process names**: Korean (`블랭킹_공정`, `드로잉_공정`, `피어싱_공정`)
- **Variable names**: English for code clarity
- **Comments/documentation**: Korean for domain context
- **Error messages**: Korean for user-facing, English for technical logs

## Key Integration Points

### SimPy Environment Management
- Every process requires `simpy.Environment` instance
- Resource acquisition: `with resource.request() as req: yield req`
- Time delays: `yield env.timeout(processing_time)`
- Generator pattern mandatory for all process implementations

### Cross-Component Communication
- **Resource sharing**: Via AdvancedResourceManager registration
- **Material flow**: MaterialSupplyManager coordinates supply chains  
- **Process coordination**: Flow operators (`>>`, `&`) handle dependencies
- **Ontology integration**: SWRL rules generate SimPy-compatible processes transparently

## Essential Reading Order

1. **`src/core/simulation_engine.py`**: Understand SimPy wrapper architecture
2. **`src/Processes/base_process.py`**: Core process interface (focus on abstract methods)
3. **`scenario/scenario.py`**: Current main execution pattern
4. **`src/Flow/process_chain.py`**: Process linking with `>>` operator mechanics
5. **`src/onto/manufacturing_ontology.py`**: Ontology-driven future direction
6. **`자료/파이프라인_시나리오_리팩토링_분석.md`**: Architectural technical debt analysis

## Dependencies & Environment

- **Core**: `simpy>=4.0` (discrete event simulation engine)
- **Intelligence**: Custom SWRL engine for ontology processing  
- **Analysis**: `pandas`, `numpy` for metrics and data processing
- **Visualization**: `matplotlib`, `plotly`, `streamlit` for automated chart generation
- **Setup**: `python -m pip install -r requirements.txt` then activate environment
