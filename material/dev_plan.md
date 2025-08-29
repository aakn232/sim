# 온톨로지 기반 제조 시뮬레이션 자동 생성 시스템 개발 계획서

📊 **시스템 파이프라인**: [System_Architecture.md](./system_pipeline.md)

## 🎯 핵심 개념: 시뮬레이션 자동 생성의 의미

### 시스템의 본질적 구분

**❌ 이 시스템이 하는 것 (절대 아님):**
- SimPy 코드 자동 생성
- 파이썬 스크립트 파일 생성
- 하드코딩된 시뮬레이션 코드 작성

**✅ 이 시스템이 하는 것 (진정한 목표):**
- **시뮬레이션 실행 객체 자동 생성** → 즉시 실행 가능한 Process, Resource, Workflow 객체 인스턴스 생성
- **자동 시뮬레이션 실행** → 생성된 객체들로 SimPy 시뮬레이션이 자동으로 진행됨
- **시뮬레이션 결과 자동 도출** → 별도의 코딩 없이 최종 결과물 획득

### 핵심 차이점 이해

| 구분 | 기존 방식 | 새로운 방식 (이 시스템) |
|------|----------|------------- q---------|
| **코드 생성** | ❌ SimPy 코드 수동 작성 | ❌ 코드 생성 없음 |
| **객체 생성** | ❌ 하드코딩된 객체 생성 | ✅ **온톨로지 기반 자동 객체 생성** |
| **실행 방식** | ❌ 수동 실행 | ✅ **자동 실행** |
| **결과 획득** | ❌ 코드 실행 후 결과 확인 | ✅ **시스템이 자동으로 결과 도출** |

**🎯 결론**: 이 시스템은 "코드 생성"이 아니라 "**시뮬레이션 실행의 완전 자동화**"를 목표로 합니다.

## 📋 프로젝트 개요

### 목표
기존의 하드코딩된 SimPy 시뮬레이션과 동일한 결과를 도출하는 온톨로지와 SWRL 규칙 기반 **시뮬레이션 객체 자동 생성** 시스템 구축

**⚠️ 중요**: 이 시스템은 SimPy 코드를 자동 생성하는 것이 아니라, **시뮬레이션 실행에 필요한 객체들(Process, Resource, Workflow 등)을 자동으로 생성**하는 시스템입니다.

### 핵심 기술 스택
- **온톨로지**: OWL (Web Ontology Language) + Owlready2
- **추론 엔진**: Pellet Reasoner + SWRL (Semantic Web Rule Language)
- **시뮬레이션**: SimPy (Discrete Event Simulation)
- **입력 처리**: JSON/YAML 파싱

### 구현 모듈 구조 (역방향 설계 기반)
```
onto_scenario/
├── ontology/
│   ├── manufacturing_ontology.py    # 제조 도메인 일반화 온톨로지
│   ├── swrl_rules.py               # 시뮬레이션 생성 전용 SWRL 규칙
│   └── reasoning_engine.py         # Pellet 추론기 + SWRL 규칙 적용 + 추론 결과 추출
├── input_handler/
│   ├── json_parser.py              # 표준화된 JSON/YAML 입력 파싱
│   ├── ontology_populator.py       # 온톨로지 인스턴스 자동 생성
│   ├── data_validator.py           # 입력 데이터 무결성 검증
│   └── bom_processor.py            # BOM 및 라우팅 정보 처리
├── simulation_objects/
│   ├── object_generator.py         # 시뮬레이션 실행 객체 직접 생성 (SimPy 코드 생성 아님)
│   ├── process_mapper.py           # 온톨로지 공정 → 실행 가능한 Process 객체 매핑
│   ├── resource_mapper.py          # 온톨로지 자원 → 실행 가능한 Resource 객체 매핑
│   └── workflow_mapper.py          # 온톨로지 워크플로우 → 실행 가능한 Flow 구조 매핑
├── integration/
│   ├── framework_adapter.py        # 기존 src/ 프레임워크와의 호환성 보장
│   ├── parameter_mapper.py         # 온톨로지 속성 → 시뮬레이션 파라미터 변환
│   └── execution_engine.py         # 생성된 시뮬레이션 객체로 직접 실행
└── validation/
    ├── result_comparator.py        # 기존 scenario.py 결과 비교 검증
    ├── consistency_checker.py      # 온톨로지 논리적 일관성 및 SWRL 규칙 검증
    └── performance_analyzer.py     # 시뮬레이션 성능 분석
```

