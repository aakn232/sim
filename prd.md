# 시뮬레이션 자동생성 시스템 개발계획

## 1. 개발 목적 및 목표

### 1.1 주요 목표
- **공정정보 기반 자동생성**: 사용자가 공정 정보를 입력하면 자동으로 시뮬레이션 코드를 생성
- **시뮬레이션 프레임워크 활용**: 기존 `src/` 폴더의 시뮬레이션 프레임워크를 최대한 활용
- **재사용성 및 확장성**: 다양한 제조 공정에 적용 가능한 범용 시스템 구축
- **검증 시스템**: 생성된 시뮬레이션이 올바르게 작동하는지 검증하는 메커니즘

### 1.2 개발 범위
- 공정정보 정의 및 구조 설계
- 자동생성 엔진 개발
- 검증 시스템 구축
- 현재 시나리오 기반 테스트 및 검증

## 2. 현재 시뮬레이션 프레임워크 분석

### 2.1 코어 컴포넌트 구조
```
src/
├── core/
│   ├── simulation_engine.py      # SimPy 환경 관리
│   ├── resource_manager.py       # 자원 관리
│   └── report_manager.py         # 결과 보고
├── Processes/
│   ├── base_process.py           # 공정 기본 클래스
│   ├── manufacturing_process.py  # 제조 공정
│   ├── assembly_process.py       # 조립 공정
│   ├── transport_process.py      # 운송 공정
│   ├── quality_control_process.py # 품질 검사
│   └── supply.py                 # 자재 공급 관리
├── Resource/
│   ├── resource_base.py          # 자원 기본 클래스
│   ├── machine.py                # 기계 자원
│   ├── transport.py              # 운송 자원
│   ├── buffer.py                 # 버퍼 자원
│   ├── product.py                # 제품 자원
│   └── worker.py                 # 작업자 자원
└── Flow/
    ├── process_chain.py          # 공정 체인 관리
    ├── advanced_workflow.py      # 고급 워크플로우
    └── multi_group_flow.py       # 다중 그룹 플로우
```

### 2.2 현재 시나리오 패턴 분석
기존 `scenario/` 폴더의 하드코딩된 시나리오를 분석한 결과:

#### 2.2.1 객체 타입 및 속성
- **Product**: id, name, display_name, resource_type (RAW_MATERIAL, SEMI_FINISHED, FINISHED_PRODUCT), initial_quantity, unit
- **Machine**: id, name, display_name, capacity, processing_time, failure_rate, location
- **Transport**: id, name, display_name, capacity, speed, transport_type, location
- **Buffer**: id, name, display_name, capacity, buffer_type, location
- **Process**: id, name, display_name, process_type, machines, workers, processing_time, batch_size, input_resources, output_resources, buffer_mappings

#### 2.2.2 프로세스 체인 패턴
```
라인1: Blanking → Drawing → Piercing → DoorAssembly → FoamFilling → MainAssembly → HingeInstall → DoorInstall → FunctionalInstall → Finishing → QualityInspect
라인2: Blanking → Drawing → Piercing → DoorAssembly → FoamFilling → MainAssembly → HingeInstall → DoorInstall → FunctionalInstall → Finishing → QualityInspect
라인3: Blanking → Drawing → Piercing → DoorAssembly → FoamFilling → MainAssembly → HingeInstall → DoorInstall → FunctionalInstall → Finishing → QualityInspect
라인4: Blanking → Drawing → Piercing → DoorAssembly → FoamFilling → MainAssembly → HingeInstall → DoorInstall → FunctionalInstall → Finishing → QualityInspect
```

#### 2.2.3 자재 공급 패턴
- MaterialSupplyManager를 통한 자동 자재 공급 (4개 원자재)
- SupplyRoute를 통한 공급 경로 관리 (창고 → 생산라인)
- TransportProcess를 통한 운송 자동화 (AGV 기반)
- 각 원자재별 임계값 관리 (min_threshold: 10, warning_threshold: 20)

## 3. 공정정보 구조 설계

### 3.1 공정정보 최상위 구조
```yaml
process_info:
  metadata:
    name: "냉장고 제조공정"
    version: "1.0"
    description: "4라인 파이프라인 기반 냉장고 제조 시뮬레이션"
    author: "시뮬레이션 자동생성 시스템"
    created_at: "2025-01-30"

  global_config:
    simulation_time: 1000
    random_seed: 42
    log_level: "INFO"

  resources:      # 모든 자원 정의
  processes:      # 모든 공정 정의
  workflows:      # 공정 연결 및 흐름 정의
  supply_system:  # 자재 공급 시스템 정의
```

### 3.2 자원 정의 구조 (resources)

#### 3.2.1 제품 자원 (products)
```yaml
products:
  raw_materials:
    - id: "R_SIDE_S"
      name: "SidePanelSheet"
      display_name: "사이드패널시트"
      resource_type: "RAW_MATERIAL"
      initial_quantity: 30
      unit: "sheet"

    - id: "R_BACK_S"
      name: "BackSheet"
      display_name: "백시트"
      resource_type: "RAW_MATERIAL"
      initial_quantity: 30
      unit: "sheet"

    - id: "R_TOP_S"
      name: "TopCoverSheet"
      display_name: "탑커버시트"
      resource_type: "RAW_MATERIAL"
      initial_quantity: 30
      unit: "sheet"

    - id: "R_SUPPORT_S"
      name: "TopPanelSupportSheet"
      display_name: "탑패널서포트시트"
      resource_type: "RAW_MATERIAL"
      initial_quantity: 30
      unit: "sheet"

  semi_finished:
    - id: "R_SIDE_P"
      name: "SidePanel"
      display_name: "사이드패널"
      resource_type: "SEMI_FINISHED"
      initial_quantity: 0
      unit: "panel"

    - id: "R_BACK_P"
      name: "BackPanel"
      display_name: "백패널"
      resource_type: "SEMI_FINISHED"
      initial_quantity: 0
      unit: "panel"

    - id: "R_TOP_P"
      name: "TopCover"
      display_name: "탑커버"
      resource_type: "SEMI_FINISHED"
      initial_quantity: 0
      unit: "panel"

    - id: "R_SUPPORT_P"
      name: "TopPanelSupport"
      display_name: "탑패널서포트"
      resource_type: "SEMI_FINISHED"
      initial_quantity: 0
      unit: "panel"

    - id: "R_DOOR_SHELL"
      name: "DoorShellAssembly"
      display_name: "도어쉘조립체"
      resource_type: "SEMI_FINISHED"
      initial_quantity: 0
      unit: "assembly"

    - id: "R_MAIN_BODY"
      name: "RefrigeratorMainBody"
      display_name: "냉장고본체"
      resource_type: "SEMI_FINISHED"
      initial_quantity: 0
      unit: "body"

    - id: "R_HINGE"
      name: "Hinge"
      display_name: "힌지"
      resource_type: "SEMI_FINISHED"
      initial_quantity: 0
      unit: "piece"

    - id: "R_FUNC_PART"
      name: "FunctionalPart"
      display_name: "기능부품"
      resource_type: "SEMI_FINISHED"
      initial_quantity: 0
      unit: "part"

  finished_products:
    - id: "R_FINAL"
      name: "FinishedRefrigerator"
      display_name: "완성냉장고"
      resource_type: "FINISHED_PRODUCT"
      initial_quantity: 0
      unit: "unit"
```

