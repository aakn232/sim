# SWRL 기반 제조공정 자동생성 시스템 시작 가이드

## 🚀 빠른 시작

이 가이드는 SWRL 기반 제조공정 자동생성 시스템을 처음 사용하는 사용자를 위한 단계별 안내서입니다.

## 📋 시스템 요구사항

### 필수 요구사항
- **Python**: 3.6 이상
- **운영체제**: Windows 10/11, Linux, macOS
- **메모리**: 최소 2GB RAM (권장 4GB)
- **디스크 공간**: 최소 500MB

### 필수 Python 패키지
```bash
pip install simpy
```

### 선택적 패키지 (고급 기능용)
```bash
pip install matplotlib  # 시각화용
pip install pandas      # 데이터 분석용
pip install networkx    # 그래프 분석용
```

## 📁 프로젝트 구조 이해

```
manufacturing-simulation-framework/
├── scenario/                          # 시뮬레이션 시나리오
│   ├── scenario.py                     # 메인 시나리오
│   ├── scenario_processes.py          # 공정 정의
│   └── scenario_resources.py          # 자원 정의
├── onto_scenario/                     # 온톨로지 기반 시나리오
│   └── ontology_scenario.py          # 온톨로지 시나리오
├── src/                               # 소스 코드
│   ├── core/                          # 핵심 모듈
│   ├── onto/                          # 온톨로지 관련 모듈
│   │   ├── swrl_engine.py            # SWRL 엔진
│   │   ├── manufacturing_ontology.py  # 온톨로지
│   │   ├── process_generator.py       # 동적 공정 생성기
│   │   └── process_validator.py       # 검증기
│   ├── Processes/                     # 공정 클래스들
│   ├── Resource/                      # 자원 클래스들
│   └── Flow/                         # 워크플로우 관리
├── docs/                             # 문서
└── SWRL_SYSTEM_DOCUMENTATION.md      # 메인 문서
```

## 🏃‍♂️ 5분 만에 시작하기

### 1단계: 기본 시뮬레이션 실행

```bash
# 프로젝트 디렉토리로 이동
cd manufacturing-simulation-framework

# 기존 시나리오 실행 (비교 기준)
python scenario/scenario.py
```

**출력 예제:**
```
### 파이프라인 기반 냉장고 제조공정 시뮬레이션 시작 ###
=== 파이프라인 연속 주문 공급 시작 ===
4개 라인에서 각각 연속적인 주문이 파이프라인을 통과합니다...
[시간 0.0] [라인 0] SidePanel 주문1 파이프라인 진입
[시간 10.0] [라인 0] SidePanel 주문2 파이프라인 진입
...
### 파이프라인 시뮬레이션 완료 ###
```

### 2단계: 온톨로지 시나리오 실행

```bash
# 온톨로지 기반 지능형 시나리오 실행
python onto_scenario/ontology_scenario.py
```

**출력 예제:**
```
### 온톨로지 기반 냉장고 제조공정 시뮬레이션 시작 ###
=== 온톨로지 컴포넌트 초기화 시작 ===
1. 제조 온톨로지 초기화...
2. SWRL 추론 엔진 초기화...
3. 동적 공정 생성기 초기화...
=== 동적 워크플로우 생성: ['side_panel', 'back_panel', 'top_cover', 'top_support'] ===
동적 프로세스 생성 중: Process_842 (manufacturing)
  ✓ side_panel 워크플로우 생성 완료
...
### SWRL 기반 시뮬레이션 완료 ###
```

### 3단계: 성능 비교 검증

```bash
# 두 시나리오 비교 검증 실행
python src/core/process_validator.py
```

**출력 예제:**
```
=== 공정 비교 검증 시작 ===
1. 기존 시나리오 실행 중...
2. SWRL 시나리오 실행 중...
3. 결과 비교 분석 중...

=== 검증 결과 요약 ===
검증 상태: ✅ 통과
처리율 변화: +1.4%
기존 시나리오 제품 생산: 375개
SWRL 시나리오 제품 생산: 380개

검증 보고서 생성 완료: validation_report_20240824_143022.md
```

## 🎓 첫 번째 사용자 정의 규칙 만들기