### 온톨로지 기반 시뮬레이션 실행 파이프라인
```
1. Input Layer
입력 소스 (JSON/YAML) → Input Handler

2. Knowledge & Reasoning Layer
Input Handler → Manufacturing Ontology
SWRL Rule Set + Manufacturing Ontology → SWRL Inference Engine

3. Simulation Object Generation Layer (SimPy 코드 생성이 아님)
SWRL Inference Engine → Simulation Object Generator
    ├── Process Mapper → 실행 가능한 Process 객체 인스턴스 ⭐
    ├── Resource Mapper → 실행 가능한 Resource 객체 인스턴스 ⭐
    └── Workflow Mapper → 실행 가능한 Flow 구조 객체 ⭐

4. Direct Simulation Execution Layer (자동 실행)
생성된 SimPy 객체들 → SimPy Simulation Engine → 자동으로 시뮬레이션 진행 → 결과 자동 도출

5. Validation & Analysis Layer
자동 도출된 시뮬레이션 결과 → Result Comparator + Performance Analyzer → Consistency Checker → Final Validation Report
```

**🎯 파이프라인 핵심**: 코드 생성 없이 **객체 생성 → 자동 실행 → 결과 도출**의 완전 자동화

### 핵심 모듈별 역할 및 책임

**1. ontology/ (지식 베이스 및 추론 엔진 계층)**
- `manufacturing_ontology.py`: 제조 도메인 일반화 온톨로지 구조 정의
- `swrl_rules.py`: 시뮬레이션 자동 생성을 위한 전용 SWRL 규칙 집합
- `reasoning_engine.py`: Pellet 추론기 연동 + SWRL 규칙 적용 + 추론 결과 추출

**2. input_handler/ (입력 처리 계층)**
- `json_parser.py`: 표준화된 JSON/YAML 입력 형식 파싱
- `ontology_populator.py`: 입력 데이터를 온톨로지 인스턴스로 자동 변환
- `data_validator.py`: 입력 데이터의 완전성 및 일관성 검증

**3. simulation_objects/ (시뮬레이션 객체 생성 계층)**
- `object_generator.py`: 추론 결과를 바탕으로 실행 가능한 시뮬레이션 객체 직접 생성 (SimPy 코드 생성 아님)
- `process_mapper.py`: 온톨로지 공정을 실행 가능한 Process 객체로 변환
- `resource_mapper.py`: 온톨로지 자원을 실행 가능한 Resource 객체로 변환
- `workflow_mapper.py`: 온톨로지 워크플로우를 실행 가능한 Flow 구조로 변환

**4. integration/ (통합 실행 계층)**
- `framework_adapter.py`: 기존 src/ 프레임워크와의 호환성 보장
- `execution_engine.py`: 생성된 시뮬레이션 객체로 직접 실행 및 모니터링

**5. validation/ (검증 및 품질 보장 계층)**
- `result_comparator.py`: 기존 scenario.py와의 결과 동등성 검증
- `consistency_checker.py`: 온톨로지 논리적 일관성 및 SWRL 규칙 검증

## 🎯 개발 로드맵

### Phase 1: 시뮬레이션 요구사항 분석 → 완료
**목표**: 기존 scenario 폴더의 코드 분석을 통해 시뮬레이션 구성에 필요한 핵심 정보 파악

📄 **상세 분석 내용**: [simulation_requirements.md](./simulation_requirements.md)

기존 냉장고 제조 시뮬레이션 코드를 체계적으로 분석하여 온톨로지 기반 자동 생성에 필요한 핵심 구성 요소들을 파악했습니다. 총 13종의 제품, 24개의 제조 공정, 82개의 자원, 52개의 운송 프로세스 등 시뮬레이션의 모든 요소를 상세하게 분석하여 정리했습니다.

### Phase 2: SWRL 규칙 분석 및 매핑 → 완료
**목표**: 119개 SWRL 규칙 중 시뮬레이션 자동 생성에 활용 가능한 규칙 선별 및 분류

📄 **상세 분석 내용**: [SWRL_Rules_for_Simulation.md](./SWRL_Rules_for_Simulation.md)

