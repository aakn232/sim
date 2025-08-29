# 온톨로지 기반 시뮬레이션 자동 생성을 위한 SWRL 규칙 세트

## 개요

이 문서는 manufacturing-simulation-framework의 시뮬레이션 자동 생성을 위해 선별되고 설계된 SWRL (Semantic Web Rule Language) 규칙들을 정리합니다. 총 20개의 규칙으로 구성되어 있으며, 기존 swrl_rules.pdf에서 선별된 8개 규칙과 시뮬레이션 프레임워크에 특화된 12개의 신규 규칙이 포함되어 있습니다.

## 목적

- BOM, 라우팅 등의 표준 제조 정보로부터 SimPy 기반 시뮬레이션을 자동 생성
- scenario 폴더의 냉장고 제조 시뮬레이션과 동등한 결과 생성
- Pellet 추론기를 통한 논리적 무결성 보장

---

## A. 핵심 추론 규칙 (기존 규칙 선별)

### A1. 공정 순서 추론 그룹

#### 규칙 34: 제품 흐름 기반 공정 순서
```swrl
Process(?p1) ∧ Process(?p2) ∧ Product(?item) ∧ 
hasOutput(?p1, ?item) ∧ hasInput(?p2, ?item) 
→ precedes(?p1, ?p2)
```
**적용 목적**: ProcessChain (`>>`) 연산자 구성

#### 규칙 41: 라우팅 기반 공정 순서
```swrl
ProcessRoute(?route) ∧ hasStep(?route, ?step1) ∧ hasStep(?route, ?step2) ∧ 
stepOrder(?step1, ?order1) ∧ stepOrder(?step2, ?order2) ∧ 
swrlb:lessThan(?order1, ?order2)
→ precedes(?step1, ?step2)
```
**적용 목적**: 라우팅 정보 기반 순서 결정

#### 규칙 43: BOM 계층 기반 선후 관계
```swrl
BOMItem(?parent) ∧ BOMItem(?child) ∧ hasComponent(?parent, ?child) ∧ 
requiresProcess(?child, ?p1) ∧ requiresProcess(?parent, ?p2)
→ precedes(?p1, ?p2)
```
**적용 목적**: BOM 계층 기반 공정 순서 추론

### A2. 자원 할당 추론 그룹

#### 규칙 1: 기계 능력 기반 할당
```swrl
Operation(?op) ∧ Machine(?m) ∧ Capability(?cap) ∧ 
requiresCapability(?op, ?cap) ∧ hasCapability(?m, ?cap) ∧ 
hasStatus(?m, "Available")
→ assignResource(?op, ?m)
```
**적용 목적**: 기계 타입별 능력 매칭 (PressMachine, AssemblyRobot 등)

#### 규칙 12: 용량 기반 자원 할당
```swrl
Process(?p) ∧ Machine(?m) ∧ 
requiredCapacity(?p, ?reqCap) ∧ hasCapacity(?m, ?availCap) ∧ 
swrlb:greaterThanOrEqual(?availCap, ?reqCap) ∧ isAvailable(?m, true)
→ canAssign(?p, ?m)
```
**적용 목적**: 용량 기반 자원 할당

#### 규칙 13: 우선순위 기반 자원 선택
```swrl
Process(?p) ∧ Machine(?m1) ∧ Machine(?m2) ∧ 
canAssign(?p, ?m1) ∧ canAssign(?p, ?m2) ∧ 
hasPriority(?m1, ?priority1) ∧ hasPriority(?m2, ?priority2) ∧ 
swrlb:greaterThan(?priority1, ?priority2)
→ preferResource(?p, ?m1)
```
**적용 목적**: 우선순위 기반 자원 선택

### A3. 운송 및 공급망 그룹

#### 규칙 33: 위치 기반 운송 필요성 감지
```swrl
Process(?p1) ∧ Process(?p2) ∧ Product(?item) ∧ 
precedes(?p1, ?p2) ∧ hasLocation(?p1, ?loc1) ∧ hasLocation(?p2, ?loc2) ∧ 
hasOutput(?p1, ?item) ∧ hasInput(?p2, ?item) ∧ differentFrom(?loc1, ?loc2)
→ requiresTransport(?item, ?loc1, ?loc2)
```
**적용 목적**: 운송 필요성 감지 및 TransportProcess 생성

#### 규칙 85: 임계값 기반 자재 보충
```swrl
Material(?m) ∧ Buffer(?b) ∧ isStoredIn(?m, ?b) ∧ 
currentStock(?b, ?stock) ∧ hasMinThreshold(?b, ?threshold) ∧ 
swrlb:lessThan(?stock, ?threshold)
→ needsReplenishment(?b)
```
**적용 목적**: MaterialSupplyManager 기반 자재 보충

---

## B. 시뮬레이션 특화 신규 규칙

### B1. 버퍼 매핑 그룹