#### 3.2.2 기계 자원 (machines)
```yaml
machines:
  # 라인 1 기계들
  - id: "M_BLANK_L1"
    name: "BlankingMachine_L1"
    display_name: "블랭킹기계 L1"
    capacity: 1
    processing_time: 10.0
    failure_rate: 0.05
    location: "LINE_1_UNIT_1"

  - id: "M_DRAW_L1"
    name: "DrawingMachine_L1"
    display_name: "드로잉기계 L1"
    capacity: 1
    processing_time: 15.0
    failure_rate: 0.03
    location: "LINE_1_UNIT_2"

  - id: "M_PIERCE_L1"
    name: "PiercingMachine_L1"
    display_name: "피어싱기계 L1"
    capacity: 1
    processing_time: 8.0
    failure_rate: 0.04
    location: "LINE_1_UNIT_3"
    
  - id: "M_ASSY_L1"
    name: "AssemblyRobot_L1"
    display_name: "조립로봇 L1"
    capacity: 1
    processing_time: 25.0
    failure_rate: 0.02
    location: "LINE_1_UNIT_4"

  - id: "M_FILL_L1"
    name: "FillingMachine_L1"
    display_name: "발포충진기 L1"
    capacity: 1
    processing_time: 50.0
    failure_rate: 0.03
    location: "LINE_1_UNIT_5"

  - id: "M_FINAL_L1"
    name: "FinalAssemblyRobot_L1"
    display_name: "최종조립로봇 L1"
    capacity: 1
    processing_time: 20.0
    failure_rate: 0.02
    location: "LINE_1_UNIT_6"

  - id: "M_INSPECT_L1"
    name: "InspectionMachine_L1"
    display_name: "검사기 L1"
    capacity: 1
    processing_time: 15.0
    failure_rate: 0.02
    location: "LINE_1_UNIT_7"

  # 라인 2 기계들
  - id: "M_BLANK_L2"
    name: "BlankingMachine_L2"
    display_name: "블랭킹기계 L2"
    capacity: 1
    processing_time: 10.0
    failure_rate: 0.05
    location: "LINE_2_UNIT_1"

  - id: "M_DRAW_L2"
    name: "DrawingMachine_L2"
    display_name: "드로잉기계 L2"
    capacity: 1
    processing_time: 15.0
    failure_rate: 0.03
    location: "LINE_2_UNIT_2"

  - id: "M_PIERCE_L2"
    name: "PiercingMachine_L2"
    display_name: "피어싱기계 L2"
    capacity: 1
    processing_time: 8.0
    failure_rate: 0.04
    location: "LINE_2_UNIT_3"

  - id: "M_ASSY_L2"
    name: "AssemblyRobot_L2"
    display_name: "조립로봇 L2"
    capacity: 1
    processing_time: 25.0
    failure_rate: 0.02
    location: "LINE_2_UNIT_4"

  - id: "M_FILL_L2"
    name: "FillingMachine_L2"
    display_name: "발포충진기 L2"
    capacity: 1
    processing_time: 50.0
    failure_rate: 0.03
    location: "LINE_2_UNIT_5"

  - id: "M_FINAL_L2"
    name: "FinalAssemblyRobot_L2"
    display_name: "최종조립로봇 L2"
    capacity: 1
    processing_time: 20.0
    failure_rate: 0.02
    location: "LINE_2_UNIT_6"

  - id: "M_INSPECT_L2"
    name: "InspectionMachine_L2"
    display_name: "검사기 L2"
    capacity: 1
    processing_time: 15.0
    failure_rate: 0.02
    location: "LINE_2_UNIT_7"

  # 라인 3 기계들
  - id: "M_BLANK_L3"
    name: "BlankingMachine_L3"
    display_name: "블랭킹기계 L3"
    capacity: 1
    processing_time: 10.0
    failure_rate: 0.05
    location: "LINE_3_UNIT_1"

  - id: "M_DRAW_L3"
    name: "DrawingMachine_L3"
    display_name: "드로잉기계 L3"
    capacity: 1
    processing_time: 15.0
    failure_rate: 0.03
    location: "LINE_3_UNIT_2"

  - id: "M_PIERCE_L3"
    name: "PiercingMachine_L3"
    display_name: "피어싱기계 L3"
    capacity: 1
    processing_time: 8.0
    failure_rate: 0.04
    location: "LINE_3_UNIT_3"

  - id: "M_ASSY_L3"
    name: "AssemblyRobot_L3"
    display_name: "조립로봇 L3"
    capacity: 1
    processing_time: 25.0
    failure_rate: 0.02
    location: "LINE_3_UNIT_4"

  - id: "M_FILL_L3"
    name: "FillingMachine_L3"
    display_name: "발포충진기 L3"
    capacity: 1
    processing_time: 50.0
    failure_rate: 0.03
    location: "LINE_3_UNIT_5"

  - id: "M_FINAL_L3"
    name: "FinalAssemblyRobot_L3"
    display_name: "최종조립로봇 L3"
    capacity: 1
    processing_time: 20.0
    failure_rate: 0.02
    location: "LINE_3_UNIT_6"

  - id: "M_INSPECT_L3"
    name: "InspectionMachine_L3"
    display_name: "검사기 L3"
    capacity: 1
    processing_time: 15.0
    failure_rate: 0.02
    location: "LINE_3_UNIT_7"

  # 라인 4 기계들
  - id: "M_BLANK_L4"
    name: "BlankingMachine_L4"
    display_name: "블랭킹기계 L4"
    capacity: 1
    processing_time: 10.0
    failure_rate: 0.05
    location: "LINE_4_UNIT_1"

  - id: "M_DRAW_L4"
    name: "DrawingMachine_L4"
    display_name: "드로잉기계 L4"
    capacity: 1
    processing_time: 15.0
    failure_rate: 0.03
    location: "LINE_4_UNIT_2"

  - id: "M_PIERCE_L4"
    name: "PiercingMachine_L4"
    display_name: "피어싱기계 L4"
    capacity: 1
    processing_time: 8.0
    failure_rate: 0.04
    location: "LINE_4_UNIT_3"

  - id: "M_ASSY_L4"
    name: "AssemblyRobot_L4"
    display_name: "조립로봇 L4"
    capacity: 1
    processing_time: 25.0
    failure_rate: 0.02
    location: "LINE_4_UNIT_4"

  - id: "M_FILL_L4"
    name: "FillingMachine_L4"
    display_name: "발포충진기 L4"
    capacity: 1
    processing_time: 50.0
    failure_rate: 0.03
    location: "LINE_4_UNIT_5"

  - id: "M_FINAL_L4"
    name: "FinalAssemblyRobot_L4"
    display_name: "최종조립로봇 L4"
    capacity: 1
    processing_time: 20.0
    failure_rate: 0.02
    location: "LINE_4_UNIT_6"

  - id: "M_INSPECT_L4"
    name: "InspectionMachine_L4"
    display_name: "검사기 L4"
    capacity: 1
    processing_time: 15.0
    failure_rate: 0.02
    location: "LINE_4_UNIT_7"

  # 프레스 기계 (추가)
  - id: "PRESS_0"
    name: "PressMachine_0"
    display_name: "프레스기계 0"
    capacity: 1
    processing_time: 10.0
    failure_rate: 0.05
    location: "LINE_0_UNIT_1"

  - id: "PRESS_1"
    name: "PressMachine_1"
    display_name: "프레스기계 1"
    capacity: 1
    processing_time: 10.0
    failure_rate: 0.05
    location: "LINE_1_UNIT_1"

  - id: "PRESS_2"
    name: "PressMachine_2"
    display_name: "프레스기계 2"
    capacity: 1
    processing_time: 10.0
    failure_rate: 0.05
    location: "LINE_2_UNIT_1"

  - id: "PRESS_3"
    name: "PressMachine_3"
    display_name: "프레스기계 3"
    capacity: 1
    processing_time: 10.0
    failure_rate: 0.05
    location: "LINE_3_UNIT_1"

  # 창고 장비
  - id: "WAREHOUSE_M1"
    name: "WarehouseEquipment"
    display_name: "창고 장비"
    capacity: 1
    processing_time: 2.0
    failure_rate: 0.01
    location: "WAREHOUSE"
```