기존의 119개 SWRL 규칙을 분석하여 시뮬레이션 자동 생성에 필요한 20개의 핵심 규칙을 선별했습니다. 기존 8개 규칙과 시뮬레이션 특화 12개 신규 규칙으로 구성되어 있으며, 공정 순서 추론, 자원 할당, 운송 통합, 파이프라인 워크플로우 등 시뮬레이션의 모든 측면을 다룹니다.

### Phase 3: 제조 온톨로지 설계 및 구현
**목표**: 시뮬레이션 자동 생성을 위해 Owlready2를 활용한 포괄적인 온톨로지 구현

#### 온톨로지 클래스 계층구조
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

#### 핵심 프로퍼티 (관계)
- **hasInput/hasOutput**: 공정의 입출력 관계
- **requiresResource**: 공정-자원 할당 관계
- **followedBy**: 공정 순서 관계
- **processingTime**: 공정 시간 속성
- **capacity**: 자원 용량 속성

### Phase 4: SWRL 규칙 적용 및 추론
**목표**: Owlready2를 활용한 Pellet 추론기를 통한 SWRL 규칙 적용으로 시뮬레이션 공정 정보를 자동 추출

#### 역방향 설계 기반 SWRL 규칙 선별 및 적용
기존 `scenario/` 폴더의 하드코딩된 시뮬레이션 코드를 역방향으로 분석하여 시뮬레이션 생성에 필요한 핵심 정보를 파악하고, 이를 추출하기 위한 SWRL 규칙을 선별/수정/추가합니다.

**⚠️ 중요**: SWRL 규칙 적용 시 정의되지 않은 property나 class가 필요하다면 즉시 온톨로지에 추가 정의해야 합니다. 이는 추론 시스템의 논리적 완전성과 **시뮬레이션 객체 생성**의 정확성을 보장하기 위한 필수 요구사항입니다.

**💡 핵심 개념**: 이 시스템은 SimPy 코드를 자동으로 작성하는 것이 아니라, **온톨로지 추론 결과를 바탕으로 시뮬레이션 실행에 필요한 객체들을 동적으로 생성**하는 시스템입니다.

**🎯 구체적 목표**:
- **코드 생성 ❌** → **객체 생성 ✅**
- **수동 코딩 ❌** → **자동 실행 ✅**
- **하드코딩 ❌** → **지능적 생성 ✅**

**📋 최종 결과물**: JSON 입력만으로 **즉시 실행 가능한 시뮬레이션 객체들이 자동 생성**되어 **시뮬레이션이 바로 진행**되고 **결과가 자동으로 도출**되는 시스템

#### 주요 작업 내용
1. **Scenario 분석 및 요구사항 도출**
   - `scenario/scenario.py`, `scenario/scenario_processes.py`, `scenario/scenario_resources.py` 분석
   - 시뮬레이션 실행에 필요한 공정 순서, 자원 할당, 워크플로우 구조 파악
   - 공정별 처리 시간, 자원 용량, 버퍼 관리 등 구체적 파라미터 요구사항 정의

2. **SWRL 규칙 검토 및 적합성 평가**
   - `SWRL_Rules_for_Simulation.md` 및 `swrl_rules.pdf` 참조
   - 기존 119개 SWRL 규칙 중 시뮬레이션 자동 생성에 활용 가능한 규칙 선별
   - 각 규칙의 기능이 SimPy 시뮬레이션 프레임워크와 호환되는지 리서치 및 검증

3. **시뮬레이션 특화 SWRL 규칙 설계**
   - 공정 순서 추론 규칙 (ProcessSequence)
   - 자원 할당 및 용량 관리 규칙 (ResourceAllocation)
   - 워크플로우 연결 규칙 (WorkflowConnection)
   - 버퍼 및 재고 관리 규칙 (BufferManagement)
   - 운송 및 이동 경로 규칙 (TransportRouting)

#### 고려사항
- 공정 구현에 필요한 규칙을 적용해야 함
- SWRL 규칙은 반드시 **시뮬레이션 객체 생성**의 정확성과 일관성을 보장해야 함
- Pellet 추론기를 통한 규칙 적용 시 성능 및 정확성 검증 필요
- 자체 구현된 추론 로직 사용 금지 (SWRL + Pellet 추론기만 사용)

**💡 핵심 차이점**:
- **기존 방식**: SimPy 코드를 수동으로 작성하여 시뮬레이션 구성
- **새로운 방식**: 온톨로지 추론을 통해 **시뮬레이션 실행 객체를 자동 생성**하여 즉시 실행

