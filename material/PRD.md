# Input Source 요구사항 정의서
## 온톨로지 기반 제조 시뮬레이션 자동 생성을 위한 입력 정보 명세

> **목적**: 미정의 input source가 온톨로지+SWRL 추론을 통해 자동으로 시뮬레이션 시나리오를 생성하기 위해 필요한 정보를 체계적으로 정의

---

## 🎯 시스템 아키텍처 개요

```
Input Source (미정의) 
    ↓
온톨로지 + SWRL 규칙 추론
    ↓
시뮬레이션 구성 정보 자동 생성
    ↓  
SimPy 기반 제조 시뮬레이션 실행
```

---

## 📋 1. 제품 및 목표 정의 (Product & Objective Definition)

### 1.1 목표 제품 정보
```yaml
target_product:
  name: "제품명"
  type: "제품 유형 (예: 냉장고, 자동차 부품, 전자제품)"
  specifications:
    - 크기/규격
    - 재질 요구사항
    - 품질 기준
  quantity: "생산 목표 수량"
  deadline: "납기 목표"
```

**기존 scenario.py 매핑**:
- `create_pipeline_refrigerator_scenario()` → 냉장고 제조공정
- 4개 생산라인 → quantity 및 throughput 요구사항 반영

### 1.2 제품 구조 정보 (BOM - Bill of Materials)
```yaml
product_structure:
  components:
    - component_name: "구성품명"
      material_type: "소재 (Steel, Plastic, etc.)"
      dimensions: "치수 정보"
      quantity_per_product: "제품당 필요 수량"
      quality_requirements: "품질 요구사항"
```

**SWRL 규칙 연계**: 
- 규칙 32-45 (Production Flow & Workflow)
- 규칙 46-52 (Inventory & Supply Chain Management)

---

## 🏭 2. 제조 공정 요구사항 (Manufacturing Process Requirements)

### 2.1 필수 제조 공정 정보
```yaml
required_processes:
  - process_type: "공정 유형"
    operations:
      - "Blanking (블랭킹)"
      - "Drawing (드로잉)" 
      - "Piercing (피어싱)"
      - "Assembly (조립)"
      - "Quality Check (품질검사)"
    sequence_constraints: "공정 순서 제약사항"
    parallel_capability: "병렬 처리 가능 여부"
```

**기존 코드 연계**:
- `scenario_processes.py` → 공정 정의 및 파이프라인 구성
- MaterialSupplyManager → 자재 공급 관리

### 2.2 공정별 세부 파라미터
```yaml
process_parameters:
  processing_time:
    blanking: "10시간"
    drawing: "15시간"  
    piercing: "12시간"
  resource_requirements:
    machine_type: "필요 장비 유형"
    skill_level: "작업자 숙련도"
    tooling: "필요 도구/금형"
```

**SWRL 규칙 적용**:
- 규칙 1-11 (Process Scheduling & Planning)
- 규칙 25-31 (Quality Control & Validation)

---

## 🔧 3. 자원 및 설비 정보 (Resource & Equipment Information)

### 3.1 사용 가능한 제조 자원
```yaml
available_resources:
  machines:
    - machine_id: "장비 식별자"
      machine_type: "장비 유형 (Press, CNC, Welding, etc.)"
      capacity: "처리 능력"
      availability: "가용 시간"
      capabilities: "수행 가능 작업"
  
  transport_systems:
    capacity: "운송 시스템 용량"
    speed: "운송 속도"
    coverage: "운송 가능 범위"
    
  storage_facilities:
    raw_material_buffer: "원자재 저장 용량"
    work_in_process_buffer: "재공품 저장 용량"
    finished_goods_buffer: "완제품 저장 용량"
```

**기존 구현 매핑**:
- `scenario_resources.py` → 자원 정의 및 관리
- `AdvancedResourceManager` → 자원 할당 및 관리

### 3.2 자원 제약사항
```yaml
resource_constraints:
  capacity_limits: "용량 제한사항"
  availability_windows: "가용 시간대"
  maintenance_schedules: "정비 일정"
  skill_requirements: "필요 기술 수준"
```

**SWRL 규칙 연계**:
- 규칙 12-24 (Resource Management & Allocation)
- 규칙 53-67 (Predictive Maintenance & Equipment Management)

---

## 📊 4. 생산 계획 및 제약조건 (Production Planning & Constraints)

### 4.1 생산 목표 및 일정
```yaml
production_goals:
  target_throughput: "목표 처리량 (units/hour)"
  production_lines: "생산라인 수"
  shift_patterns: "근무 패턴"
  campaign_duration: "생산 캠페인 기간"
```

### 4.2 운영 제약조건
```yaml
operational_constraints:
  quality_standards: "품질 기준"
  safety_requirements: "안전 요구사항"
  environmental_limits: "환경 제약사항"
  regulatory_compliance: "규제 준수사항"
```

**SWRL 규칙 적용**:
- 규칙 68-80 (Constraints & Validation)
- 규칙 81-93 (Energy & Sustainability)

---

## 🔄 5. 공정 흐름 및 로직 (Process Flow & Logic)

### 5.1 워크플로우 정의
```yaml
workflow_definition:
  process_sequence:
    - step: "공정 단계"
      inputs: "필요 입력물"
      outputs: "생성 출력물"
      resources: "사용 자원"
      duration: "소요 시간"
      
  decision_points:
    - condition: "판단 조건"
      true_path: "조건 만족시 경로"
      false_path: "조건 불만족시 경로"
```

