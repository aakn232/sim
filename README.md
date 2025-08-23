# 제조 공정 시뮬레이션 프레임워크 (Manufacturing Simulation Framework)

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![SimPy](https://img.shields.io/badge/SimPy-4.0+-green.svg)](https://simpy.readthedocs.io/)
[![NumPy](https://img.shields.io/badge/NumPy-1.21.0+-orange.svg)](https://numpy.org/)
[![Matplotlib](https://img.shields.io/badge/Matplotlib-3.4.0+-red.svg)](https://matplotlib.org/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Version](https://img.shields.io/badge/Version-1.0.0-brightgreen.svg)](https://github.com/aakn232/sim/releases)

**SimPy 기반의 고급 제조업 시뮬레이션 프레임워크로, 파이프라인 기반 제조 공정을 모델링하여 실제 생산 환경을 정확하게 시뮬레이션합니다.**

## 🎯 프로젝트 목표

### 핵심 목표: 순차 배치 처리에서 파이프라인 제조로의 전환

이 프레임워크의 주요 목표는 기존의 순차적 배치 처리 방식에서 실제 제조 운영을 반영하는 진정한 파이프라인 기반 제조 시스템으로 발전시키는 것입니다:

## ✨ 주요 기능

### 🏗️ BaseProcess 통합 아키텍처 (핵심)

- **통합된 기반 클래스**: 모든 프로세스가 BaseProcess를 상속받아 일관성 보장
- **배치 처리**: 효율적인 다중 아이템 동시 처리 (`current_batch` 시스템)
- **우선순위 시스템**: 프로세스별 세밀한 우선순위 제어
- **실행 조건**: 동적 실행 조건 설정 및 검증
- **병렬 처리**: 안전한 병렬 실행 지원
- **통계 수집**: 자동화된 성능 지표 수집

### 🔗 프로세스 체이닝 & 워크플로우

- **`>>` 연산자**: 직관적인 프로세스 연결 문법 (`blanking >> drawing >> piercing`)
- **자동 운송**: 프로세스 간 자동 운송 시스템
- **워크플로우 관리**: 복합 제조 라인 구성 및 관리
- **Flow 모듈**: 고급 워크플로우 및 다중 그룹 플로우 지원

### 🎯 고급 자원 관리 (AdvancedResourceManager)

- **통합 자원 관리**: Machine, Worker, Transport, Buffer 등 모든 자원 통합 관리
- **자동 할당/해제**: 효율적인 자원 생명주기 관리
- **실시간 모니터링**: 자원 사용량, 가용성, 성능 지표 실시간 추적
- **자원 검증**: ResourceRequirement 기반 자원 요구사항 검증
- **동적 자원 조정**: 런타임 중 자원 추가/제거 및 재구성

### 🏭 완전한 제조 프로세스 지원

- **ManufacturingProcess**: 제조 공정 (절단, 드릴링, 가공 등)
- **AssemblyProcess**: 조립 공정 (부품 조립, 결합 등)
- **QualityControlProcess**: 품질 검사 (검사, 테스트, 승인 등)
- **TransportProcess**: 운송 공정 (이송, 운송, 물류 등)

### 📊 통합 데이터 수집 & 시각화

- **CentralizedStatistics**: 중앙화된 통계 수집 시스템
- **실시간 데이터**: 처리량, 대기시간, 가동률, 품질 지표
- **고급 시각화**: 선 그래프, 히스토그램, 박스 플롯, 산점도
- **데이터 내보내기**: CSV 포맷 자동 저장 및 분석 지원

### 📝 프레임워크화된 로깅 시스템

- **구조화된 로깅**: 컨텍스트 기반 로그 관리
- **성능 추적**: 실행 시간 및 성능 메트릭 자동 수집
- **디버깅 지원**: 상세한 프로세스 실행 추적

## 🚀 빠른 시작

### 설치

```bash
# 1. 저장소 클론
git clone https://github.com/aakn232/sim.git
cd manufacturing-simulation-framework

# 2. 의존성 설치
pip install -r requirements.txt

# 3. 설치 확인
python -c "import simpy; print('SimPy 설치 완료!')"
```

**주요 의존성:**

- `simpy>=4.0` - 이산 사건 시뮬레이션 엔진
- `numpy>=1.21.0` - 수치 계산
- `pandas>=1.3.0` - 데이터 처리 및 분석
- `matplotlib>=3.4.0` - 데이터 시각화
- `streamlit>=1.28.0` - 웹 대시보드
- `plotly>=5.15.0` - 인터랙티브 시각화

### 첫 번째 시뮬레이션 (완전한 작동 예제)

```python
import os
import sys

# 프로젝트 루트를 파이썬 모듈 검색 경로에 추가
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from src.core.simulation_engine import SimulationEngine
from src.core.resource_manager import AdvancedResourceManager
from src.Resource.machine import Machine
from src.Resource.worker import Worker
from src.Resource.product import Product
from src.Processes.manufacturing_process import ManufacturingProcess

# 시뮬레이션 엔진 및 자원 관리자 생성
engine = SimulationEngine(random_seed=42)
resource_manager = AdvancedResourceManager()

# 자원 생성 및 등록
machine = Machine(
    env=engine.env,
    name="드릴링머신",
    machine_type="DRILLING",
    processing_time=2.0,
    failure_rate=0.01
)
worker = Worker(
    env=engine.env,
    name="작업자1",
    skills=["드릴링", "조립"],
    work_speed=1.2,
    error_rate=0.02
)

resource_manager.register_machine(machine)
resource_manager.register_worker(worker)

# 제조 프로세스 생성
manufacturing = ManufacturingProcess(
    name="드릴링공정",
    resource_requirements=[],  # AdvancedResourceManager가 자동 관리
    base_processing_time=3.0
)

# 제품 생성 및 처리 프로세스
def production_process(env):
    for i in range(10):
        product = Product(f"제품_{i+1}")
        yield env.process(manufacturing.execute([product]))
        print(f"제품 {i+1} 처리 완료")

# 시뮬레이션 실행
engine.add_process(production_process)
engine.run(until=100)
print("시뮬레이션 완료!")
```

### 고급 시나리오 실행

```bash
# 기본 Unit 기반 냉장고 제조 시뮬레이션 (전통적 방식)
python scenario/scenario.py

# 파이프라인 기반 냉장고 제조 시뮬레이션 (혁신적 파이프라인)
python pipe_scenario/pipe_scenario.py

# 개별 컴포넌트 테스트
python -m scenario.scenario_processes
```

## 📁 프로젝트 구조

```text
manufacturing-simulation-framework/
├── src/                              # 소스 코드
│   ├── core/                         # 핵심 엔진
│   │   ├── simulation_engine.py      # SimPy 기반 시뮬레이션 엔진
│   │   ├── resource_manager.py       # 고급 자원 관리자 (AdvancedResourceManager)
│   │   ├── report_manager.py         # 보고서 관리자
│   │   └── material_supply_manager.py# 자재 공급 관리자
│   ├── Processes/                    # 제조 프로세스
│   │   ├── base_process.py           # BaseProcess 통합 기반 클래스
│   │   ├── manufacturing_process.py  # 제조 공정
│   │   ├── assembly_process.py       # 조립 공정
│   │   ├── quality_control_process.py# 품질 검사 공정
│   │   └── transport_process.py      # 운송 공정
│   ├── Resource/                     # 자원 모델들
│   │   ├── machine.py                # 기계 모델 (고장률 포함)
│   │   ├── worker.py                 # 작업자 모델 (실수율 포함)
│   │   ├── transport.py              # 운송 자원
│   │   ├── buffer.py                 # 버퍼 시스템
│   │   ├── product.py                # 제품 모델
│   │   └── resource_base.py          # 자원 기반 클래스
│   ├── Flow/                         # 워크플로우 관리
│   │   ├── advanced_workflow.py      # 고급 워크플로우
│   │   ├── multi_group_flow.py       # 다중 그룹 플로우
│   │   ├── operators.py              # 연산자 통합
│   │   └── process_chain.py          # 프로세스 체이닝
│   ├── utils/                        # 유틸리티
│   │   ├── statistics.py             # 통계 계산
│   │   ├── visualization.py          # 시각화 도구
│   │   └── log_util.py               # 로깅 유틸리티
│   └── config/                       # 설정
│       └── settings.py               # 시스템 설정
├── scenario/                         # 기본 시나리오 (Unit 기반)
│   ├── scenario.py                   # 메인 냉장고 제조 시나리오
│   ├── scenario_processes.py         # 프로세스 정의
│   └── scenario_resources.py         # 자원 정의
├── pipe_scenario/                    # 파이프라인 시나리오
│   ├── pipe_scenario.py              # 파이프라인 기반 시나리오
│   ├── pipe_scenario_processes.py    # 파이프라인 프로세스
│   └── pipe_scenario_resources.py    # 파이프라인 자원
├── docs/                             # 상세 문서
│   ├── BaseProcess_통합_완료_보고서.md
│   ├── 냉장고_시뮬레이션_문제점_수정_완료_보고서.md
│   ├── 대시보드_구현_완료_보고서.md
│   └── (기타 기술 문서들...)
├── visualizations/                   # 시각화 결과
├── log/                             # 시뮬레이션 로그
├── requirements.txt                  # 의존성 목록
├── setup.py                         # 패키지 설정
└── README.md                        # 이 파일
```

### 파이프라인 시나리오 (pipe_scenario/)

#### 파이프라인 기반 제조 시스템

```python
# 각 라인별 개별 공정 순차 연결
line_pipeline = unit1_process >> unit2_process >> unit3_process

# 연속적인 주문 처리
시간 0:   주문1이 Line1/Unit1에서 시작
시간 10:  주문1이 Line1/Unit2로 이동, 주문2가 Line1/Unit1에서 시작
시간 20:  주문1이 Line1/Unit3로 이동, 주문2가 Line1/Unit2로 이동, 주문3이 Line1/Unit1에서 시작
```

**공정 특징:**

- **진정한 파이프라인**: 여러 주문이 동시에 다른 단계를 진행
- **연속 처리**: 10시간 간격으로 새 주문 투입



## 📄 라이선스

이 프로젝트는 MIT 라이선스 하에 배포됩니다. 자세한 내용은 `LICENSE` 파일을 참조하세요.

