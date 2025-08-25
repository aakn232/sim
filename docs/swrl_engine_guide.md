# SWRL Engine 사용 가이드

## 📖 개요

SWRL Engine은 Semantic Web Rule Language를 사용하여 제조 공정 규칙을 정의하고 추론하는 핵심 모듈입니다. 이 가이드에서는 SWRL Engine의 상세한 사용법과 고급 기능을 다룹니다.

## 🏗️ 아키텍처

```
SWRLEngine
├── SWRLParser          # 규칙 구문 분석
├── SWRLInferenceEngine # 추론 실행
├── SWRLRule            # 규칙 데이터 구조
└── SWRLAtom            # 원자 데이터 구조
```

## 📝 SWRL 규칙 작성법

### 기본 구조
```swrl
조건1 ∧ 조건2 ∧ ... → 결론1 ∧ 결론2
```

### 원자 타입

#### 1. 클래스 원자 (Class Atom)
```swrl
Process(?x)           # ?x는 Process 클래스의 인스턴스
Machine(?machine)     # ?machine은 Machine 클래스의 인스턴스
```

#### 2. 객체 프로퍼티 원자 (Object Property Atom)
```swrl
hasInput(?process, ?material)     # ?process가 ?material을 입력으로 가짐
hasResource(?process, ?machine)   # ?process가 ?machine을 자원으로 사용
precedes(?p1, ?p2)               # ?p1이 ?p2보다 먼저 실행됨
```

#### 3. 데이터 프로퍼티 원자 (Data Property Atom)
```swrl
hasProcessingTime(?process, 10)        # ?process의 처리시간은 10
hasType(?process, "PressProcess")      # ?process의 타입은 PressProcess
isAvailable(?machine, true)            # ?machine은 사용 가능
```

#### 4. 내장 함수 원자 (Built-in Atom)
```swrl
greaterThan(?time, 5)    # ?time > 5
lessThan(?load, 0.8)     # ?load < 0.8
equal(?x, ?y)            # ?x == ?y
add(?a, ?b, ?result)     # ?result = ?a + ?b
```

## 🔧 API 상세 가이드

### SWRLParser 클래스

#### parse_rule_string()
```python
def parse_rule_string(self, rule_string: str, rule_id: str = None) -> SWRLRule:
    """SWRL 규칙 문자열을 파싱"""
```

**매개변수:**
- `rule_string`: SWRL 규칙 문자열
- `rule_id`: 규칙 식별자 (선택사항)

**반환값:**
- `SWRLRule`: 파싱된 규칙 객체

**사용 예제:**
```python
parser = SWRLParser()

# 기본 규칙 파싱
rule1 = parser.parse_rule_string(
    "hasInput(?p, material) ∧ hasOutput(?p, product) → canExecute(?p, ?order)"
)

# 복잡한 규칙 파싱
rule2 = parser.parse_rule_string(
    "hasType(?p, \"PressProcess\") ∧ hasProcessingTime(?p, ?t) ∧ greaterThan(?t, 0) → canSchedule(?p)",
    "complex_rule_1"
)

print(f"규칙 1 조건부: {[str(atom) for atom in rule1.antecedent]}")
print(f"규칙 1 결론부: {[str(atom) for atom in rule1.consequent]}")
```

### SWRLInferenceEngine 클래스

#### add_rule()
```python
def add_rule(self, rule: SWRLRule):
    """추론 엔진에 SWRL 규칙 추가"""
```

#### add_fact()
```python
def add_fact(self, predicate: str, *args):
    """사실(fact) 추가"""
```

**사용 예제:**
```python
engine = SWRLInferenceEngine()

# 규칙 추가
rule = parser.parse_rule_string("hasInput(?p, ?m) → canExecute(?p)")
engine.add_rule(rule)

# 사실 추가
engine.add_fact("hasInput", "press_process_1", "steel_sheet")
engine.add_fact("isAvailable", "press_machine_1", "true")
engine.add_fact("hasType", "press_machine_1", "PressMachine")
```

