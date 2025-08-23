# Manufacturing Simulation Framework (SimPy 기반)

요약
--
이 저장소는 SimPy 기반의 제조 공정 시뮬레이션 프레임워크입니다. 온톨로지(BOM, inferred OWL)와 결합하여 시나리오를 자동 생성하고, 자원 관리 및 프로세스 체이닝을 통해 제조 공정을 모델링합니다.

주요 기능
--
- SimPy generator 패턴을 따르는 프로세스 구현 (BaseProcess 상속)
- 중앙집중형 자원 관리 (`src/core/resource_manager.py`의 AdvancedResourceManager 패턴)
- 프로세스 체이닝 및 병렬 그룹 지원 (`src/Flow`의 연산자 및 `MultiProcessGroup` 패턴)
- 온톨로지 입력(onto/)을 통해 시뮬레이션 자동생성 파이프라인 지원
- 시각화 및 KPI 산출 (`visualizations/`)

레포지토리 구조 (요약)
--
- `src/` : 프레임워크 핵심 코드
  - `core/` : 시뮬레이션 엔진, 자원 관리자, 리포트 매니저 등
  - `Flow/` : 프로세스 체이닝 로그릭 및 관련 유틸
  - `Processes/` : BaseProcess 및 개별 프로세스 구현
  - `Resource/` : 리소스 타입 정의
  - `utils/` : 공통 유틸리티
- `scenario/` : 기준 시나리오 코드 (예: `scenario.py`, `scenario_processes.py`)
- `pipe_scenario/` : 파이프라인 예제 시나리오
- `onto/` : E-BOM, M-BOM, 추론 결과(`inference_result.csv`, `inferred_bom.owl`) — 온톨로지 입력 소스
- `visualizations/` : 생성된 그래프 및 KPI 이미지
- `docs/`, `자료/` : 설계 문서, 분석 리포트, 가이드
- `log/` : 시나리오 실행 로그 (마크다운)

빠른 시작
--
1. 의존성 설치
   - Python 3.10+ 권장
   - 프로젝트 루트에서:

       pip install -r requirements.txt

2. PYTHONPATH 설정 (예시, PowerShell)

       $env:PYTHONPATH = (Resolve-Path -Path .).Path

3. 시나리오 실행
   - 예: 기본 파이프라인 시나리오 실행

       python -m pipe_scenario.pipe_scenario

   - 또는 다른 시나리오

       python -m scenario.scenario

4. 로그와 시각화
   - 실행 로그는 `log/` 폴더에 Markdown 형태로 저장됩니다.
   - 생성된 이미지는 `visualizations/`에 위치합니다.

핵심 설계 포인트
--
- BaseProcess: 모든 프로세스는 `src/Processes/base_process.py`를 상속하여 SimPy generator 패턴(`_execute_process`)을 구현합니다.
- ResourceRequirement: 자원 요구사항을 타입 안전하게 정의하고 `AdvancedResourceManager`를 통해 할당합니다.
- 프로세스 연결: `>>` 연산자를 통해 직렬 체이닝, `MultiProcessGroup`으로 병렬 그룹을 구성합니다.

개발자 가이드 / 권장 작업 흐름
--
1. 새 시나리오 작성
   - `scenario/` 또는 `pipe_scenario/`에 새 파일 생성
   - 시나리오 파일 상단에서 프로젝트 루트를 import 경로에 추가하는 패턴을 따르세요 (repo의 `docs/`에 예시가 있음).
2. 프로세스 추가
   - `src/Processes/`에 새로운 Process 클래스를 추가하고 `BaseProcess`를 상속
   - `_execute_process`에서 SimPy 패턴을 사용하세요
3. 자원 정의
   - `src/Resource/`에 리소스 타입 추가
   - `src/core/resource_manager.py`에 필요한 경우 확장

품질 게이트 (권장)
--
- Lint/Typecheck: flake8/mypy 권장
- 단위 테스트: 핵심 엔진(`src/core`)에 대해 pytest 테스트 추가
- 시나리오 스모크 테스트: 짧은 시뮬레이션을 실행해 에러/예외 확인

다음 단계 제안
--
1. `README.md`를 보완: 예시 입력(온톨로지)과 출력(로그, 시각화) 스냅샷 추가
2. CI 파이프라인 추가: 의존성 설치, lint, 테스트, 시나리오 스모크 실행
3. 온톨로지 → 시나리오 자동생성 흐름 문서화 및 샘플 변환 스크립트(`onto/` 내부) 예시 추가

문의 및 도움
--
문서나 코드 이해에 도움이 필요하면 주요 파일(예: `scenario/scenario.py`, `src/core/simulation_engine.py`)를 지정해 주세요. 간단한 시나리오 실행 샘플이나 README 보강 작업을 바로 진행하겠습니다.

---
저장소 루트의 다른 문서(예: `docs/`의 여러 가이드, `자료/`의 분석 리포트)에 자세한 내부 설계와 실행 예가 포함되어 있으니 필요 시 해당 문서를 README에 통합하겠습니다.