#### 3.2.3 운송 자원 (transports)
```yaml
transports:
  # 창고 AGV
  - id: "T_AGV_WH_SIDE"
    name: "WarehouseAGV_Side"
    display_name: "창고 AGV (사이드)"
    capacity: 1
    speed: 5.0
    transport_type: "AGV"
    location: "WAREHOUSE"

  - id: "T_AGV_WH_BACK"
    name: "WarehouseAGV_Back"
    display_name: "창고 AGV (백)"
    capacity: 1
    speed: 5.0
    transport_type: "AGV"
    location: "WAREHOUSE"

  - id: "T_AGV_WH_TOP"
    name: "WarehouseAGV_Top"
    display_name: "창고 AGV (탑)"
    capacity: 1
    speed: 5.0
    transport_type: "AGV"
    location: "WAREHOUSE"

  - id: "T_AGV_WH_LOWER"
    name: "WarehouseAGV_Lower"
    display_name: "창고 AGV (로워)"
    capacity: 1
    speed: 5.0
    transport_type: "AGV"
    location: "WAREHOUSE"

  # 공정 간 AGV
  - id: "T_AGV_PROC"
    name: "ProcessAGV"
    display_name: "공정간 AGV"
    capacity: 1
    speed: 5.0
    transport_type: "AGV"
    location: "PRODUCTION_FLOOR"

  # 팔레트 컨베이어
  - id: "CONV_PALLET_SIDE"
    name: "PalletConveyor_Side"
    display_name: "사이드 팔레트 컨베이어"
    capacity: 10
    speed: 1.5
    transport_type: "CONVEYOR"
    location: "WAREHOUSE"

  - id: "CONV_PALLET_BACK"
    name: "PalletConveyor_Back"
    display_name: "백시트 팔레트 컨베이어"
    capacity: 10
    speed: 1.5
    transport_type: "CONVEYOR"
    location: "WAREHOUSE"

  - id: "CONV_PALLET_TOP"
    name: "PalletConveyor_Top"
    display_name: "탑커버 팔레트 컨베이어"
    capacity: 10
    speed: 1.5
    transport_type: "CONVEYOR"
    location: "WAREHOUSE"

  - id: "CONV_PALLET_LOWER"
    name: "PalletConveyor_Lower"
    display_name: "로워커버 팔레트 컨베이어"
    capacity: 10
    speed: 1.5
    transport_type: "CONVEYOR"
    location: "WAREHOUSE"

  # Unit1 내부 컨베이어 (라인별)
  - id: "CONV_U1_L0_1"
    name: "Unit1_Conveyor_L0_1"
    display_name: "Unit1 라인0 컨베이어1"
    capacity: 10
    speed: 1.5
    transport_type: "CONVEYOR"
    location: "LINE_0_UNIT_1"

  - id: "CONV_U1_L0_2"
    name: "Unit1_Conveyor_L0_2"
    display_name: "Unit1 라인0 컨베이어2"
    capacity: 10
    speed: 1.5
    transport_type: "CONVEYOR"
    location: "LINE_0_UNIT_1"

  - id: "CONV_U1_L1_1"
    name: "Unit1_Conveyor_L1_1"
    display_name: "Unit1 라인1 컨베이어1"
    capacity: 10
    speed: 1.5
    transport_type: "CONVEYOR"
    location: "LINE_1_UNIT_1"

  - id: "CONV_U1_L1_2"
    name: "Unit1_Conveyor_L1_2"
    display_name: "Unit1 라인1 컨베이어2"
    capacity: 10
    speed: 1.5
    transport_type: "CONVEYOR"
    location: "LINE_1_UNIT_1"

  # Unit3 내부 컨베이어 (라인별)
  - id: "CONV_U3_L0_0"
    name: "Unit3_Conveyor_L0_0"
    display_name: "Unit3 라인0 컨베이어0"
    capacity: 8
    speed: 1.2
    transport_type: "CONVEYOR"
    location: "LINE_0_UNIT_3"

  - id: "CONV_U3_L0_1"
    name: "Unit3_Conveyor_L0_1"
    display_name: "Unit3 라인0 컨베이어1"
    capacity: 8
    speed: 1.2
    transport_type: "CONVEYOR"
    location: "LINE_0_UNIT_3"

  - id: "CONV_U3_L0_2"
    name: "Unit3_Conveyor_L0_2"
    display_name: "Unit3 라인0 컨베이어2"
    capacity: 8
    speed: 1.2
    transport_type: "CONVEYOR"
    location: "LINE_0_UNIT_3"

  - id: "CONV_U3_L0_3"
    name: "Unit3_Conveyor_L0_3"
    display_name: "Unit3 라인0 컨베이어3"
    capacity: 8
    speed: 1.2
    transport_type: "CONVEYOR"
    location: "LINE_0_UNIT_3"

  - id: "CONV_U3_L0_4"
    name: "Unit3_Conveyor_L0_4"
    display_name: "Unit3 라인0 컨베이어4"
    capacity: 8
    speed: 1.2
    transport_type: "CONVEYOR"
    location: "LINE_0_UNIT_3"

  # Unit 간 AGV (라인별)
  - id: "AGV_U1_B1_L0"
    name: "AGV_U1_B1_L0"
    display_name: "Unit1→Buffer1 AGV 라인0"
    capacity: 3
    speed: 2.0
    transport_type: "AGV"
    location: "PRODUCTION_FLOOR"

  - id: "AGV_B1_ASSY_L0"
    name: "AGV_B1_ASSY_L0"
    display_name: "Buffer1→조립 AGV 라인0"
    capacity: 3
    speed: 2.0
    transport_type: "AGV"
    location: "PRODUCTION_FLOOR"

  - id: "AGV_ASSY_B2_L0"
    name: "AGV_ASSY_B2_L0"
    display_name: "조립→Buffer2 AGV 라인0"
    capacity: 3
    speed: 2.0
    transport_type: "AGV"
    location: "PRODUCTION_FLOOR"

  - id: "AGV_B2_FILL_L0"
    name: "AGV_B2_FILL_L0"
    display_name: "Buffer2→충진 AGV 라인0"
    capacity: 3
    speed: 2.0
    transport_type: "AGV"
    location: "PRODUCTION_FLOOR"

  - id: "AGV_FILL_B3_L0"
    name: "AGV_FILL_B3_L0"
    display_name: "충진→Buffer3 AGV 라인0"
    capacity: 3
    speed: 2.0
    transport_type: "AGV"
    location: "PRODUCTION_FLOOR"

  - id: "AGV_B3_U3_L0"
    name: "AGV_B3_U3_L0"
    display_name: "Buffer3→Unit3 AGV 라인0"
    capacity: 3
    speed: 2.0
    transport_type: "AGV"
    location: "PRODUCTION_FLOOR"
```

