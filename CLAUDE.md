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

### 3. Ontology System (`onto_scenario/`)
The ontology system implements the core innovation of the framework:
- **Manufacturing Ontology**: OWL classes for Process, Resource, Product hierarchies
- **SWRL Rules**: Logic rules for inferring process sequences, resource allocation, buffer mapping
- **Input Handler**: JSON/BOM parser that populates ontology instances
- **Reasoning Engine**: Pellet-based inference system
- **Code Generator**: Converts inferred knowledge to executable SimPy code

## Critical Development Principles

### 절대적 요구사항: 결과 동등성
온톨로지 기반으로 생성된 시뮬레이션은 기존 `scenario/scenario.py`와 **완전히 동일한 시뮬레이션 결과**를 도출해야 함:
- **시뮬레이션 결과 동등성**: 생산량, 처리 시간 등 모든 시뮬레이션 출력값이 기존 scenario와 정확히 일치
- **논리적 동등성**: 공정 순서, 자원 할당, 워크플로우 실행 로직이 기존 scenario와 완전히 동일

### SWRL 및 Pellet 추론기 필수 사용
- 모든 추론 로직은 **SWRL 규칙**과 **Pellet 추론기**를 통해서만 구현
- **파이썬으로 직접 추론 로직을 구현하는 것은 절대 금지**
- `sync_reasoner_pellet` 함수 사용 필수

### 온톨로지 클래스 계층구조
```
ManufacturingEntity (최상위)
├── Process (공정)
│   ├── ManufacturingProcess
│   ├── AssemblyProcess  
│   ├── TransportProcess
│   └── QualityControlProcess
├── Resource (자원)
│   ├── Machine
│   ├── Worker
│   ├── Transport
│   └── Buffer
├── Product (제품)
│   ├── RawMaterial
│   ├── SemiFinishedProduct
│   └── FinishedProduct
└── Workflow (워크플로우)
    ├── ProcessChain
    ├── ParallelGroup
    └── PipelineWorkflow
```

## Manufacturing Simulation Patterns

### 공정 타입별 분류
```python
# ✅ DO: 공정 타입별로 명확한 클래스 분리
class ManufacturingProcess(BaseProcess):
    """제조 공정: 원자재를 가공하여 반제품/완제품 생산"""
    def __init__(self, env, process_id, process_name, **kwargs):
        super().__init__(env, process_id, process_name, **kwargs)
        self.process_type = "manufacturing"

class AssemblyProcess(BaseProcess):
    """조립 공정: 여러 부품을 조립하여 완제품 생산"""
    def __init__(self, env, process_id, process_name, **kwargs):
        super().__init__(env, process_id, process_name, **kwargs)
        self.process_type = "assembly"
```

### 배치 처리 최적화
- 최적 배치 크기 기반 처리
- 설정 시간과 처리 시간 분리
- 대기 시간 최적화

### 품질 관리 시스템
```python
# ✅ DO: 체계적인 품질 검사
class QualityControlProcess(BaseProcess):
    def __init__(self, env, process_id, process_name, **kwargs):
        self.inspection_criteria = kwargs.get('inspection_criteria', {
            'dimensional_tolerance': 0.1,
            'surface_roughness': 1.6,
            'material_strength': 500
        })
```

### 병목 공정 모니터링
- 실시간 대기 시간 계산
- 자원 사용률 추적
- 동적 자원 할당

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

### 핵심 SWRL 규칙 예시
```python
# 공정 순서 추론 규칙
PROCESS_SEQUENCE_RULE = """
Process(?p1) ^ Process(?p2) ^ hasOutput(?p1, ?product) ^ hasInput(?p2, ?product) 
→ followedBy(?p1, ?p2)
"""

# 자원 할당 추론 규칙
RESOURCE_ALLOCATION_RULE = """
Process(?p) ^ requiresResource(?p, ?r) ^ hasCapacity(?r, ?cap) ^ lessThan(?load, ?cap)
→ canAllocate(?r, ?p)
"""
```

### Pellet 추론기 설정
```python
from owlready2 import sync_reasoner_pellet

def run_reasoning(self):
    """Pellet 추론기 실행"""
    self.reasoner(self.onto, 
                 infer_property_values=True, 
                 infer_data_property_values=True)
```

## 온톨로지 시뮬레이션 실행 검증

### 데이터 무결성 검증
```python
def validate_ontology_integrity(self, ontology_instance):
    """온톨로지 인스턴스의 데이터 무결성 검증"""
    processes = list(ontology_instance.search(type=Process))
    resources = list(ontology_instance.search(type=Resource))
    products = list(ontology_instance.search(type=Product))
    
    if not processes:
        return False, "프로세스 정보가 누락됨"
    if not resources:
        return False, "자원 정보가 누락됨"
    if not products:
        return False, "제품 정보가 누락됨"
```

### 시뮬레이션 결과 동등성 검증
- 기존 scenario.py 실행 결과와 온톨로지 기반 시뮬레이션 결과 비교
- 생산량, 처리 시간, 자원 사용률 등 모든 KPI 일치 여부 확인
- 공정별 실행 순서 및 타이밍 정확성 검증

## Task Master AI Instructions
**Import Task Master's development workflow commands and guidelines, treat as if import is in the main CLAUDE.md file.**
@./.taskmaster/CLAUDE.md

## File Organization Logic

- `/src`: Reusable simulation framework components
- `/scenario`: Reference implementation for development guidance  
- `/onto_scenario`: Ontology-based scenario generation system
- `planed.txt`, `detail.md`, `System_Architecture.md`: Planning and specification documents

When working on ontology components, ensure consistency with the existing SimPy framework patterns and maintain the ability to generate scenarios equivalent to the reference implementation in `/scenario`.

## Architecture Insights

The project represents a sophisticated attempt to bridge manufacturing domain knowledge with automated simulation generation. Key architectural decisions:

1. **Reverse Engineering Approach**: Starting from working scenarios to understand what information the ontology reasoning must produce
2. **Three-Layer Separation**: Clean separation between data input, knowledge reasoning, and simulation execution
3. **Semantic Web Technologies**: Using formal ontologies and logical reasoning rather than hardcoded rules
4. **SimPy Integration**: Leveraging discrete event simulation for realistic manufacturing modeling