#### infer_process_sequence()
```python
def infer_process_sequence(self, target_product: str, available_resources: List[str]) -> List[Dict[str, Any]]:
    """제조공정 시퀀스 추론"""
```

**매개변수:**
- `target_product`: 목표 제품명
- `available_resources`: 사용 가능한 자원 목록

**반환값:**
- `List[Dict]`: 추론된 공정 시퀀스

**사용 예제:**
```python
# 냉장고 제조를 위한 공정 추론
processes = engine.infer_process_sequence(
    target_product="final_refrigerator",
    available_resources=[
        "press_machine_1", "press_machine_2", 
        "assembly_robot_1", "filling_machine_1"
    ]
)

for process in processes:
    print(f"공정 {process['sequence_id']}: {process['process_name']}")
    print(f"  - 입력: {process['inputs']}")
    print(f"  - 출력: {process['outputs']}")
    print(f"  - 처리시간: {process['processing_time']}")
```

## 🎯 실제 사용 시나리오

### 시나리오 1: 새로운 제품 라인 추가

```python
# 1. 새로운 제품을 위한 SWRL 규칙 정의
smartphone_rules = [
    # 기본 가공 규칙
    "hasInput(?process, aluminum_sheet) ∧ hasType(?process, \"PressProcess\") → hasOutput(?process, phone_case)",
    "hasInput(?process, circuit_board) ∧ hasType(?process, \"AssemblyProcess\") → hasOutput(?process, phone_pcb)",
    
    # 조립 규칙
    "hasInput(?process, phone_case) ∧ hasInput(?process, phone_pcb) ∧ hasInput(?process, display) ∧ hasType(?process, \"AssemblyProcess\") → hasOutput(?process, smartphone)",
    
    # 품질 검사 규칙
    "hasInput(?process, smartphone) ∧ hasType(?process, \"QualityControlProcess\") → hasOutput(?process, tested_smartphone)",
    
    # 자원 할당 규칙
    "hasType(?process, \"AssemblyProcess\") ∧ hasOutput(?process, smartphone) ∧ isAvailable(?robot, true) ∧ hasType(?robot, \"PrecisionRobot\") → hasResource(?process, ?robot)"
]

# 2. 엔진에 규칙 추가
parser = SWRLParser()
for i, rule_str in enumerate(smartphone_rules):
    rule = parser.parse_rule_string(rule_str, f"smartphone_rule_{i+1}")
    engine.add_rule(rule)

# 3. 필요한 사실들 추가
facts = [
    ("isAvailable", "precision_robot_1", "true"),
    ("hasType", "precision_robot_1", "PrecisionRobot"),
    ("isAvailable", "press_machine_3", "true"),
    ("hasType", "press_machine_3", "PressMachine")
]

for fact in facts:
    engine.add_fact(*fact)

# 4. 스마트폰 제조 공정 추론
smartphone_processes = engine.infer_process_sequence(
    "tested_smartphone", 
    ["precision_robot_1", "press_machine_3", "qc_machine_1"]
)

print(f"스마트폰 제조를 위한 {len(smartphone_processes)}개 공정 생성됨")
```

### 시나리오 2: 동적 자원 할당

```python
# 1. 부하 기반 자원 할당 규칙
load_balancing_rules = [
    # 낮은 부하 우선 할당
    "hasWorkload(?machine, ?load) ∧ lessThan(?load, 0.5) ∧ hasType(?machine, ?type) ∧ requiresMachineType(?process, ?type) → preferredResource(?process, ?machine)",
    
    # 고부하 기계 회피
    "hasWorkload(?machine, ?load) ∧ greaterThan(?load, 0.9) ∧ hasType(?machine, ?type) → unavailableResource(?machine)",
    
    # 우선순위 기반 스케줄링
    "hasPriority(?order, ?priority) ∧ greaterThan(?priority, 8) ∧ requiresProcess(?order, ?process) → highPriorityProcess(?process)"
]

# 2. 현재 기계 부하 상황 업데이트
current_loads = [
    ("hasWorkload", "press_machine_1", "0.3"),
    ("hasWorkload", "press_machine_2", "0.8"), 
    ("hasWorkload", "assembly_robot_1", "0.6"),
    ("hasWorkload", "filling_machine_1", "0.95")
]

for load_fact in current_loads:
    engine.add_fact(*load_fact)

# 3. 우선순위 주문 정보
priority_orders = [
    ("hasPriority", "urgent_order_1", "9"),
    ("hasPriority", "normal_order_1", "5")
]

for order_fact in priority_orders:
    engine.add_fact(*order_fact)

# 4. 최적 자원 할당 추론
optimal_allocation = engine.query_facts("preferredResource")
print(f"최적 자원 할당: {optimal_allocation}")
```