#### 3.2.4 버퍼 자원 (buffers)
```yaml
buffers:
  # 팔레트 버퍼 (원자재)
  - id: "BUF_SIDE_PALLET"
    name: "SidePanelPalletBuffer"
    display_name: "사이드패널 팔레트 버퍼"
    capacity: 50
    buffer_type: "RAW_MATERIAL"
    location: "WAREHOUSE"

  - id: "BUF_BACK_PALLET"
    name: "BackSheetPalletBuffer"
    display_name: "백시트 팔레트 버퍼"
    capacity: 50
    buffer_type: "RAW_MATERIAL"
    location: "WAREHOUSE"

  - id: "BUF_TOP_PALLET"
    name: "TopCoverPalletBuffer"
    display_name: "탑커버 팔레트 버퍼"
    capacity: 50
    buffer_type: "RAW_MATERIAL"
    location: "WAREHOUSE"

  - id: "BUF_LOWER_PALLET"
    name: "LowerCoverPalletBuffer"
    display_name: "로워커버 팔레트 버퍼"
    capacity: 50
    buffer_type: "RAW_MATERIAL"
    location: "WAREHOUSE"

  # 중간 버퍼 (라인별)
  - id: "BUF_L1_INTER_01"
    name: "Line1_Intermediate_Buffer_01"
    display_name: "라인1 중간 버퍼 01"
    capacity: 10
    buffer_type: "INTERMEDIATE"
    location: "LINE_1"

  - id: "BUF_L1_INTER_02"
    name: "Line1_Intermediate_Buffer_02"
    display_name: "라인1 중간 버퍼 02"
    capacity: 10
    buffer_type: "INTERMEDIATE"
    location: "LINE_1"

  - id: "BUF_L1_INTER_03"
    name: "Line1_Intermediate_Buffer_03"
    display_name: "라인1 중간 버퍼 03"
    capacity: 10
    buffer_type: "INTERMEDIATE"
    location: "LINE_1"

  - id: "BUF_L1_INTER_04"
    name: "Line1_Intermediate_Buffer_04"
    display_name: "라인1 중간 버퍼 04"
    capacity: 10
    buffer_type: "INTERMEDIATE"
    location: "LINE_1"

  - id: "BUF_L1_INTER_05"
    name: "Line1_Intermediate_Buffer_05"
    display_name: "라인1 중간 버퍼 05"
    capacity: 10
    buffer_type: "INTERMEDIATE"
    location: "LINE_1"

  - id: "BUF_L2_INTER_01"
    name: "Line2_Intermediate_Buffer_01"
    display_name: "라인2 중간 버퍼 01"
    capacity: 10
    buffer_type: "INTERMEDIATE"
    location: "LINE_2"

  - id: "BUF_L2_INTER_02"
    name: "Line2_Intermediate_Buffer_02"
    display_name: "라인2 중간 버퍼 02"
    capacity: 10
    buffer_type: "INTERMEDIATE"
    location: "LINE_2"

  - id: "BUF_L2_INTER_03"
    name: "Line2_Intermediate_Buffer_03"
    display_name: "라인2 중간 버퍼 03"
    capacity: 10
    buffer_type: "INTERMEDIATE"
    location: "LINE_2"

  - id: "BUF_L2_INTER_04"
    name: "Line2_Intermediate_Buffer_04"
    display_name: "라인2 중간 버퍼 04"
    capacity: 10
    buffer_type: "INTERMEDIATE"
    location: "LINE_2"

  - id: "BUF_L2_INTER_05"
    name: "Line2_Intermediate_Buffer_05"
    display_name: "라인2 중간 버퍼 05"
    capacity: 10
    buffer_type: "INTERMEDIATE"
    location: "LINE_2"

  - id: "BUF_L3_INTER_01"
    name: "Line3_Intermediate_Buffer_01"
    display_name: "라인3 중간 버퍼 01"
    capacity: 10
    buffer_type: "INTERMEDIATE"
    location: "LINE_3"

  - id: "BUF_L3_INTER_02"
    name: "Line3_Intermediate_Buffer_02"
    display_name: "라인3 중간 버퍼 02"
    capacity: 10
    buffer_type: "INTERMEDIATE"
    location: "LINE_3"

  - id: "BUF_L3_INTER_03"
    name: "Line3_Intermediate_Buffer_03"
    display_name: "라인3 중간 버퍼 03"
    capacity: 10
    buffer_type: "INTERMEDIATE"
    location: "LINE_3"

  - id: "BUF_L3_INTER_04"
    name: "Line3_Intermediate_Buffer_04"
    display_name: "라인3 중간 버퍼 04"
    capacity: 10
    buffer_type: "INTERMEDIATE"
    location: "LINE_3"

  - id: "BUF_L3_INTER_05"
    name: "Line3_Intermediate_Buffer_05"
    display_name: "라인3 중간 버퍼 05"
    capacity: 10
    buffer_type: "INTERMEDIATE"
    location: "LINE_3"

  - id: "BUF_L4_INTER_01"
    name: "Line4_Intermediate_Buffer_01"
    display_name: "라인4 중간 버퍼 01"
    capacity: 10
    buffer_type: "INTERMEDIATE"
    location: "LINE_4"

  - id: "BUF_L4_INTER_02"
    name: "Line4_Intermediate_Buffer_02"
    display_name: "라인4 중간 버퍼 02"
    capacity: 10
    buffer_type: "INTERMEDIATE"
    location: "LINE_4"

  - id: "BUF_L4_INTER_03"
    name: "Line4_Intermediate_Buffer_03"
    display_name: "라인4 중간 버퍼 03"
    capacity: 10
    buffer_type: "INTERMEDIATE"
    location: "LINE_4"

  - id: "BUF_L4_INTER_04"
    name: "Line4_Intermediate_Buffer_04"
    display_name: "라인4 중간 버퍼 04"
    capacity: 10
    buffer_type: "INTERMEDIATE"
    location: "LINE_4"

  - id: "BUF_L4_INTER_05"
    name: "Line4_Intermediate_Buffer_05"
    display_name: "라인4 중간 버퍼 05"
    capacity: 10
    buffer_type: "INTERMEDIATE"
    location: "LINE_4"

  # 추가 중간 버퍼 (라인별)
  - id: "BUF_L0_INTER_01"
    name: "Line0_Intermediate_Buffer_01"
    display_name: "라인0 중간 버퍼 01"
    capacity: 25
    buffer_type: "INTERMEDIATE"
    location: "LINE_0"

  - id: "BUF_L0_INTER_02"
    name: "Line0_Intermediate_Buffer_02"
    display_name: "라인0 중간 버퍼 02"
    capacity: 25
    buffer_type: "INTERMEDIATE"
    location: "LINE_0"

  - id: "BUF_L0_INTER_03"
    name: "Line0_Intermediate_Buffer_03"
    display_name: "라인0 중간 버퍼 03"
    capacity: 25
    buffer_type: "INTERMEDIATE"
    location: "LINE_0"

  - id: "BUF_L1_INTER_06"
    name: "Line1_Intermediate_Buffer_06"
    display_name: "라인1 중간 버퍼 06"
    capacity: 25
    buffer_type: "INTERMEDIATE"
    location: "LINE_1"

  - id: "BUF_L1_INTER_07"
    name: "Line1_Intermediate_Buffer_07"
    display_name: "라인1 중간 버퍼 07"
    capacity: 25
    buffer_type: "INTERMEDIATE"
    location: "LINE_1"

  - id: "BUF_L2_INTER_06"
    name: "Line2_Intermediate_Buffer_06"
    display_name: "라인2 중간 버퍼 06"
    capacity: 25
    buffer_type: "INTERMEDIATE"
    location: "LINE_2"

  - id: "BUF_L2_INTER_07"
    name: "Line2_Intermediate_Buffer_07"
    display_name: "라인2 중간 버퍼 07"
    capacity: 25
    buffer_type: "INTERMEDIATE"
    location: "LINE_2"

  - id: "BUF_L3_INTER_06"
    name: "Line3_Intermediate_Buffer_06"
    display_name: "라인3 중간 버퍼 06"
    capacity: 25
    buffer_type: "INTERMEDIATE"
    location: "LINE_3"

  - id: "BUF_L3_INTER_07"
    name: "Line3_Intermediate_Buffer_07"
    display_name: "라인3 중간 버퍼 07"
    capacity: 25
    buffer_type: "INTERMEDIATE"
    location: "LINE_3"

  - id: "BUF_L4_INTER_06"
    name: "Line4_Intermediate_Buffer_06"
    display_name: "라인4 중간 버퍼 06"
    capacity: 25
    buffer_type: "INTERMEDIATE"
    location: "LINE_4"

  - id: "BUF_L4_INTER_07"
    name: "Line4_Intermediate_Buffer_07"
    display_name: "라인4 중간 버퍼 07"
    capacity: 25
    buffer_type: "INTERMEDIATE"
    location: "LINE_4"
```

