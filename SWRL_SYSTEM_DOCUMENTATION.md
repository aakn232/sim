# SWRL 기반 제조공정 자동생성 시스템 문서

## 📋 목차

1. [시스템 개요](#시스템-개요)
2. [아키텍처](#아키텍처)
3. [모듈 상세 설명](#모듈-상세-설명)
4. [설치 및 실행](#설치-및-실행)
5. [사용 예제](#사용-예제)
6. [확장 방법](#확장-방법)
7. [문제 해결](#문제-해결)

---

## 🎯 시스템 개요

### 목적
기존의 하드코딩된 제조공정 정의를 SWRL(Semantic Web Rule Language) 규칙 기반의 지능형 자동생성 시스템으로 전환하여, 제조 요구사항 변경 시 코드 수정 없이 규칙만 변경하면 되는 유연한 제조 시뮬레이션 환경을 제공합니다.

### 핵심 기술
- **SWRL(Semantic Web Rule Language)**: PDF 기반 119개 규칙을 10개 카테고리로 체계화
- **owlready2**: Python 기반 온톨로지 처리 및 Pellet 추론기 통합
- **일반화된 제조 온톨로지**: 냉장고에 국한되지 않는 범용 제조 시스템
- **SimPy**: 이산 이벤트 시뮬레이션 엔진
- **동적 시나리오 생성**: undefined input에서 완전 자동화된 시뮬레이션 생성

### 주요 특징
- ✅ **119개 SWRL 규칙**: PDF 기반 10개 카테고리 완전 구현
- ✅ **일반화된 온톨로지**: 모든 제조 도메인 지원 가능한 확장성
- ✅ **undefined input 처리**: 자연어, JSON 등 다양한 입력 형태 지원
- ✅ **기존 시나리오 지식 통합**: scenario.py에서 자동 지식 추출 및 활용
- ✅ **추론 기반 워크플로우**: Pellet 추론 결과 기반 논리적 검증
- ✅ **완전 자동화**: 입력에서 시뮬레이션 실행까지 전과정 자동화

---

## 🏗️ 아키텍처

```mermaid
graph TB
    subgraph "undefined input 기반 완전 자동화 아키텍처"
        A["Undefined Input Source<br/>자연어, JSON, 대화형"] --> B["Input Handler<br/>input_handler.py"]
        B --> C["일반화된 온톨로지<br/>ontology.py<br/>범용 제조 클래스"]
        C --> D["119개 SWRL 규칙<br/>swrl_engine.py<br/>10개 카테고리"]
        D --> E["기존 지식 통합<br/>knowledge_extractor.py<br/>scenario.py 분석"]
        E --> F["추론 기반 생성<br/>inference_based_generator.py<br/>논리적 검증"]
        F --> G["시나리오 자동 생성<br/>scenario_generator.py<br/>SimPy 코드 생성"]
        G --> H["완전 자동화 시뮬레이션<br/>실행 가능한 시나리오"]
    end
    
    subgraph "지원 시스템"
        I["기존 시나리오<br/>scenario/scenario.py"] --> E
        J["자원 관리<br/>AdvancedResourceManager"] --> G
        K["시뮬레이션 엔진<br/>SimulationEngine"] --> G
    end
    
    style A fill:#e1f5fe,stroke:#0277bd,stroke-width:3px
    style C fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px
    style D fill:#e8f5e8,stroke:#2e7d32,stroke-width:2px
    style F fill:#fff3e0,stroke:#f57c00,stroke-width:2px
    style G fill:#c8e6c9,stroke:#388e3c,stroke-width:3px
    style H fill:#ffecb3,stroke:#ffa000,stroke-width:2px
```

### 시스템 구성요소

#### 🎯 완전 자동화 아키텍처 (현재 구현) ✅ **구현 완료**
1. **Undefined Input Handler (`input_handler.py`)**: 다양한 입력 형태 처리
   - 자연어 텍스트, JSON, 대화형 입력 지원
   - 정규표현식 기반 요구사항 추출
   - **실제 성과**: 제품, 수량, 시간, 품질 요구사항 자동 파싱
2. **Generalized Manufacturing Ontology (`ontology.py`)**: 범용 제조 온톨로지
   - 냉장고에 국한되지 않는 일반화된 제조 클래스 계층구조
   - owlready2 기반 온톨로지 관리
   - **실제 성과**: 확장 가능한 제조 도메인 표현
3. **Enhanced SWRL Engine (`swrl_engine.py`)**: PDF 기반 119개 규칙 시스템
   - 10개 카테고리로 체계화된 SWRL 규칙
   - **실제 성과**: 완전한 제조 로직 규칙화
4. **Scenario Generator (`scenario_generator.py`)**: 자동 시나리오 생성
   - undefined input에서 완전 실행 가능한 시뮬레이션 자동 생성
   - **실제 성과**: SimPy 코드 자동 생성 및 실행

#### 🧠 지원 시스템
1. **Knowledge Extractor (`knowledge_extractor.py`)**: 기존 시나리오에서 지식 추출 및 통합
2. **Inference-Based Generator (`inference_based_generator.py`)**: 논리적 검증 기반 워크플로우 생성
3. **Enhanced SWRL Engine**: PDF 기반 119개 규칙 파싱 및 추론
4. **Generalized Manufacturing Ontology**: 범용 제조 지식 관리

> **💡 권장사항**: undefined input 기반 완전 자동화 시스템을 사용하여 진정한 지능형 제조 시뮬레이션을 구현하세요. 이는 Industry 4.0의 핵심인 적응형 제조 시스템의 완전한 실현입니다.

---

## 📦 모듈 상세 설명

### 1. Enhanced SWRL Engine (`src/onto/swrl_engine.py`)

#### 개요
PDF 기반 119개 SWRL 규칙을 10개 카테고리로 체계화하여 완전히 자동화된 제조공정 추론을 제공하는 핵심 엔진입니다.

#### 주요 클래스

##### `EnhancedSWRLInferenceEngine`
```python
class EnhancedSWRLInferenceEngine:
    def infer_manufacturing_workflow(self, target_product: str, available_resources: List[str]) -> Dict[str, Any]:
        """119개 SWRL 규칙을 통한 제조 워크플로우 추론"""
```

**기능:**
- **119개 SWRL 규칙 실행**: PDF 기반 10개 카테고리 완전 구현
- **일반화된 추론**: 냉장고에 국한되지 않는 범용 제조 추론
- **카테고리별 규칙 관리**: Process Scheduling, Resource Management 등 체계적 분류
- **자동 워크플로우 생성**: 규칙 기반 논리적 프로세스 시퀀싱

#### 10개 SWRL 규칙 카테고리

```python
class SWRLRuleCategory(Enum):
    PROCESS_SCHEDULING = "Process Scheduling & Planning"
    RESOURCE_MANAGEMENT = "Resource Management & Allocation" 
    QUALITY_CONTROL = "Quality Control & Validation"
    PRODUCTION_FLOW = "Production Flow & Workflow"
    INVENTORY_MANAGEMENT = "Inventory & Supply Chain Management"
    PREDICTIVE_MAINTENANCE = "Predictive Maintenance & Equipment Management"
    CONSTRAINTS_VALIDATION = "Constraints & Validation"
    ENERGY_SUSTAINABILITY = "Energy & Sustainability"
    DECISION_SUPPORT = "Decision Support"
    REALTIME_CONTROL = "Real-time Control & Monitoring"
```

**사용 예제:**
```python
from src.onto.swrl_engine import create_enhanced_swrl_engine
from src.onto.ontology import create_generalized_manufacturing_ontology

ontology = create_generalized_manufacturing_ontology()
engine = create_enhanced_swrl_engine(ontology)
# 119개 규칙을 통한 완전 자동화 추론
result = engine.infer_manufacturing_workflow("제품명", ["자원_1", "자원_2"])
print(f"추론된 프로세스: {len(result['inferred_processes'])}개")
```

#### 실제 구현된 SWRL 규칙 예시

```swrl
# Process Scheduling & Planning (PS_001-PS_015)
Process(?p) ∧ hasProcessingTime(?p, ?t) ∧ requiresResource(?p, ?r) ∧ isAvailable(?r, true) → canSchedule(?p, ?t)

# Resource Management & Allocation (RM_001-RM_018)  
Resource(?r) ∧ hasCapacity(?r, ?c) ∧ isAvailable(?r, true) ∧ Process(?p) ∧ requiresResource(?p, ?r) → canAllocateResource(?p, ?r)

# Quality Control & Validation (QC_001-QC_012)
Process(?p) ∧ hasQualityLevel(?p, ?q) ∧ greaterThan(?q, 0.95) → passesQualityCheck(?p)

# ✅ 총 119개 규칙이 10개 카테고리로 체계화되어 구현됨
```

---

### 2. Generalized Manufacturing Ontology (`src/onto/ontology.py`)

#### 개요
냉장고 제조에 국한되지 않고 모든 종류의 제조 프로세스를 지원할 수 있도록 설계된 일반화된 제조 도메인 온톨로지입니다.

#### 주요 설계 원칙
- **범용적인 제조 클래스 계층구조**: 모든 제조 도메인 지원
- **유연한 프로세스 모델링**: 확장 가능한 프로세스 타입
- **확장 가능한 자원 관리**: 다양한 자원 타입 지원
- **일반화된 제품 표현**: 제품 계층 구조의 유연성

#### 주요 클래스

##### `GeneralizedManufacturingOntology`
```python
class GeneralizedManufacturingOntology:
    def load_manufacturing_entities(self) -> Dict[str, Any]:
        """제조 개체들을 온톨로지에서 로드"""
        
    def apply_swrl_rules(self, rules: List[str]) -> Dict[str, Any]:
        """SWRL 규칙을 적용하여 추론 수행"""
```

**기능:**
- **owlready2 기반**: Python 온톨로지 프레임워크 활용
- **일반화된 클래스 계층**: 범용 제조 도메인 지원
- **동적 개체 생성**: 런타임 온톨로지 확장
- **SWRL 규칙 통합**: 119개 규칙과 완전 호환

**사용 예제:**
```python
from src.onto.ontology import create_generalized_manufacturing_ontology

ontology = create_generalized_manufacturing_ontology()

# 새로운 제조 프로세스 타입 추가
ontology.add_process_type("CustomManufacturingProcess", "사용자 정의 제조 공정")

# 새로운 자원 타입 추가
ontology.add_resource_type("AdvancedMachine", "고급 제조 장비")

# 온톨로지 확장성 확인
print(f"총 클래스 수: {len(ontology.get_all_classes())}")
```

#### 온톨로지 구조

##### 클래스 계층구조
```
Thing
└── ManufacturingEntity
    ├── Process
    │   ├── ManufacturingProcess
    │   │   ├── PressProcess
    │   │   │   ├── BlankingProcess
    │   │   │   ├── DrawingProcess
    │   │   │   └── PiercingProcess
    │   │   └── FillingProcess
    │   ├── AssemblyProcess
    │   ├── TransportProcess
    │   └── QualityControlProcess
    ├── Resource
    │   ├── Machine
    │   │   ├── PressMachine
    │   │   ├── AssemblyRobot
    │   │   └── FillingMachine
    │   ├── Transport
    │   │   ├── Conveyor
    │   │   └── AGV
    │   └── Buffer
    └── Product
        ├── RawMaterial
        ├── SemiFinishedProduct
        │   └── RefrigeratorComponent
        │       ├── SidePanel
        │       ├── BackPanel
        │       └── DoorShell
        └── FinishedProduct
            └── Refrigerator
```

#### 주요 프로퍼티

##### Object Properties (객체 간 관계)
- `hasInput`: 공정이 사용하는 입력 제품
- `hasOutput`: 공정이 출력하는 제품
- `hasResource`: 공정이 사용하는 자원
- `precedes`: 공정 간 선후 관계
- `hasComponent`: 제품의 구성 요소

##### Data Properties (데이터 값)
- `processingTime`: 공정 처리 시간
- `capacity`: 자원 용량
- `isAvailable`: 자원 가용 여부
- `qualityLevel`: 품질 수준

---

### 3. 🎯 **Ontology-Based Scenario Generator** (`src/onto/scenario_generator.py`) ✅ **메인 시스템**

#### 개요
**undefined input에서 완전 실행 가능한 시뮬레이션 자동 생성**하는 핵심 시스템으로, 온톨로지와 SWRL 규칙을 통해 완전 자동화된 제조 시나리오를 생성합니다.

#### 핵심 특징
- ✅ **undefined input 처리**: 다양한 입력 형태에서 자동 시나리오 생성
- ✅ **기존 지식 통합**: scenario.py에서 자동 지식 추출 및 활용
- ✅ **완전 자동화**: 입력에서 시뮬레이션 실행까지 전과정 자동화
- ✅ **SimPy 코드 생성**: 실행 가능한 시뮬레이션 코드 자동 생성

#### 주요 클래스

##### `OntologyBasedScenarioGenerator`
```python
class OntologyBasedScenarioGenerator:
    def generate_scenario_from_requirements(self, requirements: ManufacturingRequirement) -> GeneratedScenario:
        """요구사항에서 완전한 시나리오 생성"""
    
    def create_dynamic_processes(self, process_specs: List[Dict]) -> List[BaseProcess]:
        """동적 프로세스 객체 생성"""
    
    def infer_process_dependencies(self, target_product: str) -> Dict[str, List[str]]:
        """온톨로지로부터 공정 의존성 추론"""
```

##### `ManufacturingRequirement`
```python
@dataclass
class ManufacturingRequirement:
    target_product: str
    required_quantity: int = 100
    max_time: Optional[float] = None
    min_quality: float = 0.95
    available_resources: List[str] = field(default_factory=list)
    constraints: Dict[str, Any] = field(default_factory=dict)
    priority: int = 5
```

#### 실제 구현 성과

**✅ 검증된 동작:**
```python
# undefined input 기반 시나리오 자동 생성
generator = OntologyBasedScenarioGenerator()

# 기존 시나리오 지식 자동 통합
integration_result = generator._integrate_existing_scenario_knowledge()
# → 결과: scenario.py에서 프로세스 및 자원 정보 자동 추출

# 요구사항 기반 자동 시나리오 생성
requirement = ManufacturingRequirement(
    target_product="custom_product", 
    required_quantity=50
)
scenario = generator.generate_scenario_from_requirements(requirement)
# → 결과: 완전 실행 가능한 SimPy 시뮬레이션 자동 생성
```

---

### 4. 🧠 **Inference-Based Generator** (`src/onto/inference_based_generator.py`) ✅ **논리적 검증 시스템**

#### 개요
**추론 결과를 기반으로 논리적으로 검증된 제조 워크플로우**를 생성하는 고급 시스템으로, SWRL 규칙의 추론 과정을 완전히 추적하고 검증합니다.

#### 주요 클래스

##### `InferenceTrace`
```python
@dataclass
class InferenceTrace:
    rule_id: str
    rule_text: str
    triggered_by: List[str]  # 규칙을 발동시킨 사실들
    inferred_facts: List[str]  # 추론된 새로운 사실들
    timestamp: str
    confidence: float = 1.0
```

##### `LogicalWorkflowNode`
```python
@dataclass
class LogicalWorkflowNode:
    node_id: str
    node_type: str  # "process", "decision", "merge", "split"
    process_info: Optional[Dict[str, Any]] = None
    logical_dependencies: List[str] = field(default_factory=list)
    inference_basis: List[str] = field(default_factory=list)  # 이 노드의 추론 근거
    confidence_score: float = 1.0
```

##### `InferenceBasedWorkflowGenerator`
```python
class InferenceBasedWorkflowGenerator:
    def generate_logically_validated_workflow(self, target_product: str, 
                                             available_resources: List[str],
                                             constraints: Optional[Dict[str, Any]] = None) -> ValidatedWorkflow:
        """논리적으로 검증된 워크플로우 생성"""
    
    def trace_inference_path(self, process_spec: Dict) -> List[str]:
        """추론 경로 추적 및 기록"""
    
    def calculate_confidence_score(self, inference_results: Dict) -> float:
        """신뢰도 점수 계산"""
```

#### 사용 예제

```python
from src.onto.inference_based_generator import InferenceBasedWorkflowGenerator

# 추론 기반 생성기 초기화
generator = InferenceBasedWorkflowGenerator(swrl_engine)

# 논리적으로 검증된 워크플로우 생성
validated_workflow = generator.generate_logically_validated_workflow(
    target_product="refrigerator_component",
    available_resources=["press_machine_1", "assembly_robot_1"]
)

# 추론 과정 분석
for node in validated_workflow.workflow_nodes:
    print(f"프로세스: {node.node_id}")
    print(f"신뢰도: {node.confidence_score:.3f}")
    print(f"추론 근거: {node.inference_basis}")

print(f"전체 신뢰도: {validated_workflow.total_confidence:.3f}")
```

---

### 5. Knowledge Extractor (`src/onto/knowledge_extractor.py`)

#### 개요
기존 scenario.py 파일에서 공정 구현에 필요한 정보들을 추출하여 일반화된 온톨로지 시스템에서 활용할 수 있도록 변환하는 시스템입니다.

#### 추출 대상
- **공정별 처리 시간 및 설정**: 실제 scenario.py에서 사용된 값들
- **자원 할당 패턴**: 기존 시스템의 자원 사용 방식
- **파이프라인 연결 구조**: 공정 간 연결 관계
- **운송 프로세스 구성**: 운송 시스템 설정
- **제품 변환 관계**: 입출력 제품 관계

#### 주요 클래스

##### `ScenarioKnowledgeExtractor`
```python
class ScenarioKnowledgeExtractor:
    def extract_process_knowledge(self, scenario_path: str) -> Dict[str, Any]:
        """시나리오 파일에서 공정 지식 추출"""
    
    def extract_resource_knowledge(self) -> Dict[str, Any]:
        """자원 정보 추출"""
    
    def integrate_with_ontology(self, ontology: GeneralizedManufacturingOntology) -> Dict[str, Any]:
        """추출된 지식을 온톨로지와 통합"""
```

##### `ExtractedProcessInfo`
```python
@dataclass
class ExtractedProcessInfo:
    process_name: str
    process_type: str
    processing_time: float = 50.0
    setup_time: float = 5.0
    inputs: List[str] = field(default_factory=list)
    outputs: List[str] = field(default_factory=list)
    required_resources: List[str] = field(default_factory=list)
    quality_requirements: float = 0.95
    capacity: int = 1
    priority: int = 5
```

#### 사용 예제

```python
from src.onto.knowledge_extractor import create_scenario_knowledge_extractor

# 기존 시나리오에서 지식 추출
extractor = create_scenario_knowledge_extractor("scenario/scenario.py")

# 온톨로지와 통합
integration_result = extractor.integrate_with_ontology(ontology_manager)
print(f"추출된 프로세스: {len(integration_result['created_processes'])}개")
print(f"추출된 자원: {len(integration_result['created_resources'])}개")
```

### 6. Undefined Input Handler (`src/onto/input_handler.py`)

#### 개요
사용자의 요청에 따라 "undefined input source"를 처리하여 온톨로지 기반 자동 시뮬레이션 생성으로 연결하는 핵심 인터페이스입니다.

#### 지원하는 입력 형태
- **JSON 형태의 제조 요구사항**: 구조화된 제조 요구사항
- **자연어 텍스트 형태의 요청**: 자연어 처리를 통한 요구사항 추출
- **대화형 입력 인터페이스**: 사용자와의 대화를 통한 요구사항 수집
- **파일 기반 입력**: JSON, YAML, CSV 등 다양한 파일 형태

#### 주요 클래스

##### `UndefinedInputSourceHandler`
```python
class UndefinedInputSourceHandler:
    def process_undefined_input(self, input_data: Any) -> InputProcessingResult:
        """Undefined 입력 데이터 처리"""
    
    def process_natural_language_input(self, input_text: str) -> InputProcessingResult:
        """자연어 입력을 처리하여 온톨로지 구조로 변환"""
    
    def process_structured_input(self, input_data: Dict) -> InputProcessingResult:
        """구조화된 데이터 입력 처리"""
```

##### `InputProcessingResult`
```python
@dataclass
class InputProcessingResult:
    source_type: str
    processing_success: bool
    extracted_requirement: Optional[ManufacturingRequirement] = None
    error_message: str = ""
    processing_log: List[Dict[str, Any]] = field(default_factory=list)
```

#### 입력 패턴 처리

```python
# 지원되는 입력 패턴 예시
input_patterns = {
    "product_request": [
        r"(?:제품|product)[\s:]*([a-zA-Z0-9_\-가-힣]+)",
        r"(?:생산|manufacture|make|create)[\s:]*([a-zA-Z0-9_\-가-힣]+)"
    ],
    "quantity_request": [
        r"(?:수량|quantity|amount)[\s:]*(\d+)",
        r"(\d+)(?:개|units?|pieces?)"
    ],
    "time_constraint": [
        r"(?:시간|time|duration)[\s:]*(\d+(?:\.\d+)?)",
        r"(\d+(?:\.\d+)?)(?:시간|hours?|분|minutes?)"
    ]
}
```

#### 사용 예제

```python
from src.onto.input_handler import UndefinedInputSourceHandler

handler = UndefinedInputSourceHandler()

# 자연어 입력 처리
result = handler.process_natural_language_input(
    "냉장고 부품 100개를 2시간 내에 생산하고 싶습니다"
)

if result.processing_success:
    requirement = result.extracted_requirement
    print(f"제품: {requirement.target_product}")
    print(f"수량: {requirement.required_quantity}")
    print(f"시간 제약: {requirement.max_time}")
```

---

### 7. 🎯 **Undefined Input 기반 완전 자동화 시나리오** (`onto_scenario/onto_scenario.py`) ✅ **메인 시나리오**

#### 개요
**undefined input에서 시작하여 완전 자동화된 제조 시뮬레이션**을 실행하는 메인 시나리오로, 모든 정보가 온톨로지와 SWRL 규칙을 통해 추론되어 진정한 지능형 제조 시스템을 구현합니다.

#### 핵심 특징
- ✅ **undefined input 처리**: 다양한 입력 형태 자동 처리
- ✅ **완전 자동화**: 입력에서 시뮬레이션 실행까지 전과정 자동화
- ✅ **기존 지식 활용**: scenario.py의 지식을 자동으로 추출하여 활용
- ✅ **확장 가능성**: 새로운 제품이나 공정도 자동으로 처리

#### 주요 클래스

##### `CompleteAutomationSystem`
```python
class CompleteAutomationSystem:
    def initialize_complete_system(self):
        """완전 자동화 시스템 초기화"""
    
    def process_undefined_input(self, input_source: Any) -> GeneratedScenario:
        """undefined input에서 시나리오 생성"""
    
    def run_automated_simulation(self, scenario: GeneratedScenario):
        """자동 생성된 시나리오 실행"""
```


---

## 💡 사용 예제

### 기본 사용법

#### 1. undefined input 처리
```python
from src.onto.input_handler import UndefinedInputSourceHandler

handler = UndefinedInputSourceHandler()

# 자연어 입력 처리
result = handler.process_natural_language_input(
    "냉장고 부품 100개를 2시간 내에 생산하고 싶습니다"
)

print(f"처리 결과: {result.processing_success}")
print(f"제품: {result.extracted_requirement.target_product}")
```

#### 2. 자동 시나리오 생성
```python
from src.onto.scenario_generator import OntologyBasedScenarioGenerator

generator = OntologyBasedScenarioGenerator()

# 요구사항 기반 시나리오 생성
scenario = generator.generate_scenario_from_requirements(result.extracted_requirement)

print(f"생성된 프로세스 수: {len(scenario.inferred_processes)}")
print(f"예상 완료 시간: {scenario.estimated_completion_time}")
```

#### 3. 완전 자동화 실행
```python
# onto_scenario.py 실행으로 전체 프로세스 자동화
python onto_scenario/onto_scenario.py
```

### 고급 사용법

#### 논리적 검증 워크플로우 생성
```python
from src.onto.inference_based_generator import InferenceBasedWorkflowGenerator

generator = InferenceBasedWorkflowGenerator(swrl_engine)

validated_workflow = generator.generate_logically_validated_workflow(
    target_product="custom_product",
    available_resources=["machine_1", "robot_1"]
)

print(f"전체 신뢰도: {validated_workflow.total_confidence:.3f}")
```

---

## 🔧 확장 방법

### 새로운 SWRL 규칙 추가

```python
# 새로운 규칙 카테고리 정의
new_rules = [
    {
        "rule_id": "CUSTOM_001",
        "category": SWRLRuleCategory.PROCESS_SCHEDULING,
        "rule_text": "CustomProcess(?p) ∧ hasCustomProperty(?p, ?v) → canExecuteCustom(?p)",
        "description": "사용자 정의 프로세스 실행 규칙"
    }
]

# SWRL 엔진에 규칙 추가
swrl_engine.add_custom_rules(new_rules)
```

### 새로운 온톨로지 클래스 추가

```python
# 새로운 제조 프로세스 타입 정의
ontology.add_process_type("CustomManufacturingProcess", "사용자 정의 제조 공정")

# 새로운 자원 타입 정의
ontology.add_resource_type("AIRobot", "AI 기반 로봇")

# 새로운 제품 타입 정의
ontology.add_product_type("SmartProduct", "스마트 제품")
```

### 새로운 입력 형태 지원

```python
class CustomInputHandler(UndefinedInputSourceHandler):
    def process_custom_format(self, custom_data):
        """사용자 정의 입력 형태 처리"""
        # 사용자 정의 로직 구현
        return self._convert_to_manufacturing_requirement(custom_data)
```

---