#### 세부 작업 분해
- **Day 1-2**: Scenario 코드 분석 및 시뮬레이션 요구사항 명세서 작성
- **Day 3-4**: SWRL 규칙 검토 및 시뮬레이션 적합성 평가 보고서 작성
- **Day 5-6**: 시뮬레이션 특화 SWRL 규칙 설계 및 구현
  - **중요**: 규칙 적용 시 필요한 property/class 즉시 온톨로지에 추가 정의
  - **검증**: 모든 SWRL 규칙이 온톨로지 스키마와 완전히 호환되는지 확인
- **Day 7**: Pellet 추론기 통합 및 기본 추론 테스트
- **Day 8-9**: 추론 결과 검증 및 시뮬레이션 정보 추출 로직 구현
- **Day 10**: Phase 4 완료 및 Phase 5 연계 검증

### Phase 5: JSON 입력 형식 및 Input Handler 설계
**목표**: 표준화된 입력 데이터 형식 정의 및 온톨로지 인스턴스화 모듈 개발
**고려사항**: 공정 구현을 위한 정보가 모두 있어야 함

#### JSON 입력 형식 예시
```json
{
  "products": [
    {
      "id": "steel_sheet",
      "name": "Steel Sheet",
      "type": "raw_material",
      "specifications": {"thickness": "2mm", "material": "stainless_steel"}
    }
  ],
  "processes": [
    {
      "id": "blanking_01",
      "name": "Steel Blanking",
      "type": "manufacturing_process",
      "processing_time": 10.0,
      "input_products": ["steel_sheet"],
      "output_products": ["blanked_panel"],
      "required_resources": ["press_machine"]
    }
  ],
  "resources": [
    {
      "id": "press_machine",
      "name": "Hydraulic Press",
      "type": "machine",
      "capacity": 1,
      "failure_rate": 0.01
    }
  ],
  "workflow": {
    "lines": 4,
    "processes_per_line": ["blanking", "drawing", "piercing"],
    "pipeline_enabled": true
  }
}
```

#### Input Handler 구현 계획
- JSON 파싱 및 검증
- 온톨로지 인스턴스 자동 생성
- 관계(프로퍼티) 자동 할당
- 데이터 무결성 검사

### Phase 6: 기존 프레임워크와의 통합 어댑터 구현
**목표**: 추론된 지식을 바탕으로 기존 `src/` 시뮬레이션 프레임워크와 연동하는 어댑터 시스템 개발

#### 통합 어댑터 구성 요소
1. **프레임워크 어댑터**
   - 온톨로지 인스턴스 → 기존 프레임워크 객체 변환
   - 기존 `src/Processes/`, `src/Resource/`, `src/Flow/` 클래스 활용
   - 시뮬레이션 환경 구성 및 설정

2. **파라미터 매핑 엔진**
   - 온톨로지 속성값 → 시뮬레이션 파라미터 변환
   - SWRL 추론 결과 → 실행 로직 매핑
   - 관계 정보 → 워크플로우 연결 구조 생성

3. **워크플로우 생성기**
   - 온톨로지 공정 순서 → `ProcessChain` 변환
   - 병렬 처리 및 파이프라인 워크플로우 구성
   - 기존 프레임워크의 `SimulationEngine` 활용

### Phase 7: 시스템 통합 및 테스트
**목표**: 전체 파이프라인 통합 및 종합적인 시스템 검증

#### 테스트 시나리오
1. **기능 테스트**
   - JSON 입력 → 온톨로지 인스턴스화 검증
   - SWRL 규칙 추론 결과 검증
   - 자동 생성된 시뮬레이션 실행 검증

2. **성능 테스트**
   - '대규모 제조 데이터 처리 성능, 추론 엔진 응답 시간, 메모리 사용량 최적화' 와같은 성능 테스트 필요 없음

3. **정확성 테스트**
   - 기존 scenario.py와 결과 비교
   - 생성된 시뮬레이션의 논리적 일관성
   - 제조 도메인 지식 반영 정도

### Phase 8: 문서화 및 최적화
**목표**: 시스템 문서 작성 및 성능 최적화

## 🛠 기술적 구현 세부사항