#### 3.2.5 작업자 자원 (workers)
```yaml
workers:
  # 조립 작업자
  - id: "W_ASSY_L1"
    name: "AssemblyWorker_L1"
    display_name: "조립 작업자 L1"
    skill_level: "intermediate"
    efficiency: 0.9
    work_hours: 8.0
    location: "LINE_1_UNIT_4"

  - id: "W_ASSY_L2"
    name: "AssemblyWorker_L2"
    display_name: "조립 작업자 L2"
    skill_level: "intermediate"
    efficiency: 0.9
    work_hours: 8.0
    location: "LINE_2_UNIT_4"

  - id: "W_ASSY_L3"
    name: "AssemblyWorker_L3"
    display_name: "조립 작업자 L3"
    skill_level: "intermediate"
    efficiency: 0.9
    work_hours: 8.0
    location: "LINE_3_UNIT_4"

  - id: "W_ASSY_L4"
    name: "AssemblyWorker_L4"
    display_name: "조립 작업자 L4"
    skill_level: "intermediate"
    efficiency: 0.9
    work_hours: 8.0
    location: "LINE_4_UNIT_4"

  # 품질 검사 작업자
  - id: "W_INSPECT_L1"
    name: "InspectionWorker_L1"
    display_name: "품질 검사 작업자 L1"
    skill_level: "expert"
    efficiency: 0.95
    work_hours: 8.0
    location: "LINE_1_UNIT_7"

  - id: "W_INSPECT_L2"
    name: "InspectionWorker_L2"
    display_name: "품질 검사 작업자 L2"
    skill_level: "expert"
    efficiency: 0.95
    work_hours: 8.0
    location: "LINE_2_UNIT_7"

  - id: "W_INSPECT_L3"
    name: "InspectionWorker_L3"
    display_name: "품질 검사 작업자 L3"
    skill_level: "expert"
    efficiency: 0.95
    work_hours: 8.0
    location: "LINE_3_UNIT_7"

  - id: "W_INSPECT_L4"
    name: "InspectionWorker_L4"
    display_name: "품질 검사 작업자 L4"
    skill_level: "expert"
    efficiency: 0.95
    work_hours: 8.0
    location: "LINE_4_UNIT_7"
```

### 3.3 공정 정의 구조 (processes)

