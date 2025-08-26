# 온톨로지 기반 제조 시뮬레이션 자동 생성 시스템 개발 계획서

📊 **시스템 아키텍처**: [System_Architecture.md](./System_Architecture.md)

## 📋 프로젝트 개요

### 목표
기존의 하드코딩된 SimPy 시뮬레이션을 온톨로지와 SWRL 규칙을 활용하여 자동으로 생성하는 지능형 제조 시뮬레이션 프레임워크 구축

### 핵심 기술 스택
- **온톨로지**: OWL (Web Ontology Language) + Owlready2
- **추론 엔진**: Pellet Reasoner + SWRL (Semantic Web Rule Language) 
- **시뮬레이션**: SimPy (Discrete Event Simulation)
- **입력 처리**: JSON/YAML 파싱

### 역방향 설계
```
입력 소스 (JSON/BOM) 
    ↓
온톨로지 인스턴스화
    ↓  
SWRL 규칙 + Pellet 추론기
    ↓
시뮬레이션 구성 정보 자동 추출
    ↓
SimPy 기반 제조 시뮬레이션 자동 생성 및 실행
```

---

## 🎯 개발 로드맵

### Phase 1: 시뮬레이션 요구사항 분석 
**목표**: 기존 scenario 폴더의 코드 분석을 통해 시뮬레이션 구성에 필요한 핵심 정보 파악

📄 **상세 분석 내용**: [simulation_requirements.md](./simulation_requirements.md)

기존 냉장고 제조 시뮬레이션 코드를 체계적으로 분석하여 온톨로지 기반 자동 생성에 필요한 핵심 구성 요소들을 파악했습니다. 총 13종의 제품, 24개의 제조 공정, 82개의 자원, 52개의 운송 프로세스 등 시뮬레이션의 모든 요소를 상세하게 분석하여 정리했습니다.

### Phase 2: SWRL 규칙 분석 및 매핑 
**목표**: 119개 SWRL 규칙 중 시뮬레이션 자동 생성에 활용 가능한 규칙 선별 및 분류

📄 **상세 분석 내용**: [SWRL_Rules_for_Simulation.md](./SWRL_Rules_for_Simulation.md)

기존의 119개 SWRL 규칙을 분석하여 시뮬레이션 자동 생성에 필요한 20개의 핵심 규칙을 선별했습니다. 기존 8개 규칙과 시뮬레이션 특화 12개 신규 규칙으로 구성되어 있으며, 공정 순서 추론, 자원 할당, 운송 통합, 파이프라인 워크플로우 등 시뮬레이션의 모든 측면을 다룹니다.

### Phase 3: 제조 온톨로지 설계 및 구현 
**목표**: 시뮬레이션 자동 생성을 위한 포괄적인 제조 온톨로지 구조 설계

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

### Phase 4: JSON 입력 형식 및 Input Handler 설계 🔄 진행 중
**목표**: 표준화된 입력 데이터 형식 정의 및 온톨로지 인스턴스화 모듈 개발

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

### Phase 5: 온톨로지 구현 및 SWRL 규칙 적용 (진행 예정)
**목표**: Owlready2를 활용한 온톨로지 구현 및 Pellet 추론기를 통한 SWRL 규칙 적용

#### 구현 모듈 구조
```
onto_scenario/
├── ontology/
│   ├── manufacturing_ontology.py    # 기본 온톨로지 구조
│   ├── swrl_rules.py               # SWRL 규칙 정의
│   └── pellet_reasoner.py          # Pellet 추론기 인터페이스
├── input_handler/
│   ├── json_parser.py              # JSON 입력 파싱
│   ├── ontology_populator.py       # 온톨로지 인스턴스화
│   └── data_validator.py           # 데이터 검증
└── inference/
    ├── reasoning_engine.py         # 추론 엔진
    ├── fact_extractor.py          # 추론 결과 추출
    └── knowledge_base.py          # 지식베이스 관리
```

#### 핵심 SWRL 규칙 예시
```swrl
// 공정 순서 추론
Process(?p1) ^ Process(?p2) ^ hasOutput(?p1, ?product) ^ hasInput(?p2, ?product) 
→ followedBy(?p1, ?p2)

// 자원 할당 추론  
Process(?p) ^ requiresResource(?p, ?r) ^ hasCapacity(?r, ?cap) ^ lessThan(?load, ?cap)
→ canAllocate(?r, ?p)

// 병목 공정 식별
Process(?p) ^ hasProcessingTime(?p, ?time) ^ greaterThan(?time, 30)
→ isBottleneck(?p)
```

### Phase 6: 시나리오 생성기 구현 (진행 예정)
**목표**: 추론된 지식을 실행 가능한 SimPy 코드로 자동 변환하는 생성기 개발

#### 생성기 구성 요소
1. **코드 템플릿 엔진**
   - SimPy 프로세스 클래스 생성 템플릿
   - 자원 정의 템플릿  
   - 워크플로우 구성 템플릿

2. **추론 결과 매핑**
   - 온톨로지 인스턴스 → Python 객체
   - SWRL 추론 결과 → 실행 로직
   - 관계 정보 → 코드 연결 구조

