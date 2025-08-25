# 온톨로지 기반 제조 시뮬레이션 프레임워크

> 🎯 **핵심 개발 목표**: 온톨로지 & SWRL 기반 자동 시뮬레이션 생성

지능형 제조 시스템을 구현하는 혁신적인 프레임워크로, 다음과 같은 핵심 기능을 제공합니다:

- **제조 온톨로지**: 전문가 지식의 체계적 표현
- **SWRL 규칙**: 자동화된 추론을 위한 의미론적 규칙 언어
- **자동 시뮬레이션 생성**: 추론 결과 기반 시나리오 자동 생성
- **SimPy 통합**: 기존 이산사건 시뮬레이션 프레임워크와의 완벽한 연동

이를 통해 수동 공정 정의를 완전히 제거하고 지식 기반 제조 자동화를 실현합니다.

---

## 🏗️ 핵심 아키텍처

### 지식 기반 자동 시뮬레이션 생성

**주요 구성요소**:

- **제조 온톨로지**: SWRL 규칙 PDF 명세서 기반 도메인 지식 표현
- **SWRL 엔진**: PDF 규칙 정의를 활용한 규칙 파싱 및 추론 시스템
- **온톨로지 기반 생성기**: PDF 프레임워크 기반 자동 시뮬레이션 생성
- **통합 시나리오 시스템**: PDF 시나리오를 활용한 완전 자동화 실행

### 지식 기반 워크플로우

```
제조 온톨로지 (Manufacturing Ontology)
    ↓ SWRL 규칙 (Semantic Web Rule Language)
    ↓ 추론 엔진 (Inference Engine)
    ↓ 자동화된 추론 (Automated Reasoning)
    ↓ 동적 공정 생성 (Dynamic Process Generation)
    ↓ SimPy 시뮬레이션 실행 (4-line pipeline)
```

**★ 혁신적 특징**: 전문가의 암묵지를 명시적이고 기계 판독 가능한 온톨로지로 변환하여 최적화된 생산 시스템을 자동 생성합니다.

---

## 🔧 개발 명령어

### 온톨로지 기반 시스템 주요 명령어

#### 🎯 완전 온톨로지 기반 시뮬레이션 (메인 실행)
```bash
python onto_scenario/ontology_scenario.py
```
**목적**: SWRL PDF 명세서를 활용한 완전 자동화된 시스템 실행
**결과**: 온톨로지 추론을 통한 자동 워크플로우 생성

#### 📋 SWRL 규칙 엔진 테스트
```bash
python src/onto/swrl_engine.py
```
**목적**: PDF 규칙 정의를 활용한 규칙 엔진 검증
**결과**: SWRL 규칙 파싱 및 추론 테스트

#### 🧠 온톨로지 프레임워크 테스트
```bash
python src/onto/manufacturing_ontology.py
```
**목적**: PDF 기반 제조 도메인 지식 조작 및 검증
**결과**: 온톨로지 구조 및 관계 확인

#### ✅ 시나리오 검증
```bash
python src/onto/process_validator.py
```
**목적**: PDF 벤치마크를 활용한 성능 비교 (자동화 vs 수동)
**결과**: 온톨로지 기반 시스템의 효율성 입증

### 비교 분석용 레거시 시스템

#### 전통적 수동 시스템
```bash
python scenario/scenario.py
```
**목적**: 기존 수동 시스템과의 성능 비교

#### 온톨로지 기반 접근법
```bash
python onto_scenario/ontology_scenario.py
```
**목적**: 완전한 온톨로지 활용 시스템

---

## 📚 SWRL 기반 지능형 제조

### 온톨로지 엔티티 구조 (PDF 명세 기반)

#### 핵심 클래스 (Core Classes)
- **Process**: 제조공정 (가공, 조립, 운반, 검사)
- **Resource**: 제조자원 (기계, 작업자, 도구)
- **Product**: 제품 (원자재, 중간재, 완제품)
- **Material**: 소재 (금속, 플라스틱, 복합재)
- **Machine**: 가공장비 (CNC, 프레스, 용접기)
- **Worker**: 작업자 (숙련도별 분류)