#### 3.3.1 제조 공정 (manufacturing_processes)
```yaml
manufacturing_processes:
  # 블랭킹 공정 (4라인)
  - id: "P_BLANK_L1"
    name: "BlankingProcess_L1"
    display_name: "블랭킹 공정 L1"
    process_type: "MANUFACTURING"
    machines: ["M_BLANK_L1"]
    workers: []
    processing_time: 10.0
    batch_size: 1
    input_resources:
      - product_id: "R_SIDE_S"
        quantity: 1
    output_resources:
      - product_id: "R_SIDE_P"
        quantity: 1
    buffer_mappings:
      input_buffers: ["BUF_SIDE_PALLET"]
      output_buffers: ["BUF_L1_INTER_01"]

  # 드로잉 공정 (4라인)
  - id: "P_DRAW_L1"
    name: "DrawingProcess_L1"
    display_name: "드로잉 공정 L1"
    process_type: "MANUFACTURING"
    machines: ["M_DRAW_L1"]
    workers: []
    processing_time: 15.0
    batch_size: 1
    input_resources:
      - product_id: "R_SIDE_P"
        quantity: 1
    output_resources:
      - product_id: "R_BACK_P"
        quantity: 1
    buffer_mappings:
      input_buffers: ["BUF_L1_INTER_01"]
      output_buffers: ["BUF_L1_INTER_02"]

  # 피어싱 공정 (4라인)
  - id: "P_PIERCE_L1"
    name: "PiercingProcess_L1"
    display_name: "피어싱 공정 L1"
    process_type: "MANUFACTURING"
    machines: ["M_PIERCE_L1"]
    workers: []
    processing_time: 8.0
    batch_size: 1
    input_resources:
      - product_id: "R_BACK_P"
        quantity: 1
    output_resources:
      - product_id: "R_TOP_P"
        quantity: 1
    buffer_mappings:
      input_buffers: ["BUF_L1_INTER_02"]
      output_buffers: ["BUF_L1_INTER_03"]

  # 라인 2 공정들
  - id: "P_BLANK_L2"
    name: "BlankingProcess_L2"
    display_name: "블랭킹 공정 L2"
    process_type: "MANUFACTURING"
    machines: ["M_BLANK_L2"]
    workers: []
    processing_time: 10.0
    batch_size: 1
    input_resources:
      - product_id: "R_BACK_S"
        quantity: 1
    output_resources:
      - product_id: "R_SIDE_P"
        quantity: 1
    buffer_mappings:
      input_buffers: ["BUF_BACK_PALLET"]
      output_buffers: ["BUF_L2_INTER_01"]

  - id: "P_DRAW_L2"
    name: "DrawingProcess_L2"
    display_name: "드로잉 공정 L2"
    process_type: "MANUFACTURING"
    machines: ["M_DRAW_L2"]
    workers: []
    processing_time: 15.0
    batch_size: 1
    input_resources:
      - product_id: "R_SIDE_P"
        quantity: 1
    output_resources:
      - product_id: "R_BACK_P"
        quantity: 1
    buffer_mappings:
      input_buffers: ["BUF_L2_INTER_01"]
      output_buffers: ["BUF_L2_INTER_02"]

  - id: "P_PIERCE_L2"
    name: "PiercingProcess_L2"
    display_name: "피어싱 공정 L2"
    process_type: "MANUFACTURING"
    machines: ["M_PIERCE_L2"]
    workers: []
    processing_time: 8.0
    batch_size: 1
    input_resources:
      - product_id: "R_BACK_P"
        quantity: 1
    output_resources:
      - product_id: "R_TOP_P"
        quantity: 1
    buffer_mappings:
      input_buffers: ["BUF_L2_INTER_02"]
      output_buffers: ["BUF_L2_INTER_03"]

  # 도어 조립 공정 (4라인)
  - id: "A_DOOR_ASSY_L1"
    name: "DoorAssembly_L1"
    display_name: "도어 조립 L1"
    process_type: "ASSEMBLY"
    machines: ["M_ASSY_L1"]
    workers: []
    processing_time: 25.0
    batch_size: 1
    input_resources:
      - product_id: "R_TOP_P"
        quantity: 1
    output_resources:
      - product_id: "R_DOOR_SHELL"
        quantity: 1
    buffer_mappings:
      input_buffers: ["BUF_L1_INTER_03"]
      output_buffers: ["BUF_L1_INTER_04"]

  # 발포 충진 공정 (4라인)
  - id: "P_FOAM_L1"
    name: "FoamFilling_L1"
    display_name: "발포 충진 L1"
    process_type: "MANUFACTURING"
    machines: ["M_FILL_L1"]
    workers: []
    processing_time: 50.0
    batch_size: 1
    input_resources:
      - product_id: "R_DOOR_SHELL"
        quantity: 1
    output_resources:
      - product_id: "R_DOOR_SHELL"
        quantity: 1
    buffer_mappings:
      input_buffers: ["BUF_L1_INTER_04"]
      output_buffers: ["BUF_L1_INTER_05"]

  # 최종 조립 공정 (4라인)
  - id: "A_MAIN_ASSY_L1"
    name: "MainAssembly_L1"
    display_name: "본체 조립 L1"
    process_type: "ASSEMBLY"
    machines: ["M_FINAL_L1"]
    workers: []
    processing_time: 20.0
    batch_size: 1
    input_resources:
      - product_id: "R_DOOR_SHELL"
        quantity: 1
    output_resources:
      - product_id: "R_FINAL"
        quantity: 1
    buffer_mappings:
      input_buffers: ["BUF_L1_INTER_05"]
      output_buffers: []

  # 품질 검사 공정 (4라인)
  - id: "Q_INSPECT_L1"
    name: "QualityInspect_L1"
    display_name: "품질 검사 L1"
    process_type: "QUALITY_CONTROL"
    machines: ["M_INSPECT_L1"]
    workers: []
    processing_time: 20.0
    batch_size: 1
    input_resources:
      - product_id: "R_FINAL"
        quantity: 1
    output_resources:
      - product_id: "R_FINAL"
        quantity: 1
    buffer_mappings:
      input_buffers: []
      output_buffers: []

  # 기타 부속 공정들 (힌지, 도어, 기능부품 등)
  # ... (총 44개 제조/조립/품질 공정)
```

#### 3.3.2 운송 공정 (transport_processes)
```yaml
transport_processes:
  # 자재 보충 운송 (4개)
  - id: "T_REPLENISH_SIDE"
    name: "ReplenishTransport_Side"
    display_name: "사이드 자재 보충 운송"
    process_type: "TRANSPORT"
    transports: ["T_AGV_WH_SIDE"]
    loading_time: 1.0
    transport_time: 3.0
    unloading_time: 1.0
    cooldown_time: 0.5
    from_location: "WAREHOUSE"
    to_location: "PRODUCTION_FLOOR"

  - id: "T_REPLENISH_BACK"
    name: "ReplenishTransport_Back"
    display_name: "백 자재 보충 운송"
    process_type: "TRANSPORT"
    transports: ["T_AGV_WH_BACK"]
    loading_time: 1.0
    transport_time: 3.0
    unloading_time: 1.0
    cooldown_time: 0.5
    from_location: "WAREHOUSE"
    to_location: "PRODUCTION_FLOOR"

  - id: "T_REPLENISH_TOP"
    name: "ReplenishTransport_Top"
    display_name: "탑 자재 보충 운송"
    process_type: "TRANSPORT"
    transports: ["T_AGV_WH_TOP"]
    loading_time: 1.0
    transport_time: 3.0
    unloading_time: 1.0
    cooldown_time: 0.5
    from_location: "WAREHOUSE"
    to_location: "PRODUCTION_FLOOR"

  - id: "T_REPLENISH_LOWER"
    name: "ReplenishTransport_Lower"
    display_name: "로워 자재 보충 운송"
    process_type: "TRANSPORT"
    transports: ["T_AGV_WH_LOWER"]
    loading_time: 1.0
    transport_time: 3.0
    unloading_time: 1.0
    cooldown_time: 0.5
    from_location: "WAREHOUSE"
    to_location: "PRODUCTION_FLOOR"

  # Unit1 내부 운송 (라인별)
  - id: "T_U1_L0_BLANK_DRAW"
    name: "Unit1_L0_BlankToDraw"
    display_name: "Unit1 라인0 블랭킹→드로잉 운송"
    process_type: "TRANSPORT"
    transports: ["CONV_U1_L0_1"]
    loading_time: 0.0
    transport_time: 2.0
    unloading_time: 0.0
    cooldown_time: 0.0
    from_location: "BLANK_0"
    to_location: "DRAW_0"

  - id: "T_U1_L0_DRAW_PIERCE"
    name: "Unit1_L0_DrawToPierce"
    display_name: "Unit1 라인0 드로잉→피어싱 운송"
    process_type: "TRANSPORT"
    transports: ["CONV_U1_L0_2"]
    loading_time: 0.0
    transport_time: 2.0
    unloading_time: 0.0
    cooldown_time: 0.0
    from_location: "DRAW_0"
    to_location: "PIERCE_0"

  - id: "T_U1_L1_BLANK_DRAW"
    name: "Unit1_L1_BlankToDraw"
    display_name: "Unit1 라인1 블랭킹→드로잉 운송"
    process_type: "TRANSPORT"
    transports: ["CONV_U1_L1_1"]
    loading_time: 0.0
    transport_time: 2.0
    unloading_time: 0.0
    cooldown_time: 0.0
    from_location: "BLANK_1"
    to_location: "DRAW_1"

  - id: "T_U1_L1_DRAW_PIERCE"
    name: "Unit1_L1_DrawToPierce"
    display_name: "Unit1 라인1 드로잉→피어싱 운송"
    process_type: "TRANSPORT"
    transports: ["CONV_U1_L1_2"]
    loading_time: 0.0
    transport_time: 2.0
    unloading_time: 0.0
    cooldown_time: 0.0
    from_location: "DRAW_1"
    to_location: "PIERCE_1"
```

