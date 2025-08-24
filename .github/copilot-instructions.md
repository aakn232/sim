# Manufacturing Simulation Framework - AI Agent Guidelines

## Architecture Overview

This is a **SimPy-based discrete event simulation framework** for manufacturing processes, specifically modeling refrigerator production pipelines. The codebase is documented in **Korean** with English variable names.

### Core Components

- **`src/core/`**: SimulationEngine (SimPy wrapper), ResourceManager, MaterialSupplyManager
- **`src/Processes/`**: BaseProcess hierarchy (manufacturing, assembly, quality control, transport)
- **`src/Flow/`**: ProcessChain (`>>` operator), MultiProcessGroup (`&` operator), AdvancedWorkflow
- **`src/Resource/`**: Resource classes with ResourceType enums (machines, workers, materials, buffers)
- **`scenario/`**: Current pipeline-based simulation scenarios (preferred over `scenario_old/`)

## Critical Patterns & Conventions

### Process Chaining System
```python
# Sequential chaining with >> operator
blanking_process >> drawing_process >> piercing_process

# Parallel processing with & operator  
(process_a & process_b) >> next_process
```

### Resource Management
- All resources extend `Resource` class with `ResourceType` enum
- Use `AdvancedResourceManager` for capacity allocation
- Physical resource checking via `BaseProcess.check_physical_resources()`

### SimPy Integration
- Every process requires `simpy.Environment` instance
- Processes are generators using `yield env.timeout()` for time delays
- Resource acquisition: `with resource.request() as req: yield req`

## Development Workflows

### Running Simulations
```bash
# Main pipeline simulation
python scenario/scenario.py

# Check visualization outputs
ls visualizations/
```

### Adding New Processes
1. Inherit from `BaseProcess` in `src/Processes/`
2. Implement `process_logic()` method as SimPy generator
3. Register resources in `scenario_resources.py`
4. Add to workflow in `scenario_processes.py`

### Resource Creation Pattern
```python
from src.Resource.resource_base import Resource, ResourceType

machine = Resource(
    resource_id="machine_001",
    name="블랭킹_머신",
    resource_type=ResourceType.MACHINE,
    properties={"capacity": 5, "processing_time": 10}
)
```

## Critical Implementation Notes

### BaseProcess Complexity Warning
- `BaseProcess` is 1063+ lines and violates SRP
- When modifying, focus on specific concerns: batch processing, resource consumption, output management
- Consider extracting mixins for complex features

### Pipeline vs Unit-Based Processing
- **Current approach**: Pipeline-based (`scenario/`) - use this for new development
- **Legacy approach**: Unit-based (`scenario_old/`) - avoid unless maintaining legacy code
- Pipeline enables true manufacturing flow: multiple orders in different stages simultaneously

### Korean Documentation Context
- Process names often in Korean: `블랭킹_공정`, `드로잉_공정`, `피어싱_공정`
- Comments and error messages in Korean
- Variable names remain in English for code clarity

## Key Files to Understand

1. **`src/Processes/base_process.py`**: Foundation class - read the abstract methods first
2. **`scenario/scenario.py`**: Main execution entry point showing complete workflow
3. **`src/Flow/process_chain.py`**: Process linking logic with `>>` operator
4. **`src/core/simulation_engine.py`**: SimPy environment management
5. **`자료/파이프라인_시나리오_리팩토링_분석.md`**: Architecture analysis and refactoring needs

## Testing & Debugging

- Simulations output to `visualizations/` directory with PNG charts
- Use `@log_execution` decorator for process tracing
- Check `src/utils/log_util.py` for logging patterns
- SimPy debugging: print statements with `env.now` for timing analysis

## Dependencies & Environment

- **Core**: `simpy>=4.0` (discrete event simulation)
- **Analysis**: `pandas`, `numpy` for data processing
- **Visualization**: `matplotlib`, `plotly`, `streamlit` for charts
- **Setup**: Use `python -m pip install -r requirements.txt`