### 5.2 파이프라인 구성 정보
```yaml
pipeline_configuration:
  pipeline_depth: "파이프라인 깊이"
  buffer_sizes: "단계별 버퍼 크기"
  synchronization_points: "동기화 지점"
  parallel_streams: "병렬 처리 스트림 수"
```

**기존 구현 참조**:
- `start_all_pipeline_generators()` → 4개 라인 파이프라인 생성
- 10시간 간격 연속 주문 공급 시스템

---

## 📈 6. 성능 및 최적화 요구사항 (Performance & Optimization Requirements)

### 6.1 성능 목표
```yaml
performance_targets:
  cycle_time: "사이클 타임 목표"
  utilization_rate: "설비 가동률 목표"
  quality_yield: "품질 수율 목표"
  energy_efficiency: "에너지 효율 목표"
```

### 6.2 최적화 우선순위
```yaml
optimization_priorities:
  - "처리량 최대화"
  - "품질 향상"
  - "비용 최소화"
  - "에너지 효율성"
  - "납기 준수"
```

**SWRL 규칙 연계**:
- 규칙 94-102 (Decision Support)
- 규칙 103-119 (Real-time Control & Monitoring)

---

## 🔍 7. 품질 및 검증 요구사항 (Quality & Validation Requirements)

### 7.1 품질 관리 정보
```yaml
quality_management:
  inspection_points: "검사 지점"
  quality_criteria: "품질 기준"
  defect_handling: "불량 처리 방법"
  statistical_control: "통계적 품질관리"
```

### 7.2 검증 및 테스트 요구사항
```yaml
validation_requirements:
  simulation_duration: "시뮬레이션 실행 시간"
  performance_metrics: "성능 측정 지표"
  validation_scenarios: "검증 시나리오"
  acceptance_criteria: "승인 기준"
```

---

## 🤖 8. 자동화 및 지능화 요구사항 (Automation & Intelligence Requirements)

### 8.1 자동화 수준
```yaml
automation_level:
  process_automation: "공정 자동화 정도"
  material_handling: "자재 취급 자동화"
  quality_control: "품질관리 자동화"
  decision_making: "의사결정 자동화"
```

### 8.2 지능형 기능
```yaml
intelligent_features:
  predictive_maintenance: "예지정비"
  adaptive_scheduling: "적응형 스케줄링"
  real_time_optimization: "실시간 최적화"
  anomaly_detection: "이상 탐지"
```

---

## 📝 9. Input Source 데이터 구조 예시

### 9.1 JSON 형태 입력 예시
```json
{
  "project_info": {
    "name": "냉장고 제조 시뮬레이션",
    "target_product": "냉장고",
    "production_volume": 1000,
    "timeline": "30일"
  },
  "manufacturing_requirements": {
    "processes": ["Blanking", "Drawing", "Piercing", "Assembly"],
    "quality_standards": "ISO 9001",
    "throughput_target": "100 units/day"
  },
  "resource_availability": {
    "machines": 4,
    "transport_capacity": 10,
    "workers": 20,
    "shifts": 3
  },
  "constraints": {
    "budget_limit": 1000000,
    "time_limit": "30 days",
    "quality_requirement": "99.5%"
  }
}
```

### 9.2 YAML 형태 입력 예시
```yaml
manufacturing_scenario:
  product:
    name: "냉장고"
    components: ["Side Panel", "Back Sheet", "Top Cover"]
    materials: ["Steel Sheet", "Plastic", "Insulation"]
    
  processes:
    blanking:
      duration: 10
      resources: ["Press Machine", "Operator"]
    drawing: 
      duration: 15
      resources: ["Drawing Machine", "Skilled Operator"]
    piercing:
      duration: 12
      resources: ["Piercing Press", "Operator"]
      
  layout:
    production_lines: 4
    parallel_processing: true
    pipeline_mode: true
```

---

## 🎯 10. 온톨로지 추론을 통한 자동 변환 프로세스

### 10.1 추론 단계
1. **Input Parsing**: Input Source → 온톨로지 인스턴스 생성
2. **SWRL Rule Application**: 119개 규칙을 통한 추론 실행
3. **Scenario Generation**: 추론 결과 → SimPy 시뮬레이션 컴포넌트
4. **Validation**: 생성된 시나리오의 일관성 검증

### 10.2 기대 결과
- **자동 공정 순서 결정**: SWRL 규칙 32-45 적용
- **최적 자원 할당**: SWRL 규칙 12-24 적용  
- **품질 관리 포인트**: SWRL 규칙 25-31 적용
- **실시간 모니터링**: SWRL 규칙 103-119 적용

---

## ✅ 구현 검증 기준

### 검증 항목
- [ ] Input Source로부터 완전한 시나리오 자동 생성
- [ ] 기존 scenario.py와 동일한 수준의 시뮬레이션 실행
- [ ] SWRL 규칙 기반 최적화 적용
- [ ] 다양한 제조업 도메인으로 일반화 가능
- [ ] 한국어 로그 및 결과 출력

이 문서는 온톨로지 기반 제조 시뮬레이션 자동 생성 시스템의 완전한 구현을 위한 
입력 요구사항의 체계적 정의를 제공합니다.