### 3.4 워크플로우 정의 구조 (workflows)

#### 3.4.1 파이프라인 워크플로우
```yaml
workflows:
  # 라인 1 워크플로우 (11개 공정)
  - id: "WF_LINE_1"
    name: "PipelineWorkflow_Line1"
    display_name: "라인1 파이프라인 워크플로우"
    workflow_type: "PIPELINE"
    process_chain:
      - process_id: "P_BLANK_L1"
        order: 1
      - process_id: "P_DRAW_L1"
        order: 2
      - process_id: "P_PIERCE_L1"
        order: 3
      - process_id: "A_DOOR_ASSY_L1"
        order: 4
      - process_id: "P_FOAM_L1"
        order: 5
      - process_id: "A_MAIN_ASSY_L1"
        order: 6
      - process_id: "P_HINGE_L1"
        order: 7
      - process_id: "P_DOOR_INST_L1"
        order: 8
      - process_id: "P_FUNC_L1"
        order: 9
      - process_id: "P_FINISH_L1"
        order: 10
      - process_id: "Q_INSPECT_L1"
        order: 11
    order_generation:
      interval: 10.0  # 10시간마다 주문 생성
      initial_delay: 0.0

  # 라인 2 워크플로우 (11개 공정)
  - id: "WF_LINE_2"
    name: "PipelineWorkflow_Line2"
    display_name: "라인2 파이프라인 워크플로우"
    workflow_type: "PIPELINE"
    process_chain:
      - process_id: "P_BLANK_L2"
        order: 1
      - process_id: "P_DRAW_L2"
        order: 2
      - process_id: "P_PIERCE_L2"
        order: 3
      - process_id: "A_DOOR_ASSY_L2"
        order: 4
      - process_id: "P_FOAM_L2"
        order: 5
      - process_id: "A_MAIN_ASSY_L2"
        order: 6
      - process_id: "P_HINGE_L2"
        order: 7
      - process_id: "P_DOOR_INST_L2"
        order: 8
      - process_id: "P_FUNC_L2"
        order: 9
      - process_id: "P_FINISH_L2"
        order: 10
      - process_id: "Q_INSPECT_L2"
        order: 11
    order_generation:
      interval: 10.0
      initial_delay: 0.0

  # 라인 3 워크플로우 (11개 공정)
  - id: "WF_LINE_3"
    name: "PipelineWorkflow_Line3"
    display_name: "라인3 파이프라인 워크플로우"
    workflow_type: "PIPELINE"
    process_chain:
      - process_id: "P_BLANK_L3"
        order: 1
      - process_id: "P_DRAW_L3"
        order: 2
      - process_id: "P_PIERCE_L3"
        order: 3
      - process_id: "A_DOOR_ASSY_L3"
        order: 4
      - process_id: "P_FOAM_L3"
        order: 5
      - process_id: "A_MAIN_ASSY_L3"
        order: 6
      - process_id: "P_HINGE_L3"
        order: 7
      - process_id: "P_DOOR_INST_L3"
        order: 8
      - process_id: "P_FUNC_L3"
        order: 9
      - process_id: "P_FINISH_L3"
        order: 10
      - process_id: "Q_INSPECT_L3"
        order: 11
    order_generation:
      interval: 10.0
      initial_delay: 0.0

  # 라인 4 워크플로우 (11개 공정)
  - id: "WF_LINE_4"
    name: "PipelineWorkflow_Line4"
    display_name: "라인4 파이프라인 워크플로우"
    workflow_type: "PIPELINE"
    process_chain:
      - process_id: "P_BLANK_L4"
        order: 1
      - process_id: "P_DRAW_L4"
        order: 2
      - process_id: "P_PIERCE_L4"
        order: 3
      - process_id: "A_DOOR_ASSY_L4"
        order: 4
      - process_id: "P_FOAM_L4"
        order: 5
      - process_id: "A_MAIN_ASSY_L4"
        order: 6
      - process_id: "P_HINGE_L4"
        order: 7
      - process_id: "P_DOOR_INST_L4"
        order: 8
      - process_id: "P_FUNC_L4"
        order: 9
      - process_id: "P_FINISH_L4"
        order: 10
      - process_id: "Q_INSPECT_L4"
        order: 11
    order_generation:
      interval: 10.0
      initial_delay: 0.0
```

### 3.5 자재 공급 시스템 정의 (supply_system)

#### 3.5.1 공급 전략
```yaml
supply_system:
  material_supply_manager:
    id: "MSM_01"
    name: "MaterialSupplyManager"
    supply_strategies:
      - material_id: "R_SIDE_S"
        default_quantity: 30
        min_threshold: 10
        warning_threshold: 20
        supply_time: 2.0
      - material_id: "R_BACK_S"
        default_quantity: 30
        min_threshold: 10
        warning_threshold: 20
        supply_time: 2.0
      - material_id: "R_TOP_S"
        default_quantity: 30
        min_threshold: 10
        warning_threshold: 20
        supply_time: 2.0
      - material_id: "R_SUPPORT_S"
        default_quantity: 30
        min_threshold: 10
        warning_threshold: 20
        supply_time: 2.0
    supply_routes:
      - id: "SUPPLY_SIDE"
        material_id: "R_SIDE_S"
        buffer_id: "BUF_SIDE_PALLET"
        transport_process_id: "T_REPLENISH_SIDE"
      - id: "SUPPLY_BACK"
        material_id: "R_BACK_S"
        buffer_id: "BUF_BACK_PALLET"
        transport_process_id: "T_REPLENISH_BACK"
      - id: "SUPPLY_TOP"
        material_id: "R_TOP_S"
        buffer_id: "BUF_TOP_PALLET"
        transport_process_id: "T_REPLENISH_TOP"
      - id: "SUPPLY_LOWER"
        material_id: "R_SUPPORT_S"
        buffer_id: "BUF_LOWER_PALLET"
        transport_process_id: "T_REPLENISH_LOWER"
```

## 4. 자동생성 시스템 아키텍처