### 간단한 SWRL 규칙 작성

```python
# custom_rules_example.py 파일 생성
from src.onto.swrl_engine import SWRLParser, create_manufacturing_swrl_engine

# 1. SWRL 엔진 초기화
engine = create_manufacturing_swrl_engine()
parser = SWRLParser()

# 2. 사용자 정의 규칙 작성
custom_rules = [
    # 우선순위 기반 자원 할당
    "hasPriority(?order, ?priority) ∧ greaterThan(?priority, 8) ∧ hasResource(?process, ?machine) → priorityAssignment(?process, ?machine)",
    
    # 품질 기반 공정 선택
    "hasQualityRequirement(?product, ?level) ∧ greaterThan(?level, 0.95) ∧ hasCapability(?process, ?capability) ∧ greaterThan(?capability, ?level) → selectProcess(?product, ?process)",
    
    # 에너지 효율성 규칙
    "hasEnergyConsumption(?machine, ?consumption) ∧ lessThan(?consumption, 50) → energyEfficientMachine(?machine)"
]

# 3. 규칙 추가 및 테스트
print("사용자 정의 SWRL 규칙 추가 중...")
for i, rule_str in enumerate(custom_rules):
    try:
        rule = parser.parse_rule_string(rule_str, f"custom_rule_{i+1}")
        engine.add_rule(rule)
        print(f"✅ 규칙 {i+1} 추가 성공: {rule.description}")
    except Exception as e:
        print(f"❌ 규칙 {i+1} 추가 실패: {e}")

# 4. 관련 사실 추가
facts = [
    ("hasPriority", "urgent_order_1", "9"),
    ("hasQualityRequirement", "premium_product", "0.97"),
    ("hasEnergyConsumption", "eco_machine_1", "45")
]

for fact in facts:
    engine.add_fact(*fact)

print("사용자 정의 규칙 시스템 준비 완료!")
```

실행:
```bash
python custom_rules_example.py
```

## 🔧 개발 환경 설정

### VS Code 설정 (권장)

`.vscode/settings.json` 파일 생성:
```json
{
    "python.defaultInterpreterPath": "python",
    "python.linting.enabled": true,
    "python.linting.pylintEnabled": true,
    "python.formatting.provider": "black",
    "files.encoding": "utf8",
    "editor.insertSpaces": true,
    "editor.tabSize": 4
}
```

### Git 설정
```bash
git init
git add .
git commit -m "Initial SWRL manufacturing system setup"
```

### 환경 변수 설정 (선택사항)
```bash
# Windows
set PYTHONPATH=%PYTHONPATH%;C:\path\to\manufacturing-simulation-framework

# Linux/macOS
export PYTHONPATH=$PYTHONPATH:/path/to/manufacturing-simulation-framework
```

## 📊 첫 번째 시뮬레이션 결과 분석

시뮬레이션 실행 후 다음 파일들이 생성됩니다:

### 1. 로그 파일들
- `log/` 디렉토리에 마크다운 형식 로그
- 시간별 공정 실행 상황 기록

### 2. 검증 보고서
- `validation_report_[timestamp].md`
- 성능 비교 및 권장사항

### 3. 온톨로지 파일 (선택적 생성)
- `manufacturing_ontology.json`
- 생성된 제조 지식 백업

## 🎯 사용 사례별 빠른 가이드

### 사례 1: 새로운 제품 라인 추가

```python
# new_product_example.py
from onto_scenario.ontology_scenario import main
from src.onto.manufacturing_ontology import ManufacturingOntology
import simpy

# 1. 시뮬레이션 환경 준비
env = simpy.Environment()

# 2. 온톨로지 기반 시나리오 실행
# 상세 구현은 ontology_scenario.py 참조
main()

# 3. 커스텀 온톨로지 규칙 정의 예제

print("태블릿 제조 라인이 시스템에 추가되었습니다!")
```

### 사례 2: 자원 최적화