### 1. 온톨로지 구현 방식
```python
from owlready2 import *

# 온톨로지 네임스페이스 생성
manufacturing = get_ontology("http://example.org/manufacturing.owl")

with manufacturing:
    class ManufacturingEntity(Thing): pass
    class Process(ManufacturingEntity): pass
    class Resource(ManufacturingEntity): pass

    # 프로퍼티 정의
    class hasInput(Process >> Product): pass
    class hasOutput(Process >> Product): pass
    class processingTime(Process >> float): pass
```

### 2. SWRL 규칙 적용

⚠️ **중요 제약사항**: 추론 시스템은 반드시 **SWRL(Semantic Web Rule Language) 규칙**과 **Pellet 추론기**를 사용해야 하며, **파이썬으로 직접 구현하는 것은 절대 금지**됩니다. 이는 시맨틱 웹 표준의 일관성과 추론 결과의 신뢰성을 보장하기 위한 필수 요구사항입니다.

**🎯 SWRL 규칙의 최종 목적지**:
- **SimPy 코드 자동 생성 ❌**
- **시뮬레이션 실행 객체 자동 생성 ✅**
- **즉시 실행 가능한 Process, Resource, Workflow 객체 생성**

#### SWRL 규칙 적용 및 추론 구현 세부사항

**1. Owlready2 기반 SWRL 규칙 적용**
```python
from owlready2 import *

def apply_swrl_rules_to_simulation(ontology_instance, swrl_rules):
    """
    시뮬레이션 특화 SWRL 규칙을 온톨로지에 적용하고 Pellet 추론기 실행
    """
    with ontology_instance:
        # 시뮬레이션 특화 SWRL 규칙 추가
        for rule_name, rule_text in swrl_rules.items():
            ontology_instance.add_swrl_rule(rule_text, rule_name)

        # Pellet 추론기 실행 (속성값 추론 포함)
        sync_reasoner_pellet(infer_property_values=True,
                           infer_data_property_values=True)

        # 추론 결과 추출
        simulation_info = extract_simulation_info_from_ontology(ontology_instance)

    return simulation_info
```

**2. 시뮬레이션 객체 생성 정보 추출 함수**
```python
def extract_simulation_info_from_ontology(onto):
    """
    Pellet 추론 결과를 바탕으로 시뮬레이션 객체 생성에 필요한 구성 정보 추출
    """
    simulation_data = {
        'processes': [],
        'resources': [],
        'workflows': [],
        'buffers': []
    }

    # 공정 정보 추출
    for process in onto.Process.instances():
        process_info = {
            'id': process.id,
            'name': process.name,
            'processing_time': process.processingTime,
            'inputs': [p.id for p in process.hasInput],
            'outputs': [p.id for p in process.hasOutput],
            'resources': [r.id for r in process.requiresResource]
        }
        simulation_data['processes'].append(process_info)

    # 자원 정보 추출
    for resource in onto.Resource.instances():
        resource_info = {
            'id': resource.id,
            'name': resource.name,
            'capacity': resource.capacity,
            'type': resource.resourceType
        }
        simulation_data['resources'].append(resource_info)

    # 워크플로우 정보 추출 (추론된 순서 기반)
    workflow_chains = extract_workflow_chains(onto)
    simulation_data['workflows'] = workflow_chains

    return simulation_data
```

**3. Pellet 추론기 실행 및 결과 검증**
```python
def run_pellet_reasoning_with_validation(onto):
    """
    Pellet 추론기 실행 및 결과의 시뮬레이션 적합성 검증
    """
    try:
        # 추론 실행
        sync_reasoner_pellet(onto,
                           infer_property_values=True,
                           infer_data_property_values=True)

        # 추론 결과 검증
        validation_result = validate_inference_results(onto)

        if not validation_result['is_valid']:
            raise ValueError(f"추론 결과 검증 실패: {validation_result['errors']}")

        return True

    except Exception as e:
        print(f"Pellet 추론기 실행 오류: {e}")
        return False
```

#### Pellet 추론기 구현 세부사항

1. **Owlready2 Pellet 추론기 연동**
   ```python
   from owlready2 import sync_reasoner_pellet

   # Pellet 추론기 설정
   self.reasoner = sync_reasoner_pellet
   ```

2. **SWRL 규칙 자동 적용**
   ```python
   def _apply_swrl_rules_to_ontology(self):
       # 모든 SWRL 규칙을 온톨로지에 자동 추가
       for rule_name, rule_info in self.swrl_rules.rules.items():
           swrl_text = rule_info["swrl_text"]
           self._add_swrl_rule(swrl_text, rule_name)
   ```