#### 규칙 B1: 연속 공정 간 버퍼 매핑
```swrl
Process(?p1) ∧ Process(?p2) ∧ Product(?item) ∧ Buffer(?b) ∧ 
precedes(?p1, ?p2) ∧ hasOutput(?p1, ?item) ∧ hasInput(?p2, ?item) ∧ 
hasBufferType(?b, "intermediate") ∧ canStore(?b, ?item)
→ storeOutput(?p1, ?b) ∧ consumeInput(?p2, ?b)
```
**적용 목적**: `add_input_buffer_mapping`, `add_output_buffer_mapping` 정보 생성

#### 규칙 B2: 버퍼 용량 검증
```swrl
Process(?p) ∧ Buffer(?b) ∧ Product(?item) ∧ 
storeOutput(?p, ?b) ∧ hasOutput(?p, ?item) ∧ outputQuantity(?p, ?item, ?qty) ∧ 
hasCapacity(?b, ?capacity) ∧ currentStock(?b, ?stock) ∧ 
swrlb:add(?newStock, ?stock, ?qty) ∧ swrlb:lessThanOrEqual(?newStock, ?capacity)
→ validBufferMapping(?p, ?b)
```
**적용 목적**: 버퍼 용량 초과 방지

### B2. 파이프라인 워크플로우 그룹

#### 규칙 P1: 파이프라인 라인 생성
```swrl
ProductionTarget(?target) ∧ requiredLines(?target, ?lineCount) ∧ 
ProcessSequence(?seq) ∧ appliesToProduct(?seq, ?target) ∧ 
swrlb:greaterThan(?lineCount, 1)
→ createPipelineLines(?target, ?seq, ?lineCount)
```
**적용 목적**: 4개 라인 파이프라인 시스템 생성

#### 규칙 P2: 라인별 자원 복제
```swrl
PipelineSystem(?system) ∧ hasLine(?system, ?line) ∧ Process(?process) ∧ 
belongsToLine(?process, "template") ∧ requiredMachine(?process, ?machineType) ∧ 
lineNumber(?line, ?num)
→ createLineProcess(?process, ?line) ∧ assignLineResource(?process, ?line, ?machineType)
```
**적용 목적**: 각 라인별 독립적인 프로세스와 자원 생성

### B3. 동적 주문 생성 그룹

#### 규칙 O1: 연속 주문 생성
```swrl
ProductionLine(?line) ∧ hasFirstProcess(?line, ?firstProcess) ∧ 
hasProcessingTime(?firstProcess, ?interval) ∧ ProductionTarget(?target) ∧ 
assignedToLine(?target, ?line)
→ createContinuousOrders(?line, ?target, ?interval)
```
**적용 목적**: 각 라인마다 독립적인 연속 주문 생성 (10시간 간격)

#### 규칙 O2: 파이프라인 동기화
```swrl
PipelineSystem(?system) ∧ hasLines(?system, ?lineCount) ∧ 
ContinuousOrder(?order) ∧ belongsToSystem(?order, ?system) ∧ 
orderSequence(?order, ?seq) ∧ swrlb:mod(?seq, ?lineCount, ?lineIndex)
→ assignOrderToLine(?order, ?lineIndex)
```
**적용 목적**: 파이프라인 효과를 위한 주문 동기화

### B4. 운송 프로세스 그룹

#### 규칙 T1: 운송 타입 선택
```swrl
TransportTask(?task) ∧ hasDistance(?task, ?distance) ∧ 
swrlb:greaterThan(?distance, 50.0) ∧ hasUrgency(?task, ?urgency) ∧ 
swrlb:greaterThan(?urgency, 0.7)
→ preferTransportType(?task, "AGV")
```
**적용 목적**: AGV vs Conveyor 선택 기준

#### 규칙 PT2: 운송 시간 계산
```swrl
TransportProcess(?tp) ∧ hasLoadingTime(?tp, ?lt) ∧ hasTransportTime(?tp, ?tt) ∧ 
hasUnloadingTime(?tp, ?ut) ∧ swrlb:add(?total1, ?lt, ?tt) ∧ 
swrlb:add(?totalTime, ?total1, ?ut)
→ hasTotalProcessingTime(?tp, ?totalTime)
```
**적용 목적**: loading + transport + unloading 시간 자동 계산

### B5. 시뮬레이션 검증 그룹

#### 규칙 R2: 자원 충돌 방지
```swrl
Process(?p1) ∧ Process(?p2) ∧ Machine(?m) ∧ 
assignedResource(?p1, ?m) ∧ assignedResource(?p2, ?m) ∧ 
differentFrom(?p1, ?p2) ∧ hasExecutionTime(?p1, ?time1) ∧ 
hasExecutionTime(?p2, ?time2) ∧ timeOverlap(?time1, ?time2, true)
→ resourceConflict(?p1, ?p2, ?m)
```
**적용 목적**: 동일 자원에 대한 시간 충돌 감지

#### 규칙 Q2: 시뮬레이션 검증
```swrl
GeneratedSimulation(?sim) ∧ hasProcess(?sim, ?process) ∧ hasResource(?sim, ?resource) ∧ 
Process(?process) ∧ requiredResource(?process, ?resourceType) ∧ 
hasType(?resource, ?resourceType) ∧ isAssigned(?process, ?resource)
→ validResourceAssignment(?sim, ?process, ?resource)
```
**적용 목적**: 생성된 시뮬레이션의 유효성 검증