### 시나리오 3: 조건부 공정 선택

```python
# 1. 품질 요구사항에 따른 공정 선택 규칙
quality_rules = [
    # 고품질 요구 시 정밀 공정 선택
    "hasQualityRequirement(?order, ?level) ∧ greaterThan(?level, 0.95) ∧ hasAccuracy(?process, ?accuracy) ∧ greaterThan(?accuracy, ?level) → selectProcess(?order, ?process)",
    
    # 일반 품질 요구 시 표준 공정 선택
    "hasQualityRequirement(?order, ?level) ∧ lessThan(?level, 0.90) ∧ hasType(?process, \"StandardProcess\") → selectProcess(?order, ?process)",
    
    # 비용 제약이 있을 때 경제적 공정 선택
    "hasBudgetLimit(?order, ?budget) ∧ lessThan(?budget, 1000) ∧ hasCost(?process, ?cost) ∧ lessThan(?cost, ?budget) → economicalProcess(?order, ?process)"
]

# 2. 공정별 특성 정보 추가
process_characteristics = [
    ("hasAccuracy", "precision_machining", "0.98"),
    ("hasCost", "precision_machining", "1500"),
    ("hasAccuracy", "standard_machining", "0.92"),
    ("hasCost", "standard_machining", "800"),
    ("hasType", "standard_machining", "StandardProcess")
]

for char_fact in process_characteristics:
    engine.add_fact(*char_fact)

# 3. 주문별 요구사항 설정
order_requirements = [
    ("hasQualityRequirement", "premium_order", "0.97"),
    ("hasBudgetLimit", "economy_order", "900"),
    ("hasQualityRequirement", "standard_order", "0.88")
]

for req_fact in order_requirements:
    engine.add_fact(*req_fact)

# 4. 주문별 최적 공정 추론
premium_processes = engine.query_facts("selectProcess")
economy_processes = engine.query_facts("economicalProcess")

print(f"프리미엄 주문 공정: {premium_processes}")
print(f"이코노미 주문 공정: {economy_processes}")
```

## 🐛 디버깅 및 최적화

### 규칙 검증

```python
def validate_rule(rule: SWRLRule) -> List[str]:
    """SWRL 규칙 유효성 검증"""
    issues = []
    
    # 1. 변수 일관성 확인
    antecedent_vars = set()
    consequent_vars = set()
    
    for atom in rule.antecedent:
        for arg in atom.arguments:
            if arg.startswith('?'):
                antecedent_vars.add(arg)
    
    for atom in rule.consequent:
        for arg in atom.arguments:
            if arg.startswith('?'):
                consequent_vars.add(arg)
    
    # 결론부에만 있는 변수 확인
    unbound_vars = consequent_vars - antecedent_vars
    if unbound_vars:
        issues.append(f"결론부에 바인딩되지 않은 변수: {unbound_vars}")
    
    # 2. 원자 타입 일관성 확인
    for atom in rule.antecedent + rule.consequent:
        if atom.atom_type == AtomType.DATA_PROPERTY_ATOM:
            if len(atom.arguments) != 2:
                issues.append(f"데이터 프로퍼티 원자의 인수 개수 오류: {atom}")
    
    return issues

# 규칙 검증 사용
rule = parser.parse_rule_string("hasInput(?p, ?m) → hasOutput(?q, ?n)")
validation_issues = validate_rule(rule)
if validation_issues:
    print("규칙 검증 오류:")
    for issue in validation_issues:
        print(f"  - {issue}")
```

### 성능 모니터링