3. **Pellet 추론기 실행**
   ```python
   def _run_pellet_reasoning(self):
       # Pellet 추론기 실행
       self.reasoner(self.onto,
                     infer_property_values=True,
                     infer_data_property_values=True)
   ```

4. **추론 결과 자동 추출**
   ```python
   def _extract_inference_results(self):
       # Pellet 추론 결과를 카테고리별로 자동 분류
       self._extract_process_sequences(categorized)
       self._extract_resource_allocations(categorized)
       self._extract_buffer_mappings(categorized)
   ```

### 3. 기존 프레임워크 활용 및 어댑터 패턴

**🎯 어댑터 패턴의 핵심 역할**:
- **온톨로지 추론 결과를 실행 가능한 시뮬레이션 객체로 변환**
- **코드 생성 없이 객체 생성으로 자동 실행 환경 구축**
- **기존 프레임워크의 Process, Resource, Workflow 클래스를 활용한 즉시 실행**

```python
class FrameworkAdapter:
    """온톨로지 추론 결과를 실행 가능한 시뮬레이션 객체로 자동 변환하는 어댑터"""

    def create_process_from_ontology(self, process_instance):
        """온톨로지 공정 인스턴스를 즉시 실행 가능한 BaseProcess 객체로 변환"""
        # 코드 생성 아님: 실행 가능한 객체 인스턴스 생성
        if process_instance.type == "ManufacturingProcess":
            return ManufacturingProcess(  # 실행 가능한 객체 반환
                env=self.env,
                process_id=process_instance.id,
                process_name=process_instance.name,
                processing_time=process_instance.processingTime,
                # ... 기타 속성들
            )

    def create_workflow_from_ontology(self, workflow_instance):
        """온톨로지 워크플로우를 즉시 실행 가능한 ProcessChain으로 변환"""
        processes = []
        for process_info in workflow_instance.processSequence:
            process = self.create_process_from_ontology(process_info)  # 객체 생성
            processes.append(process)

        return ProcessChain(processes)  # 실행 가능한 워크플로우 객체 반환

    def auto_execute_simulation(self, ontology_data):
        """최종 목표: JSON 입력만으로 완전 자동화된 시뮬레이션 실행"""
        # 1. 온톨로지 추론 → 시뮬레이션 객체 생성
        simulation_objects = self.create_simulation_objects_from_ontology(ontology_data)

        # 2. 자동 실행 → 결과 자동 도출
        results = self.run_simulation_automatically(simulation_objects)

        return results  # 별도의 코딩 없이 결과 획득
```

#### 중요 제약사항
- **SWRL 규칙만 사용**: 자체 구현된 추론 로직 사용 금지
- **Pellet 추론기 필수**: Owlready2의 `sync_reasoner_pellet` 함수만 사용
- **논리적 무결성 보장**: 추론 결과의 정확성과 완전성 검증 필수
- **시뮬레이션 호환성**: 추론된 정보가 SimPy 프레임워크에서 직접 사용 가능해야 함
- **온톨로지 완전성**: SWRL 규칙에 필요한 모든 property와 class가 온톨로지에 정의되어야 함
- **동적 확장**: 규칙 적용 시 누락된 요소 즉시 온톨로지에 추가 정의

## 📊 검증 및 품질 보장

### 검증 전략

#### 1. 단계별 검증
- 각 Phase 완료 시 독립적인 유닛 테스트 실행
- 이전 단계와의 통합 테스트 수행
- 기존 scenario.py와의 부분 비교 검증

#### 2. 통합 검증 (최종 검증)
- **기존 scenario.py 대비 완전한 결과 동등성 검증**:
  - 동일한 입력 조건에서 시뮬레이션 실행
  - 모든 생산량, 처리 시간 등 수치적 비교
  - 공정별 실행 순서 및 타이밍 정확성 검증
- **결과 차이 발생 시 즉시 원인 분석 및 수정**:
  - 어떤 부분에서든 차이가 발견되면 시스템 전체 재검토
  - 온톨로지 규칙, 추론 로직, 시뮬레이션 실행 과정 전면 점검

### 품질 보장 체계