### B6. 특수 공정 처리 그룹

#### 규칙 PT1: 조립 공정 입력 비율
```swrl
AssemblyProcess(?ap) ∧ hasInput(?ap, ?component) ∧ inputQuantity(?ap, ?component, ?qty) ∧ 
hasOutput(?ap, ?assembly) ∧ outputQuantity(?ap, ?assembly, 1) ∧ 
swrlb:greaterThan(?qty, 1)
→ isMultiInputAssembly(?ap)
```
**적용 목적**: 다대일 조립 공정 처리 (4개 부품 → 1개 조립품)

#### 규칙 Q1: 품질 검사 삽입
```swrl
Process(?p) ∧ hasOutput(?p, ?product) ∧ ProductType(?product, "finished") ∧ 
QualityRequirement(?product, ?requirement) ∧ hasInspectionProcess(?requirement, ?inspection)
→ insertAfterProcess(?p, ?inspection)
```
**적용 목적**: 완제품에 대한 자동 품질 검사 삽입

---

## C. 규칙 실행 순서 및 우선순위

### 1단계: 기본 구조 추론 (높은 우선순위)
1. **공정 순서 추론** - 규칙 34, 41, 43
2. **자원 할당 추론** - 규칙 1, 12, 13  
3. **파이프라인 생성** - P1, P2

### 2단계: 상세 매핑 추론 (중간 우선순위)
4. **버퍼 매핑** - B1, B2
5. **운송 요구사항** - 규칙 33, T1, PT2
6. **주문 생성** - O1, O2

### 3단계: 검증 및 최적화 (낮은 우선순위)
7. **충돌 검사** - R2
8. **시뮬레이션 검증** - Q2
9. **품질 관리** - Q1, PT1
10. **공급망 관리** - 규칙 85

---

## D. 구현 고려사항

### D1. 필수 온톨로지 구조

**클래스 계층:**
- `ManufacturingEntity`
  - `Process`: ManufacturingProcess, AssemblyProcess, TransportProcess, QualityControlProcess
  - `Resource`: Machine, Worker, Transport, Buffer, Tool
  - `Product`: RawMaterial, SemiFinishedProduct, FinishedProduct
  - `ProductionSystem`: PipelineSystem, ProductionLine

**Object Properties:**
- `precedes`: (Domain: Process, Range: Process) - 공정 선후 관계
- `hasInput`, `hasOutput`: (Domain: Process, Range: Product) - 공정 입출력
- `usesResource`: (Domain: Process, Range: Resource) - 자원 사용
- `isStoredIn`: (Domain: Product, Range: Buffer) - 저장 위치
- `hasComponent`: (Domain: Product, Range: Product) - BOM 구조

**Data Properties:**
- `hasProcessingTime`: (Domain: Process, Range: float) - 처리 시간
- `hasCapacity`: (Domain: Resource, Range: int) - 자원 용량
- `hasLoadingTime`, `hasTransportTime`, `hasUnloadingTime`: 운송 시간
- `inputQuantity`, `outputQuantity`: 입출력 수량

### D2. SimPy 코드 매핑 테이블

| 추론 결과 | SimPy 코드 패턴 |
|-----------|-----------------|
| `precedes(P1, P2)` | `P1 >> P2` |
| `assignResource(P, M)` | `ManufacturingProcess(..., machines=[M])` |
| `storeOutput(P, B)` | `P.add_output_buffer_mapping(product, B, qty)` |
| `consumeInput(P, B)` | `P.add_input_buffer_mapping(product, B, qty)` |
| `createPipelineLines(T, S, 4)` | `[S for i in range(4)]` |
| `requiresTransport(Item, L1, L2)` | `TransportProcess(..., from_location=L1, to_location=L2)` |
| `createContinuousOrders(L, T, 10)` | `ContinuousOrderGenerator(target=T, interval=10)` |

### D3. Pellet 추론기 통합 사항

1. **추론 성능**: 20개 규칙의 단계별 순차 실행
2. **규칙 충돌**: 동일 개체에 대한 다중 추론 결과 우선순위 처리
3. **동적 추론**: 시뮬레이션 실행 중 실시간 규칙 적용
4. **검증 로직**: 추론 결과의 일관성 및 완전성 확인

---

## E. 다음 구현 단계

1. **온톨로지 클래스/프로퍼티 구현**: manufacturing_ontology.owl 파일 생성
2. **Pellet 추론 엔진 통합**: owlready2를 사용한 추론 시스템 구현
3. **SimPy 코드 생성기 개발**: 추론 결과를 scenario와 동등한 SimPy 코드로 변환
4. **JSON 입력 처리기 구현**: BOM/라우팅 정보를 온톨로지 인스턴스로 변환하는 InputHandler
5. **검증 시스템 구축**: 생성된 시뮬레이션과 기존 scenario 결과 비교 검증

이 SWRL 규칙 세트를 기반으로 scenario 폴더의 냉장고 제조 시뮬레이션과 동등한 자동 생성이 가능할 것입니다.