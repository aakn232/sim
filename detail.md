## **🎯 온톨로지 기반 시뮬레이션 자동 생성 시스템: 설계 및 실행 계획**

### **🏛️ 시스템 아키텍처 제안**

제안하는 시스템 아키텍처는 요청하신 내용을 바탕으로, 각 모듈의 역할을 명확히 하고 데이터 흐름을 구체화한 것입니다.

1. Input Source (BOM, 라우팅 등)
(JSON/YAML 파일)
  │
  └───> 2. Input Handler & Ontology Populator
       (입력 데이터 파싱 및 온톨로지 인스턴스화)
         │
         ▼
3. Manufacturing Ontology (지식 베이스)
(OWL 파일, Classes & Properties)
  │
  ├───> 4. SWRL Inference Engine (추론 엔진 with Pellet)
  │        (SWRL 규칙 적용하여 공정 순서, 자원 할당 등 추론)
  │            │
  │            ▼
  └───< 5. Inferred Knowledge (추론된 사실)
       (e.g., precedes(ProcessA, ProcessB), hasResource(ProcessA, Machine1))
         │
         ▼
6. Simulation Scenario Generator (시나리오 자동 생성기)
(추론된 사실을 SimPy 객체로 변환)
  │
  └───> 7. Generated SimPy Scenario
       (ProcessChain, Resource 할당 등)
         │
         ▼
8. SimPy Simulation Engine (시뮬레이션 실행)
  │
  └───> 9. Simulation Results & Visualization
       (시뮬레이션 결과 분석 및 시각화)

이 구조는 각 단계의 역할을 명확히 분리하여 개발 및 유지보수를 용이하게 합니다. 이제 역방향 설계 각 단계별 세부 계획을 설명하겠습니다.

---

### **1️⃣ 단계: 시뮬레이션 필요 요소 분석 (Scenario → 필요 정보 추출)**

scenario 폴더의 코드를 분석하여 SimPy 시뮬레이션을 구성하는 데 필요한 핵심 정보들을 체계적으로 정리했습니다. 이 정보들이 바로 **온톨로지 추론을 통해 최종적으로 생성해야 할 목표 데이터**입니다.

#### **simulation_requirements.md**

Markdown

# 시뮬레이션 자동 생성을 위한 필수 구성 요소

## 1. 자원 (Resources)
- **개별 자원 정의**: 각 자원은 고유 ID, 이름, 타입을 가져야 합니다.
  - **Machine**: `capacity`, `processing_time`, 고장률 관련 파라미터.
  - **Transport**: `capacity`, `transport_speed`, `transport_type` (AGV, Conveyor).
  - **Buffer**: `capacity`, `policy` (FIFO/LIFO).
  - **Product**: 원자재, 반제품, 완제품 구분.

## 2. 공정 (Processes)
- **개별 공정 정의**: 각 공정은 고유 ID, 이름, 타입을 가집니다. (e.g., `ManufacturingProcess`, `AssemblyProcess`).
- **공정 파라미터**:
  - `processing_time` 또는 `loading/transport/unloading_time`.
  - **자원 할당**: 어떤 `Machine` 또는 `Worker`를 사용하는지에 대한 명확한 연결.
- **자원 소모 및 생산**:
  - **Input Resources**: 공정이 시작될 때 필요한 자원의 종류와 양.
  - **Output Resources**: 공정이 완료될 때 생산되는 자원의 종류와 양.
- **버퍼 매핑 (Buffer Mapping)**:
  - **Input Buffer**: 어떤 버퍼에서 자원을 가져올지 (`add_input_buffer_mapping`).
  - **Output Buffer**: 완료된 제품을 어떤 버퍼에 저장할지 (`add_output_buffer_mapping`).

## 3. 워크플로우 (Workflow)
- **공정 순서 (Process Sequence)**: 공정들이 어떤 순서로 연결되는지에 대한 정보 (`ProcessChain` 또는 `>>` 연산자).
- **병렬 처리 (Parallel Processing)**: 어떤 공정들이 동시에 실행될 수 있는지 (`MultiProcessGroup` 또는 `&` 연산자).
- **라인 구성**: 전체 공정이 몇 개의 생산 라인으로 구성되는지.

## 4. 공급망 및 운영 (Supply Chain & Operations)
- **자재 공급**: 어떤 자재가, 어떤 버퍼에, 어떤 조건(e.g., 임계값 기반)으로 공급되어야 하는지.
- **주문 생성**: 시뮬레이션 시작 시 어떤 제품을, 어떤 간격으로 생산 요청할지.

---

### **2️⃣ 단계: SWRL 규칙 설계 (필요 정보 → SWRL 규칙)**

simulation_requirements.md에서 도출된 정보들을 추론하기 위해 swrl_rules.pdf의 규칙들을 선별하고, 시뮬레이션 프레임워크에 맞게 구체화했습니다.

#### **주요 SWRL 규칙 설계 (선별 및 수정)**