3. **코드 생성 및 검증**
   - 문법적 정확성 검사
   - 실행 가능성 검증
   - 기존 scenario.py와 동등성 확인

### Phase 7: 시스템 통합 및 테스트 (진행 예정)
**목표**: 전체 파이프라인 통합 및 종합적인 시스템 검증

#### 테스트 시나리오
1. **기능 테스트**
   - JSON 입력 → 온톨로지 인스턴스화 검증
   - SWRL 규칙 추론 결과 검증
   - 자동 생성된 시뮬레이션 실행 검증

2. **성능 테스트**  
   - 대규모 제조 데이터 처리 성능
   - 추론 엔진 응답 시간
   - 메모리 사용량 최적화

3. **정확성 테스트**
   - 기존 scenario.py와 결과 비교
   - 생성된 시뮬레이션의 논리적 일관성
   - 제조 도메인 지식 반영 정도

### Phase 8: 문서화 및 최적화 (진행 예정)
**목표**: 시스템 문서 작성 및 성능 최적화

---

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

```python
# Pellet 추론기를 통한 SWRL 규칙 실행
def apply_swrl_rules(ontology_instance):
    with ontology_instance:
        # 추론 실행
        sync_reasoner_pellet(infer_property_values=True)
        
        # 추론 결과 추출
        inferred_facts = extract_inferred_relationships()
    
    return inferred_facts
```

### 3. SimPy 코드 자동 생성
```python
def generate_simpy_process(process_instance):
    template = """
def {process_name}_process(env, {input_params}):
    with {resource_name}.request() as req:
        yield req
        yield env.timeout({processing_time})
        return {output_products}
    """
    
    return template.format(
        process_name=process_instance.name,
        processing_time=process_instance.processingTime,
        # ... 기타 매개변수
    )
```

---

## 📊 예상 성과 및 기대 효과

### 1. 개발 생산성 향상
- 하드코딩된 시뮬레이션 → 자동 생성으로 개발 시간 80% 단축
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

---

## 🚨 위험 요소 및 대응 방안

### 1. 기술적 위험
- **SWRL 규칙 복잡성**: 단계별 규칙 적용 및 검증 체계 구축
- **Owlready2 호환성**: 버전 호환성 테스트 및 대안 라이브러리 검토

### 2. 설계 위험  
- **온톨로지 설계 복잡도**: 점진적 확장 방식 채택
- **추론 결과 정확성**: 기존 시나리오와 지속적 비교 검증
- **코드 생성 품질**: 템플릿 기반 접근으로 일관성 확보

### 3. 프로젝트 위험
- **일정 지연**: 각 Phase별 핵심 기능 우선 구현
- **요구사항 변경**: 유연한 온톨로지 구조로 변경 대응력 확보

---

## 🎯 성공 기준

### ⚠️ **최종 목표 및 검증 기준 (Critical Success Factor)**

**절대적 요구사항**: 온톨로지 기반 자동 생성 시스템으로 생성된 시뮬레이션의 결과가 기존 `scenario/scenario.py` 실행 결과와 **완전히 동일**해야 함

- **시뮬레이션 결과 동등성**: 생산량, 처리 시간 등 모든 시뮬레이션 출력값이 기존 scenario와 정확히 일치
- **논리적 동등성**: 공정 순서, 자원 할당, 워크플로우 실행 로직이 기존 scenario와 완전히 동일
- **성능 동등성**: 시뮬레이션 실행 시간 및 메모리 사용량이 기존 대비 허용 가능한 범위 내
- **결과 부족 또는 차이 발생 시 시스템 실패로 간주**: 일부라도 다른 결과가 나오면 전체 시스템을 재검토해야 함

### 기타 성공 기준

1. **기능적 성공 기준**
   - 기존 scenario.py와 동일한 시뮬레이션 결과 생성 ✅ **최우선 목표**
   - JSON 입력 → 실행 가능한 SimPy 코드 완전 자동 생성

2. **성능적 성공 기준**  
   - 추론 정확도 > 95%

3. **확장성 기준**
   - 새로운 제조 공정 타입 추가 시 < 1일 소요
   - 다른 제조 도메인 적용 가능성 확인

---

## 🔍 추가 세부 계획

### 세부 구현 전략

#### 1. Phase 4 상세 작업 분해
- **Day 1**: JSON 스키마 정의 및 검증 로직 구현
- **Day 2**: 온톨로지 인스턴스 생성 모듈 구현  
- **Day 3**: 데이터 변환 및 매핑 알고리즘 구현

#### 2. Phase 5 세부 작업 분해  
- **Day 1-2**: Owlready2 기반 온톨로지 클래스 정의
- **Day 3**: SWRL 규칙 구현 및 통합
- **Day 4-5**: Pellet 추론기 인터페이스 및 추론 로직 구현

#### 3. Phase 6 세부 작업 분해
- **Day 1-2**: SimPy 코드 템플릿 라이브러리 구축
- **Day 3-4**: 추론 결과 → Python 코드 변환기 구현
- **Day 5-6**: 코드 검증 및 최적화 시스템 구현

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
  - 온톨로지 규칙, 추론 로직, 코드 생성 과정 전면 점검

---
