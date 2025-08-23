# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.
Answer using Korean
## Project Goals

**🎯 Core Objective: Transform Sequential Batch Processing into Pipeline Manufacturing**

This framework's primary mission is to evolve from the current sequential batch processing approach to a true pipeline-based manufacturing system that mirrors real-world manufacturing operations:

**Current State (Sequential Batch Processing):**
```
주문1: Unit1 → Unit2 → Unit3 (완료 후 10시간 대기)
주문2: Unit1 → Unit2 → Unit3 (완료 후 10시간 대기)  
주문3: Unit1 → Unit2 → Unit3
```

**Target State (Pipeline Processing):**
```
시간 0:   주문1 Unit1 시작
시간 50:  주문1 Unit2 시작, 주문2 Unit1 시작  
시간 100: 주문1 Unit3 시작, 주문2 Unit2 시작, 주문3 Unit1 시작
```

This transformation enables:
- **Concurrent Processing**: Multiple orders processed simultaneously across different units
- **Resource Efficiency**: Optimal utilization of manufacturing resources
- **Realistic Modeling**: Accurate representation of real manufacturing operations
- **Throughput Optimization**: Significant improvement in production capacity

## Overview

This is a **Pipeline-Based Manufacturing Simulation Framework** built on SimPy that simulates complex refrigerator manufacturing processes. The framework provides a comprehensive system for modeling concurrent manufacturing workflows with advanced resource management, process orchestration, transportation systems, and quality control - designed specifically to implement true pipeline manufacturing that reflects real-world production environments.

## Core Architecture

### Framework Structure
The codebase follows a modular architecture with clear separation of concerns:

- **`src/core/`** - Core simulation engine and management systems
  - `simulation_engine.py` - Main SimPy-based simulation orchestrator
  - `resource_manager.py` - Advanced resource allocation with priority queues and transport management
  - `report_manager.py` - Centralized reporting and analytics
  - `material_supply_manager.py` - Material flow and supply chain management

- **`src/Processes/`** - Process implementations inheriting from `BaseProcess`
  - `base_process.py` - Abstract base class with batch processing, resource mapping, and output blocking
  - `manufacturing_process.py` - Manufacturing operations
  - `assembly_process.py` - Assembly line operations
  - `quality_control_process.py` - QC and testing processes
  - `transport_process.py` - Material movement and logistics

- **`src/Resource/`** - Resource management components
  - `resource_base.py` - Base resource definitions and types
  - `machine.py`, `worker.py`, `transport.py` - Specific resource implementations
  - `buffer.py` - Storage and buffering systems
  - `product.py` - Product definitions and lifecycle

- **`src/Flow/`** - Workflow orchestration
  - `process_chain.py` - Sequential process execution with `>>` operator support
  - `multi_group_flow.py` - Parallel process group management
  - `advanced_workflow.py` - Complex workflow patterns
  - `operators.py` - Custom operators for process chaining

- **`scenario/`** - Simulation scenarios and configurations
  - `scenario.py` - Main refrigerator manufacturing scenario
  - `scenario_processes.py` - Process definitions for different manufacturing units
  - `scenario_resources.py` - Resource configurations and setup

### Key Design Patterns

1. **Process Chaining**: Use `>>` operator to connect processes sequentially
   ```python
   workflow = press_process >> assembly_process >> quality_check
   ```

2. **Pipeline Processing**: Enable concurrent execution across multiple units using SimPy's event-driven architecture
   ```python
   # Current: Sequential batch processing
   # Target: Pipeline with concurrent unit operations
   env.process(unit1_process.execute(order1))  # 시간 0
   env.process(unit2_process.execute(order1))  # 시간 50 (동시 실행)
   env.process(unit1_process.execute(order2))  # 시간 50 (동시 실행)
   ```

3. **Resource Management**: All resources are managed through `AdvancedResourceManager` with priority-based allocation

4. **SimPy Integration**: All processes are SimPy generators that yield events for proper simulation timing

5. **Modular Scenarios**: Manufacturing scenarios are composed from reusable process and resource modules

## Development Commands

### Running Simulations
```bash
# Run the main refrigerator manufacturing scenario
python scenario/scenario.py

# Run specific scenario components (if needed)
python -m scenario.scenario_processes
python -m scenario.scenario_resources
```

