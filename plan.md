개발 목적: 난 공정 정보를 입력해주면 src폴더에 있는 시뮬레이션 프레임워크를 사용하고 그 결과 '시뮬레이션을 자동생성'하여 결과를 볼수 있는 코드를 작성하고싶어.
공정정보 -> src 시뮬레이션 프레임워크 -> 시뮬레이션 자동생성
*⚠️ 중요**: '코드 템플릿을 이용해 simpy 코드 자동생성'을 만드는게 아니라, 공정정보를 바탕으로 시뮬레이션을 자동생성 할수 있도록 하는 것이 목표


# 1. 워크플로우
config.yaml 파싱 및 시뮬레이션 실행을 위한 객체 생성 -> 시뮬레이션 생성 및 실행

## 1.1 config.yaml 파싱 및 시뮬레이션 실행을 위한 객체 생성
- resource, process, flow 등등 객체 생성을 위한 정보 추출
- 추출한 정보를 바탕으로 객체 생성

## 1.2 시뮬레이션 생성 및 실행
- src 시뮬레이션 프레임워크를 사용하여 시뮬레이션 생성
- 생성된 시뮬레이션 실행

## 1.3 예상 구조
auto_gen/
├── config_parser/
│   ├── __init__.py
│   ├── yaml_parser.py
│   └── object_factory.py
├── simulation_builder/
│   ├── __init__.py
│   ├── process_builder.py
│   ├── resource_builder.py
│   └── flow_builder.py
└── simulation_runner/
    ├── __init__.py
    ├── executor.py
    └── result_handler.py

# 2 현재 시나리오 패턴 분석
기존 `scenario/` 폴더의 하드코딩된 시나리오를 분석한 결과:

## 2.1 객체 타입 및 속성
- **Product**: id, name, display_name, resource_type (RAW_MATERIAL, SEMI_FINISHED, FINISHED_PRODUCT), initial_quantity, unit
- **Machine**: id, name, display_name, capacity, processing_time, failure_rate, location
- **Transport**: id, name, display_name, capacity, speed, transport_type, location
- **Buffer**: id, name, display_name, capacity, buffer_type, location
- **Process**: id, name, display_name, process_type, machines, workers, processing_time, batch_size, input_resources, output_resources, buffer_mappings

## 2.2 프로세스 체인 패턴
```
라인1: Blanking → Drawing → Piercing → DoorAssembly → FoamFilling → MainAssembly → HingeInstall → DoorInstall → FunctionalInstall → Finishing → QualityInspect
라인2: Blanking → Drawing → Piercing → DoorAssembly → FoamFilling → MainAssembly → HingeInstall → DoorInstall → FunctionalInstall → Finishing → QualityInspect
라인3: Blanking → Drawing → Piercing → DoorAssembly → FoamFilling → MainAssembly → HingeInstall → DoorInstall → FunctionalInstall → Finishing → QualityInspect
라인4: Blanking → Drawing → Piercing → DoorAssembly → FoamFilling → MainAssembly → HingeInstall → DoorInstall → FunctionalInstall → Finishing → QualityInspect
```

## 2.3 자재 공급 패턴
- MaterialSupplyManager를 통한 자동 자재 공급 (4개 원자재)
- SupplyRoute를 통한 공급 경로 관리 (창고 → 생산라인)
- TransportProcess를 통한 운송 자동화 (AGV 기반)
- 각 원자재별 임계값 관리 (min_threshold: 10, warning_threshold: 20)

# 3. 참고자료
- scenario폴더에 정의되어있는 시나리오는 src폴더에 있는 시뮬레이션 프레임워크를 이용하여 하드코딩한 시나리오야.
- 시나리오를 자동으로 생성하기 위해서 scenario 공정 정보를 기반으로 시뮬레이션을 구성해야 해.