```python
import time
from contextlib import contextmanager

@contextmanager
def measure_inference_time():
    """추론 시간 측정"""
    start_time = time.time()
    yield
    end_time = time.time()
    print(f"추론 시간: {end_time - start_time:.3f}초")

# 사용 예제
with measure_inference_time():
    processes = engine.infer_process_sequence("final_refrigerator", available_resources)

# 규칙 적용 통계
def get_inference_statistics(engine: SWRLInferenceEngine):
    """추론 엔진 통계 정보"""
    stats = {
        'total_rules': len(engine.rules),
        'total_facts': sum(len(facts) for facts in engine.facts.values()),
        'predicates_used': len(engine.facts.keys()),
        'rule_types': {}
    }
    
    # 규칙 타입별 분류
    for rule in engine.rules:
        rule_type = "complex" if len(rule.antecedent) > 2 else "simple"
        stats['rule_types'][rule_type] = stats['rule_types'].get(rule_type, 0) + 1
    
    return stats

# 통계 출력
stats = get_inference_statistics(engine)
print(f"추론 엔진 통계: {stats}")
```

## 🚨 주의사항 및 제한사항

### 1. 변수 바인딩 규칙
- 결론부의 모든 변수는 조건부에서 바인딩되어야 함
- 잘못된 예: `hasType(?p, "Process") → hasOutput(?q, product)`
- 올바른 예: `hasType(?p, "Process") ∧ hasInput(?p, ?m) → hasOutput(?p, product)`

### 2. 순환 참조 방지
```python
# 위험한 규칙 - 무한 순환 가능
"precedes(?p1, ?p2) → precedes(?p2, ?p1)"  # 금지

# 안전한 규칙
"precedes(?p1, ?p2) → follows(?p2, ?p1)"  # 권장
```

### 3. 성능 고려사항
- 복잡한 규칙(조건부가 5개 이상)은 성능에 영향
- 팩트 수가 1000개 이상일 때 메모리 사용량 주의
- 추론 깊이 제한 (기본값: 10단계)

### 4. 타입 안정성
```python
# 타입 불일치 주의
engine.add_fact("hasProcessingTime", "process_1", "ten")  # 문자열 - 잘못됨
engine.add_fact("hasProcessingTime", "process_1", 10)     # 숫자 - 올바름
```

## 📚 확장 예제

### 커스텀 내장 함수 추가

```python
class ExtendedSWRLInferenceEngine(SWRLInferenceEngine):
    def __init__(self):
        super().__init__()
        self.builtin_functions = {
            'calculateDuration': self._calculate_duration,
            'optimizeRoute': self._optimize_route,
            'checkCapacity': self._check_capacity
        }
    
    def _calculate_duration(self, process_time, setup_time, result_var):
        """처리 시간 + 준비 시간 계산"""
        try:
            total_time = float(process_time) + float(setup_time)
            return {result_var: total_time}
        except ValueError:
            return {}
    
    def _optimize_route(self, start_location, end_location, result_var):
        """최적 경로 계산 (단순화된 버전)"""
        # 실제로는 복잡한 최적화 알고리즘 사용
        route_time = abs(hash(start_location + end_location)) % 20 + 5
        return {result_var: route_time}
    
    def _check_capacity(self, resource, required_amount, result_var):
        """자원 용량 확인"""
        # 자원 용량 체크 로직
        available = self.get_resource_capacity(resource)
        sufficient = available >= float(required_amount)
        return {result_var: sufficient}

# 사용 예제
extended_engine = ExtendedSWRLInferenceEngine()

# 커스텀 함수를 사용한 규칙
duration_rule = parser.parse_rule_string(
    "hasProcessingTime(?p, ?pt) ∧ hasSetupTime(?p, ?st) ∧ calculateDuration(?pt, ?st, ?total) → hasTotalDuration(?p, ?total)"
)

extended_engine.add_rule(duration_rule)
```

이 가이드를 통해 SWRL Engine의 모든 기능을 효과적으로 활용할 수 있습니다. 추가 질문이나 고급 사용 사례가 있으시면 언제든지 문의하세요!