```python
# resource_optimization_example.py
from src.onto.manufacturing_ontology import create_manufacturing_ontology

# 1. 온톨로지 확장
ontology = create_manufacturing_ontology()

# 2. 효율성 메트릭 추가
ontology.add_data_property(
    "efficiency_rating",
    domain=["Machine"],
    data_types=["float"],
    description="기계 효율성 평가 (0.0-1.0)"
)

# 3. 기계별 효율성 설정
machines = ontology.get_individuals_of_class("Machine")
for machine_name in machines:
    machine = ontology.get_individual(machine_name)
    if machine:
        # 실제 데이터나 계산된 값 사용
        efficiency = 0.8 + (hash(machine_name) % 20) / 100  # 예시
        machine.set_property("efficiency_rating", efficiency)

print("자원 최적화 메트릭이 추가되었습니다!")
```

### 사례 3: 실시간 모니터링

```python
# monitoring_example.py
import time
from src.onto.process_validator import SimulationMonitor

# 실시간 모니터링 설정
def setup_real_time_monitoring(env):
    monitor = SimulationMonitor(env, "RealTime_Monitor")
    
    def monitoring_process():
        while True:
            current_time = env.now
            print(f"[모니터 {current_time:.1f}] 시뮬레이션 진행 중...")
            
            # 10시간마다 상태 보고
            yield env.timeout(10)
    
    env.process(monitoring_process())
    return monitor

# 사용법은 본 문서에서 확인
```

## 🐛 일반적인 문제 해결

### 문제 1: ModuleNotFoundError
```bash
ModuleNotFoundError: No module named 'src.core.swrl_engine'
```

**해결방법:**
```python
# 스크립트 상단에 추가
import sys
import os
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)
```

### 문제 2: SWRL 규칙 파싱 오류
```bash
ValueError: Invalid SWRL rule format
```

**해결방법:**
- 규칙 구문 확인: `조건1 ∧ 조건2 → 결론`
- 변수는 `?변수명` 형태로 작성
- 문자열은 `"문자열"` 형태로 작성

### 문제 3: 시뮬레이션 실행 오류
```bash
AttributeError: 'NoneType' object has no attribute 'execute'
```

**해결방법:**
```python
# 프로세스 생성 확인
if process is not None:
    env.process(process.execute(order))
else:
    print("프로세스 생성 실패 - 디버깅 필요")
```

## 📚 다음 단계

이제 기본적인 사용법을 익혔으므로, 다음 단계로 진행해보세요:

### 1. 고급 기능 학습
- [SWRL Engine 상세 가이드](swrl_engine_guide.md)
- [Manufacturing Ontology 사용 가이드](ontology_guide.md)
- [전체 시스템 문서](../SWRL_SYSTEM_DOCUMENTATION.md)

### 2. 실습 프로젝트
- 새로운 제조 도메인 추가 (자동차, 전자제품 등)
- 복잡한 SWRL 규칙 작성
- 커스텀 검증 메트릭 개발

### 3. 시스템 확장
- 새로운 프로세스 타입 추가
- 고급 최적화 알고리즘 통합
- 실시간 시각화 구현

### 4. 연구 및 개발
- Industry 4.0 기술 통합
- AI/ML 기반 공정 최적화
- IoT 센서 데이터 통합

## 🤝 커뮤니티 및 지원

### 문서 및 예제
- 모든 모듈에는 상세한 docstring 포함
- `examples/` 디렉토리의 실습 코드 참조
- 각 모듈의 `if __name__ == "__main__":` 부분에서 테스트 코드 확인

### 문제 신고
- 코드 주석 및 에러 메시지 확인
- 디버깅 정보와 함께 문제 상황 기록
- 재현 가능한 최소 코드 예제 준비

### 기여 방법
1. 새로운 SWRL 규칙 패턴 개발
2. 성능 최적화 제안
3. 문서 개선 및 예제 추가
4. 새로운 제조 도메인 온톨로지 기여

---

**축하합니다!** 🎉 

이제 SWRL 기반 제조공정 자동생성 시스템을 사용할 준비가 완료되었습니다. 이 혁신적인 시스템으로 제조 공정의 새로운 가능성을 탐험해보세요!

---

*이 시작 가이드가 도움이 되었다면, 고급 기능들도 살펴보시기 바랍니다. 질문이 있으시면 언제든지 문의하세요.*