| 목표 정보 | 관련 SWRL 규칙 (PDF) | 시뮬레이션 적용 방안 |
| :---- | :---- | :---- |
| **공정 순서** | 규칙 34, 41, 43 | produces(?p1, ?item) ∧ consumes(?p2, ?item) → precedes(?p1, ?p2) 와 같이 제품의 흐름을 기반으로 ProcessChain 구성을 위한 공정 순서를 추론합니다. |
| **자원 할당** | 규칙 1, 12, 13 | requiresCapability(?op, ?cap) ∧ hasCapability(?m, ?cap) ∧ hasStatus(?m, "Available") → assignResource(?op, ?m) 규칙을 사용하여 특정 공정에 가장 적합한 Machine을 할당합니다. |
| **버퍼 매핑** | (신규 정의 필요) | precedes(?p1, ?p2) ∧ produces(?p1, ?item) ∧ hasIntermediateBuffer(?b) → storeOutput(?p1, ?b) ∧ consumeInput(?p2, ?b) 와 같이 공정과 공정 사이에 버퍼를 자동으로 매핑하는 규칙을 정의합니다. |
| **운송 필요성** | 규칙 33, 303 | precedes(?p1, ?p2) ∧ needsTransport(?item, ?loc1, ?loc2) → requiresTransport(?item) 규칙을 사용하여 공정 간 자재 이동이 필요할 때 TransportProcess를 생성하도록 추론합니다. |

---

### **3️⃣ 단계: 일반화된 제조 온톨로지 설계**

시나리오 코드와 SWRL 규칙을 바탕으로, 냉장고뿐만 아니라 다양한 제조업에 적용할 수 있는 일반화된 온톨로지 구조를 설계했습니다.

#### **manufacturing_ontology.owl 핵심 구조**

* **Classes (클래스)**  
  * ManufacturingEntity  
    * Process: ManufacturingProcess, AssemblyProcess, TransportProcess, QualityControlProcess 등.  
    * Resource: Machine, Worker, Transport, Buffer, Tool 등.  
    * Product: RawMaterial, SemiFinishedProduct, FinishedProduct.  
* **Object Properties (객체 프로퍼티)**  
  * hasInput, hasOutput: (Domain: Process, Range: Product) \- 공정의 입출력 관계.  
  * precedes: (Domain: Process, Range: Process) \- 공정의 선후 관계.  
  * usesResource: (Domain: Process, Range: Resource) \- 공정이 사용하는 자원.  
  * isStoredIn: (Domain: Product, Range: Buffer) \- 제품이 저장되는 버퍼.  
* **Data Properties (데이터 프로퍼티)**  
  * hasProcessingTime: (Domain: Process, Range: float) \- 처리 시간.  
  * hasCapacity: (Domain: Resource, Range: int) \- 자원의 용량.  
  * hasSpeed: (Domain: Transport, Range: float) \- 운송 속도.

---

### **4️⃣ 단계: Input Source 설계 및 핸들러 개발 계획**

표준화된 입력 데이터를 처리하고 온톨로지를 자동으로 채울 수 있도록 **Input Source(JSON 형식)**와 이를 처리할 **InputHandler** 개발 계획을 수립했습니다.


#### **input_scenario.json (Input Source 예시)**

JSON

{
  "product_bom": {
    "final_refrigerator": {
      "quantity": 1,
      "components": {
        "door_shell": {
          "quantity": 1,
          "components": {
            "side_panel": 1, "back_panel": 1, "top_cover": 1, "top_support": 1
          }
        },
        "main_body": 1, "hinge": 2, "functional_part": 1
      }
    }
  },
  "routing": {
    "side_panel": ["Blanking", "Drawing", "Piercing"],
    "door_shell": ["DoorAssembly", "FoamFilling"],
    "final_refrigerator": ["MainAssembly", "HingeInstallation", "DoorInstallation", "FuncPartsInstallation", "Finishing", "Inspection"]
  },
  "process_specs": {
    "Blanking": { "processing_time": 10, "required_machine_type": "PressMachine" },
    "Drawing": { "processing_time": 15, "required_machine_type": "PressMachine" }
  },
  "available_resources": {
    "machines": [
      { "id": "PRESS_M1", "type": "PressMachine", "capacity": 1 },
      { "id": "ASSEMBLY_R1", "type": "AssemblyRobot", "capacity": 1 }
    ],
    "buffers": [
      { "id": "BUFFER1_L1", "capacity": 25 }
    ]
  },
  "production_plan": {
    "target_product": "final_refrigerator",
    "lines": 4,
    "order_interval": 10
  }
}

#### **input_handler.py 개발 계획**

Python

# src/onto/input_handler.py

import json
from .manufacturing_ontology import ManufacturingOntology

class InputHandler:
  def __init__(self, ontology: ManufacturingOntology):
    self.ontology = ontology

  def load_from_json(self, json_file_path: str):
    """JSON 파일을 로드하여 온톨로지 인스턴스를 생성합니다."""
    with open(json_file_path, 'r', encoding='utf-8') as f:
      data = json.load(f)

    self._create_products_from_bom(data['product_bom'])
    self._create_processes_from_routing(data['routing'], data['process_specs'])
    self._create_resources(data['available_resources'])
    # ... 기타 필요한 인스턴스 생성 로직

  def _create_products_from_bom(self, bom: dict):
    # BOM을 재귀적으로 파싱하여 Product 클래스의 인스턴스 생성
    # hasComponent 관계 설정
    pass

  def _create_processes_from_routing(self, routing: dict, specs: dict):
    # 라우팅 정보를 기반으로 Process 클래스의 인스턴스 생성
    # hasProcessingTime 등 데이터 프로퍼티 설정
    pass

  def _create_resources(self, resources: dict):
    # 가용 자원 정보를 기반으로 Machine, Buffer 등 리소스 인스턴스 생성
    pass