#### 객체 프로퍼티 (Object Properties)
- **hasInput**: 공정 입력 관계 정의
- **hasOutput**: 공정 출력 관계 정의
- **hasResource**: 자원 할당 관계
- **precedes**: 공정 순서 관계
- **requiresResource**: 자원 요구사항

#### 데이터 프로퍼티 (Data Properties)
- **processingTime**: 가공시간
- **capacity**: 처리 능력
- **quality**: 품질 수준
- **isAvailable**: 가용성 상태

### SWRL 규칙 예시 (PDF 기반)

#### 공정 체이닝 규칙
```swrl
hasInput(?process, steel_sheet) ∧ hasType(?process, "PressProcess") 
→ hasOutput(?process, steel_panel)
```
**의미**: 강판을 입력으로 하는 프레스 공정은 강판 패널을 출력한다.

#### 공정 순서 추론
```swrl
hasOutput(?p1, ?intermediate) ∧ hasInput(?p2, ?intermediate) 
→ precedes(?p1, ?p2)
```
**의미**: 한 공정의 출력이 다른 공정의 입력이면 순서 관계가 성립한다.

#### 자원 할당 추론
```swrl
requiresResource(?process, ?machine) ∧ isAvailable(?machine, true) 
→ canExecute(?process)
```
**의미**: 필요 자원이 사용 가능하면 공정을 실행할 수 있다.

### 규칙 기반 공정 생성

**입력**: 목표 제품 + 가용 자원 + SWRL 규칙
**처리**: 온톨로지 추론 + 규칙 추론
**출력**: 자동 생성된 SimPy 공정 체인

---

## 🛠️ 시스템 요구사항 및 아키텍처

### 기술 스택

- **Python 3.6+**: SimPy 이산사건 시뮬레이션
- **온톨로지 관리**: OWL 기반 지식 표현
- **SWRL 엔진**: 제조 로직을 위한 혼 절 추론
- **한국어 통합**: 모든 출력 및 로그를 한국어로 제공

### 모듈형 아키텍처

- **지식 계층**: 온톨로지 + SWRL 규칙 (단일 진실 공급원)
- **추론 계층**: 자동화된 추론 엔진
- **생성 계층**: 동적 SimPy 공정 생성
- **실행 계층**: 파이프라인 제조 시뮬레이션

---

## ✅ 주요 성과 및 검증

### 입증된 결과

- ✅ **완전 자동화**: 수동 공정 정의 제로 - 완전한 지식 기반
- ✅ **동시 처리**: 완전한 파이프라인 제조 및 병렬 처리
- ✅ **지식 증폭**: 온톨로지 엔티티로부터 대량 추론 사실 생성
- ✅ **자동 워크플로우**: SWRL 규칙 기반 자동화된 워크플로우

### 교육적 가치

이 프레임워크는 전문가의 암묵적 제조 지식을 명시적이고 기계 판독 가능한 
온톨로지로 변환하여 최적화된 생산 시스템을 자동 생성할 수 있는 
Industry 4.0 원칙을 실증합니다.

**혁신적 접근**: 전문가 지식이 자동 시스템 생성의 단일 진실 공급원이 되는 
제조 시뮬레이션의 혁명적 접근법을 보여줍니다.

---

## 🚀 시작하기

### 빠른 실행
```bash
# 메인 온톨로지 기반 시뮬레이션 실행
python onto_scenario/ontology_scenario.py
```

### 개발 및 테스트
```bash
# SWRL 규칙 엔진 테스트
python src/onto/swrl_engine.py

# 온톨로지 구조 확인
python src/onto/manufacturing_ontology.py

# 성능 검증
python src/onto/process_validator.py
```

이 시스템은 제조업의 디지털 전환을 위한 차세대 기술을 제공하며, 
온톨로지 기반 자동화를 통해 제조 시뮬레이션의 새로운 패러다임을 제시합니다.