### 4.1 시스템 컴포넌트
```
auto_simulation_generator/
├── config_parser.py           # 공정정보 파서
├── object_factory.py          # 객체 생성 팩토리
├── scenario_builder.py        # 시나리오 빌더
├── validator.py               # 검증 시스템
├── generator.py               # 메인 생성기
└── templates/                 # 코드 템플릿
    ├── scenario_template.py
    ├── process_template.py
    └── resource_template.py
```

### 4.2 생성 흐름
```mermaid
graph TD
    A[공정정보 YAML] --> B[ConfigParser]
    B --> C[ObjectFactory]
    C --> D[ScenarioBuilder]
    D --> E[CodeGenerator]
    E --> F[시뮬레이션 코드]
    F --> G[Validator]
    G --> H[최종 검증된 코드]
```

### 4.3 주요 클래스 설계

#### 4.3.1 ConfigParser
```python
class ConfigParser:
    def __init__(self, config_path: str):
        self.config_path = config_path
        self.config = None

    def parse(self) -> dict:
        """공정정보 파일을 파싱하여 구조화된 데이터로 변환"""
        pass

    def validate_config(self) -> bool:
        """설정 파일의 유효성 검증"""
        pass
```

#### 4.3.2 ObjectFactory
```python
class ObjectFactory:
    def __init__(self, env: simpy.Environment):
        self.env = env

    def create_product(self, product_config: dict) -> Product:
        """Product 객체 생성"""
        pass

    def create_machine(self, machine_config: dict) -> Machine:
        """Machine 객체 생성"""
        pass

    def create_process(self, process_config: dict, resources: dict) -> BaseProcess:
        """Process 객체 생성"""
        pass
```

#### 4.3.3 ScenarioBuilder
```python
class ScenarioBuilder:
    def __init__(self, config: dict):
        self.config = config

    def build_scenario(self) -> dict:
        """전체 시나리오 구성"""
        pass

    def create_resource_manager(self) -> AdvancedResourceManager:
        """자원 관리자 생성"""
        pass

    def create_simulation_engine(self) -> SimulationEngine:
        """시뮬레이션 엔진 생성"""
        pass
```

## 5. 검증 시스템 설계

### 5.1 검증 항목
- **구문 검증**: 생성된 코드의 Python 문법 오류 검사
- **의존성 검증**: 필요한 모듈 및 클래스의 존재 여부 확인
- **논리 검증**: 공정 흐름의 논리적 일관성 검증
- **실행 검증**: 실제 시뮬레이션 실행 가능 여부 테스트

### 5.2 검증 클래스
```python
class Validator:
    def __init__(self, generated_code: str):
        self.generated_code = generated_code

    def validate_syntax(self) -> bool:
        """구문 검증"""
        pass

    def validate_dependencies(self) -> bool:
        """의존성 검증"""
        pass

    def validate_logic(self) -> bool:
        """논리 검증"""
        pass

    def validate_execution(self) -> bool:
        """실행 검증"""
        pass
```

## 6. 개발 단계 및 일정

### 6.1 Phase 1: 기초 설계 및 프로토타이핑 (1-2주)
- [ ] 공정정보 구조 설계 완료
- [ ] ConfigParser 기본 기능 구현
- [ ] ObjectFactory 기본 객체 생성 기능 구현
- [ ] 간단한 테스트 시나리오로 개념 증명

### 6.2 Phase 2: 코어 기능 개발 (2-3주)
- [ ] ScenarioBuilder 완성
- [ ] 코드 템플릿 시스템 구축
- [ ] 검증 시스템 구현
- [ ] 현재 시나리오 기반 테스트

### 6.3 Phase 3: 고급 기능 및 최적화 (1-2주)
- [ ] 복잡한 워크플로우 지원
- [ ] 에러 처리 및 예외 상황 관리
- [ ] 사용자 인터페이스 개선

### 6.4 Phase 4: 테스트 및 문서화 (1주)
- [ ] 단위 테스트 작성
- [ ] 통합 테스트 수행
- [ ] 사용자 문서 작성
- [ ] 예제 및 튜토리얼 제공

## 7. 기술적 고려사항

### 7.1 데이터 형식
- **설정 파일**: YAML (가독성 및 구조화에 유리)
- **코드 템플릿**: Jinja2 템플릿 엔진 사용
- **검증 규칙**: JSON Schema 기반 검증

### 7.2 확장성 고려
- **플러그인 아키텍처**: 새로운 프로세스 타입 쉽게 추가 가능
- **템플릿 시스템**: 다양한 코드 생성 패턴 지원
- **설정 상속**: 기본 설정 상속 및 오버라이드 지원

## 8. 위험 요소 및 해결 방안

### 8.1 기술적 위험
- **복잡성 증가**: 모듈화 및 추상화를 통해 관리
- **성능 저하**: 프로파일링 및 최적화로 해결
- **호환성 문제**: 버전 관리 및 호환성 테스트로 해결

### 8.2 운영적 위험
- **설정 오류**: 엄격한 검증 시스템으로 방지
- **런타임 오류**: 포괄적인 예외 처리로 해결
- **확장성 부족**: 플러그인 아키텍처로 해결

## 9. 성공 지표

### 9.1 기능적 지표
- [ ] 현재 시나리오 100% 재현 가능 (4라인, 28개 기계, 44개 공정, 24개 버퍼, 5개 운송자원)
- [ ] 새로운 공정 시나리오 80% 자동 생성 가능
- [ ] 생성된 코드의 검증 성공률 95% 이상
- [ ] 냉장고 제조공정 완전 자동화 (원자재 공급 → 완제품 검사)

### 9.2 성능 지표
- [ ] 시뮬레이션 실행 시간: 1000시간 시뮬레이션 30초 이내 완료
- [ ] 메모리 사용량: 500MB 이하
- [ ] 코드 생성 시간: 설정 파일 파싱 후 10초 이내

### 9.3 확장성 지표
- [ ] 새로운 라인 추가: 설정 파일만 수정으로 가능
- [ ] 새로운 공정 타입 추가: 플러그인 구조로 지원
- [ ] 다양한 제조 공정 적용: 템플릿 재사용률 70% 이상



---

## 10. Config.yaml 기반 구현 현황

### 10.1 전체 시스템 규모
- **제품 자원**: 12개 (4개 원자재 + 8개 반제품 + 1개 완제품)
- **기계 자원**: 28개 (4라인 × 7개 기계)
- **운송 자원**: 5개 AGV
- **버퍼 자원**: 24개 (4개 팔레트 + 20개 중간 버퍼)
- **공정**: 48개 (44개 제조/조립/품질 + 4개 운송)
- **워크플로우**: 4개 라인 (각 11개 공정 체인)

### 10.2 자동생성 시스템 타겟
- **설정 파일**: `config.yaml` (1583줄)
- **생성 목표**: 시뮬레이션 코드 자동 생성
- **검증 목표**: 생성된 코드의 95% 이상 성공률
- **확장 목표**: 다양한 제조 공정에 적용 가능

---

*본 개발계획은 config.yaml의 구체적인 구조를 기반으로 업데이트되었으며, 실제 개발 과정에서 발견되는 이슈에 따라 조정될 수 있습니다.*
