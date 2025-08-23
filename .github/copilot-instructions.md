# Manufacturing Simulation Framework - AI Agent Instructions

This repository implements a **Pipeline-Based Manufacturing Simulation Framework** built on SimPy for modeling complex refrigerator manufacturing processes. The framework is designed to transform sequential batch processing into true pipeline manufacturing that mirrors real-world production environments.

## Core Architecture

### 🏗️ Foundation: BaseProcess Architecture
- **Everything inherits from `BaseProcess`** (`src/Processes/base_process.py`) - 1000+ line unified foundation
- **Process Types**: `ManufacturingProcess`, `AssemblyProcess`, `QualityControlProcess`, `TransportProcess`
- **Critical Pattern**: All processes are SimPy generators that yield events for timing control
- **Resource Integration**: Processes automatically request resources through `AdvancedResourceManager`

### 🔗 Process Chaining with `>>` Operator
```python
# Core workflow pattern - processes connect via >> operator
workflow = blanking >> drawing >> piercing >> assembly >> quality_check
# Transport between processes is automatically handled by ResourceManager
```

### 🚚 Unified Transport System
- **All transport is automated** - processes call `request_transport_for_output()` when complete
- **Two transport modes**:
  - Conveyors: `loading_time=0, transport_time=X, unloading_time=0` (automated)
  - AGVs: Full timing with loading/unloading phases
- **Transport Registration**: All transport processes registered via `resource_manager.register_transport_process()`

## Key Implementation Patterns

### Scenario Structure
- **Two main scenarios**: `scenario/` (traditional Unit-based) and `pipe_scenario/` (pipeline-based)
- **Resource Creation**: Resources created in `*_resources.py`, processes in `*_processes.py`
- **Unit Organization**: Unit1 (Pressing), Unit2 (Assembly), Unit3 (Final Assembly)
- **4-Line Parallel**: Each unit has 4 parallel production lines

### Resource Management
- **Central Hub**: `AdvancedResourceManager` handles all resource allocation with priority queues
- **Resource Types**: Machines, Workers, Transports, Buffers
- **Location-Based Transport**: All transport has `from_location` and `to_location` parameters
- **Buffer Integration**: Processes can map inputs to specific buffers via `add_input_buffer_mapping()`

### SimPy Integration Essentials
- **Environment**: `simpy.Environment()` passed to all components
- **Process Execution**: Use `env.process(process.execute())` to start processes
- **Timing**: `yield self.env.timeout(duration)` for process delays
- **Korean Logging**: All output in Korean - "시뮬레이션이 자동으로 시작됩니다"

## Development Commands

### Running Simulations
```bash
# Main refrigerator scenario (traditional units)
python scenario/scenario.py

# Pipeline-based scenario (true pipeline)
python pipe_scenario/pipe_scenario.py

# Individual component testing
python -m scenario.scenario_processes
```

### Dependencies
```bash
pip install simpy numpy pandas matplotlib streamlit plotly
# Core dependency: simpy>=4.0 for discrete event simulation
```

## Critical Debugging Patterns

### Transport Debugging
- Check `resource_manager.register_transport_process()` calls - transport must be registered before use
- Verify `from_location` and `to_location` match between processes and transport routes
- Monitor console for Korean transport messages: "Transport 요청 접수", "Transport 완료"

### Process Chain Issues
- Ensure all processes in chain implement proper `execute()` method that yields SimPy events
- Verify resource availability - processes will block if resources unavailable
- Check batch processing: `current_batch` system manages multiple items through processes

### Resource Contention
- Monitor `AdvancedResourceManager` priority queue allocation
- Check machine/worker capacity limits in resource definitions
- Verify buffer mappings for assembly processes requiring multiple input materials

## Unique Framework Features

### Pipeline vs Sequential Processing
- **Current State**: Sequential batch processing (주문1 완료 → 주문2 시작)
- **Target State**: Pipeline processing (multiple orders in different stages simultaneously)
- **Implementation**: Use `env.process()` to start multiple workflows concurrently with timing offsets

### Korean Language Integration
- All system outputs, logs, and process names in Korean
- Scenario naming: "냉장고 제조공정 시뮬레이션"
- Process descriptions: "Unit 1: Pressing Processes", "자동생산주문"

### Automated Transport Orchestration
- Processes don't manually handle transport - they call `request_transport_for_output()`
- ResourceManager finds available transport and executes automatically
- Transport timing realistic: loading → transport → unloading → cooldown

## File Reading Priority for Understanding

1. **Start**: `src/Processes/base_process.py` (lines 1-100) - Foundation class
2. **Core**: `src/core/resource_manager.py` - Resource allocation logic  
3. **Patterns**: `scenario/scenario_processes.py` (lines 150-400) - Process creation patterns
4. **Execution**: `scenario/scenario.py` - Complete scenario assembly
5. **Pipeline**: `pipe_scenario/pipe_scenario.py` - Advanced pipeline implementation

## Framework Goals

**Transform manufacturing from sequential batch processing to concurrent pipeline processing** where multiple orders flow through different manufacturing stages simultaneously, enabling realistic production modeling with optimal resource utilization and throughput optimization.
