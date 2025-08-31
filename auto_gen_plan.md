### **시뮬레이션 자동 생성을 위한 개발 계획**

**목표:** `config.yaml` 파일에 정의된 공정 정보를 바탕으로 `src` 시뮬레이션 프레임워크를 사용하여 동적으로 시뮬레이션 객체를 생성하고 실행하여, 코드 생성 없이 시뮬레이션을 자동화합니다.

---

#### **1단계: 기반 구조 설정 (Project Scaffolding)**

- **목표:** 제안된 `auto_gen` 폴더 구조를 생성하고, 각 모듈이 파이썬 패키지로 인식되도록 기본 파일을 설정합니다.
- **작업:**
    1.  `src/auto_gen` 디렉토리 생성
    2.  `plan.md`에 명시된 하위 디렉토리 생성:
        - `src/auto_gen/config_parser`
        - `src/auto_gen/simulation_builder`
        - `src/auto_gen/simulation_runner`
    3.  각 디렉토리에 `__init__.py` 파일을 생성하여 패키지로 만듭니다.
    4.  자동 생성 워크플로우를 총괄할 메인 실행 파일 `src/auto_gen/main.py`를 생성합니다.

#### **2단계: 설정 파싱 및 객체 생성 (`config_parser`)**

- **목표:** `config.yaml` 파일을 읽고, 정의된 명세를 바탕으로 `src` 프레임워크의 시뮬레이션 기본 객체(Product, Machine 등)를 생성할 수 있는 팩토리를 구현합니다.
- **작업:**
    1.  **`yaml_parser.py` 작성 (`src/auto_gen/config_parser/`):**
        - `ConfigParser` 클래스를 구현합니다.
        - `PyYAML` 라이브러리를 사용하여 `config.yaml` 파일을 읽고 파싱하는 기능을 담당합니다.
        
    2.  **`object_factory.py` 작성 (`src/auto_gen/config_parser/`):**
        - `ObjectFactory` 클래스를 구현합니다.
        - 파싱된 데이터를 입력받아 `src` 프레임워크에 정의된 시뮬레이션 객체(`Product`, `Machine`, `Buffer` 등)를 생성하는 메서드를 구현합니다.
        - 예: `create_machine(env, machine_data)`는 `Machine` 클래스의 인스턴스를 반환합니다.

#### **3단계: 시뮬레이션 빌드 (`simulation_builder`)**

- **목표:** `ObjectFactory`를 사용하여 생성된 기본 객체들을 조합하여 전체 시뮬레이션의 공정 흐름(Process Chain)과 자원 공급망을 구축합니다.
- **작업:**
    1.  **`resource_builder.py` 작성 (`src/auto_gen/simulation_builder/`):**
        - `ResourceBuilder` 클래스를 구현합니다.
        - `ObjectFactory`를 통해 모든 `Machine`, `Buffer`, `Product` 등 자원 객체를 생성하고 관리합니다.

    2.  **`process_builder.py` 작성 (`src/auto_gen/simulation_builder/`):**
        - `ProcessBuilder` 클래스를 구현합니다.
        - `ObjectFactory`를 통해 `config.yaml`에 정의된 모든 공정(`ManufacturingProcess`, `AssemblyProcess` 등) 객체를 생성합니다.

    3.  **`flow_builder.py` 작성 (`src/auto_gen/simulation_builder/`):**
        - `FlowBuilder` 클래스를 구현합니다.
        - 생성된 공정 객체들을 `plan.md`의 2.2절 패턴에 따라 `ProcessChain`으로 연결합니다.
        - `MaterialSupplyManager`와 `SupplyRoute`를 설정하여 2.3절의 자재 공급 패턴을 구현합니다.

#### **4단계: 시뮬레이션 실행 및 결과 처리 (`simulation_runner`)**

- **목표:** 빌드된 시뮬레이션 객체들을 `SimulationEngine`에 전달하여 실행하고, 결과를 수집 및 출력합니다.
- **작업:**
    1.  **`executor.py` 작성 (`src/auto_gen/simulation_runner/`):**
        - `Executor` 클래스를 구현합니다.
        - `FlowBuilder`로부터 완성된 공정 흐름(Process Chain)과 `ResourceBuilder`의 자원들을 전달받습니다.
        - `src.core.simulation_engine.SimulationEngine`을 초기화하고 시뮬레이션을 실행(`run()`)합니다.
    2.  **`result_handler.py` 작성 (`src/auto_gen/simulation_runner/`):**
        - `ResultHandler` 클래스를 구현합니다.
        - 시뮬레이션 종료 후 `src.core.report_manager`를 통해 결과를 수집합니다.
        - 수집된 결과를 콘솔에 출력하거나 로그 파일로 저장하는 기능을 구현합니다.

#### **5단계: 통합 및 테스트**

- **목표:** 구현된 모든 모듈을 `main.py`에서 통합하여 전체 워크플로우를 완성하고, `scenario` 폴더의 결과와 비교하여 정합성을 검증합니다.
- **작업:**
    1.  **`main.py` 완성 (`src/auto_gen/`):**
        - 1~4단계에서 구현된 `ConfigParser`, `Builder`, `Executor` 클래스를 순서대로 호출하여 전체 자동화 파이프라인을 완성합니다.
    2.  **테스트 코드 작성 (`test/auto_generator/test_auto_gen.py`):**
        - `config.yaml` 기반으로 생성된 시뮬레이션의 결과가 기존 `scenario/scenario.py`의 실행 결과와 일치하는지 검증하는 테스트 케이스를 작성합니다. (생산량, 처리 시간 등 주요 지표 비교)