### Python Environment
- **Required Python version**: 3.6+
- **Main dependency**: `simpy` (discrete event simulation framework)
- Install dependencies: `pip install simpy` (check setup.py for full requirements)

### Project Structure Commands
```bash
# Navigate to source code
cd src/

# View scenario configurations
cd scenario/

# Check simulation logs (generated in /log directory)
ls log/
```

## Key Concepts

### Process Development
- All manufacturing processes inherit from `BaseProcess`
- Processes must implement `process_logic()` as a SimPy generator
- Use `yield self.env.timeout(duration)` for time delays
- Processes support batch processing, resource consumption, and output blocking

### Resource System
- Resources are registered with `AdvancedResourceManager`
- Support priority-based allocation and reservation systems
- Transport resources have special routing capabilities with `from_location` and `to_location`
- Resource utilization is automatically tracked with metrics

### Simulation Execution
- SimPy environment (`env`) manages discrete event scheduling
- Use `env.process()` to start concurrent processes
- Simulation runs until specified time limit or all processes complete
- All timing is in simulation time units (not real time)

### Logging and Reports
- Simulation logs are automatically generated in markdown format in `/log` directory
- **Korean Language Integration**: All logs, console outputs, and process descriptions are in Korean
  - Scenario names: "냉장고 제조공정 시뮬레이션"
  - Process descriptions: "Unit 1: Pressing Processes", "자동생산주문"
  - System messages: "시뮬레이션이 자동으로 시작됩니다...", "공정 체인 실행 시작"
- Use `@log_execution` decorator for automatic process logging
- Reports include resource utilization, bottleneck analysis, and performance metrics
- Timestamped reports with Korean formatting

## Visualization Integration

The framework is designed to support dynamic visualization of manufacturing processes:
- Event-based architecture supports real-time monitoring
- Resource states and process flows can be tracked for visualization
- Refer to `visualization_PRD.md` for planned visualization features using Bokeh, Plotly, or similar tools

## Testing and Validation

Currently no formal test framework is configured. For validation:
- Run scenario simulations and check log outputs in `/log` directory
- Verify resource utilization statistics match expected manufacturing constraints
- Use simulation-validator agent for comprehensive scenario testing

## Pipeline Development Guidelines

### Implementing Pipeline Processing
When working toward the pipeline transformation objective, consider these key approaches:

1. **Concurrent Process Execution**:
   - Use `env.process()` to start multiple processes simultaneously
   - Implement proper timing delays between unit starts (e.g., 50 시간 간격)
   - Ensure resource contention is properly managed across concurrent processes

2. **Resource Sharing Strategies**:
   - Design resources to support multiple concurrent users
   - Implement priority-based allocation for critical path processes  
   - Use buffers effectively to decouple unit dependencies

3. **Order Management**:
   - Create order queuing systems that support pipeline feeding
   - Implement order state tracking across multiple units
   - Design handoff mechanisms between manufacturing units

4. **Performance Monitoring**:
   - Track throughput improvements vs sequential processing
   - Monitor resource utilization across concurrent operations
   - Identify bottlenecks in the pipeline flow

### Current vs Target Architecture
- **Current**: `ProcessChain` executes processes sequentially with `>>` operator
- **Target**: Multiple `ProcessChain` instances executing concurrently with proper synchronization
- **Key Challenge**: Transform single-order sequential flow into multi-order concurrent pipeline

## Troubleshooting

### Common Issues
- **Import errors**: Ensure you're running from the project root directory
- **SimPy version conflicts**: Framework requires SimPy for discrete event simulation
- **Resource allocation failures**: Check `AdvancedResourceManager` configurations and capacity limits
- **Process chain errors**: Verify all processes in chain implement proper `execute()` method
- **Pipeline synchronization issues**: Ensure proper timing coordination between concurrent unit operations
- **Korean encoding errors**: Use UTF-8 encoding for Korean text processing

### Debugging
- Enable detailed logging with `LogContext` from `src.utils.log_util`
- Check resource utilization with `resource_manager.get_statistics()`
- Monitor process execution flow through console outputs (extensive Korean language logging is built-in)
- Use simulation time analysis to verify pipeline timing vs sequential execution