#### 1. 온톨로지 검증
- **논리적 일관성**: Pellet 추론기를 통한 모순 검출
- **스키마 완전성**: SWRL 규칙에 필요한 모든 요소 정의 검증
- **추론 정확성**: 추론 결과의 시뮬레이션 적합성 검증

#### 2. 시뮬레이션 검증
- **객체 생성 정확성**: 생성된 객체의 속성 및 관계 검증
- **실행 결과 일치성**: 기존 시스템과의 결과 비교

## 📈 예상 성과 및 기대 효과

### 1. 개발 생산성 향상
- 하드코딩된 시뮬레이션 → 온톨로지 기반 실행으로 개발 시간 80% 단축
- 제조 도메인 지식의 재사용성 극대화
- 시뮬레이션 시나리오 변경 시 즉시 반영 가능

### 2. 논리적 일관성 보장
- Pellet 추론기를 통한 논리적 모순 사전 탐지
- SWRL 규칙 기반 자동 검증
- 제조 도메인 제약조건 자동 적용

### 3. 확장성 및 유지보수성
- 새로운 제조 공정 추가 시 온톨로지 확장만으로 대응
- 규칙 기반 추론으로 복잡한 제조 로직 단순화
- 도메인 전문가와 개발자 간 지식 공유 체계 구축

## 🚨 위험 요소 및 대응 방안

### 1. 기술적 위험
- **SWRL 규칙 복잡성**: 단계별 규칙 적용 및 검증 체계 구축
- **Owlready2 호환성**: 버전 호환성 테스트 및 대안 라이브러리 검토

### 2. 설계 위험
- **온톨로지 설계 복잡도**: 점진적 확장 방식 채택
- **추론 결과 정확성**: 기존 시나리오와 지속적 비교 검증
- **시뮬레이션 실행 품질**: 온톨로지 기반 접근으로 일관성 확보

### 3. 프로젝트 위험
- **일정 지연**: 각 Phase별 핵심 기능 우선 구현
- **요구사항 변경**: 유연한 온톨로지 구조로 변경 대응력 확보

## 🎯 성공 기준

### Critical Success Factor (최우선 요구사항)

**절대적 요구사항**: 온톨로지 기반 시뮬레이션 실행 시스템이 기존 `scenario/scenario.py`와 **동일한 시뮬레이션 결과**를 도출해야 함

- **시뮬레이션 결과 동등성**: 생산량, 처리 시간 등 모든 시뮬레이션 출력값이 기존 scenario와 정확히 일치
- **논리적 동등성**: 공정 순서, 자원 할당, 워크플로우 실행 로직이 기존 scenario와 완전히 동일
- **결과 부족 또는 차이 발생 시 시스템 실패로 간주**: 일부라도 다른 결과가 나오면 전체 시스템을 재검토해야 함

### 세부 성공 기준

1. **기능적 성공 기준**
   - 기존 scenario.py와 동일한 시뮬레이션 결과 생성 ✅ **최우선 목표**
   - **JSON 입력 → 온톨로지 추론 → 시뮬레이션 객체 자동 생성 → 자동 실행 → 결과 자동 도출** ⭐
   - **코드 생성 없이 완전 자동화된 시뮬레이션 실행 시스템 구현**

2. **성능적 성공 기준**
   - 추론 정확도 100%

3. **확장성 기준**
   - 새로운 제조 공정 타입 추가 시 < 1일 소요
   - 다른 제조 도메인 적용 가능성 확인

## 🔍 세부 구현 전략

### Phase별 상세 작업 분해

#### Phase 4 상세 작업 분해
- **Day 1-2**: Owlready2 기반 온톨로지 클래스 정의
- **Day 3**: SWRL 규칙 구현 및 통합
- **Day 4-5**: Pellet 추론기 인터페이스 및 추론 로직 구현

#### Phase 5 상세 작업 분해
- **Day 1**: JSON 스키마 정의 및 검증 로직 구현
- **Day 2**: 온톨로지 인스턴스 생성 모듈 구현
- **Day 3**: 데이터 변환 및 매핑 알고리즘 구현

#### Phase 6 상세 작업 분해
- **Day 1-2**: 기존 프레임워크와의 통합 어댑터 구축
- **Day 3-4**: 온톨로지 → 시뮬레이션 파라미터 매핑 엔진 구현
- **Day 5-6**: 워크플로우 생성기 및 통합 테스트 시스템 구현
