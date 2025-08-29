# 시뮬레이션 자동 생성을 위한 필수 구성 요소

## 개요
이 문서는 scenario 폴더의 냉장고 제조 시뮬레이션 코드를 분석하여 온톨로지 기반 시뮬레이션 자동 생성에 필요한 핵심 정보를 체계적으로 정리합니다. 이 요소들이 SWRL 추론을 통해 최종적으로 생성해야 할 목표 데이터입니다.

## 1. 핵심 엔티티 (Core Entities)

### 1.1 자원 (Resources)

#### **개별 자원 정의**
각 자원은 고유 ID, 이름, 타입을 가져야 합니다.

**Machine (기계):**
- `capacity`: 동시 처리 용량 (실제값: 1)
- `processing_time`: 기본 처리 시간 (실제값: 1, 각 공정에서 오버라이드됨)

**실제 기계 목록 (scenario_resources.py 기준):**
```python
# 프레스 기계 (4대) - Unit1용
press_machines = [
    Machine(env, f'PRESS_M{i}', f'프레스기계{i}', capacity=1, processing_time=1)
    for i in range(1, 5)
]

# 조립 로봇 (4대) - 도어 조립용
assembly_robots = [
    Machine(env, f'ASSEMBLY_R{i}', f'도어조립로봇{i}', capacity=1, processing_time=25)
    for i in range(1, 5)
]

# 충진 기계 (4대) - 발포 충진용
filling_machines = [
    Machine(env, f'FILLING_M{i}', f'발포충진기{i}', capacity=1, processing_time=50)
    for i in range(1, 5)
]

# 최종 조립 로봇 (4대) - Unit3용
final_assembly_robots = [
    Machine(env, f'FINAL_R{i}', f'최종조립로봇{i}', capacity=1, processing_time=20)
    for i in range(1, 5)
]

# 검사 기계 (4대) - 품질 검사용
inspection_machines = [
    Machine(env, f'INSPECT_M{i}', f'품질검사기{i}', capacity=1, processing_time=15)
    for i in range(1, 5)
]

# 창고 장비 (1대)
warehouse_equipment = [
    Machine(env, 'WAREHOUSE_M1', '자재창고장비', capacity=1, processing_time=2.0)
]
```

**Transport (운송):**
- `capacity`: 운송 용량
- `transport_speed`: 운송 속도
- `transport_type`: AGV, Conveyor 구분

**실제 운송 자원 목록 (scenario_resources.py 기준):**

**창고 ↔ 원자재 AGV (4대):**
```python
agv_warehouse_side = Transport(env, 'AGV_WH_SIDE', '창고→사이드팰릿-AGV', capacity=5, transport_speed=2.0, transport_type="agv")
agv_warehouse_back = Transport(env, 'AGV_WH_BACK', '창고→백시트팰릿-AGV', capacity=5, transport_speed=2.0, transport_type="agv")
agv_warehouse_top = Transport(env, 'AGV_WH_TOP', '창고→탑커버팰릿-AGV', capacity=5, transport_speed=2.0, transport_type="agv")
agv_warehouse_lower = Transport(env, 'AGV_WH_LOWER', '창고→로워커버팰릿-AGV', capacity=5, transport_speed=2.0, transport_type="agv")
```

**팰릿 → Unit1 컨베이어 (4대):**
```python
conv_pallet_to_unit1_side = Transport(env, 'CONV_PALLET_SIDE', '사이드팰릿→Unit1-컨베이어', capacity=10, transport_speed=1.5, transport_type="conveyor")
conv_pallet_to_unit1_back = Transport(env, 'CONV_PALLET_BACK', '백시트팰릿→Unit1-컨베이어', capacity=10, transport_speed=1.5, transport_type="conveyor")
conv_pallet_to_unit1_top = Transport(env, 'CONV_PALLET_TOP', '탑커버팰릿→Unit1-컨베이어', capacity=10, transport_speed=1.5, transport_type="conveyor")
conv_pallet_to_unit1_lower = Transport(env, 'CONV_PALLET_LOWER', '로워커버팰릿→Unit1-컨베이어', capacity=10, transport_speed=1.5, transport_type="conveyor")
```

**Unit 간 AGV (라인별 4개씩, 총 24대):**
```python
# Unit1 → Buffer1 AGV (4대)
agvs_u1_b1 = [
    Transport(env, f'AGV_U1_B1_L{i}', f'Unit1→Buffer1-라인{i}-AGV', capacity=3, transport_speed=2.0, transport_type="agv")
    for i in range(1, 5)
]

# Buffer1 → 조립 AGV (4대)
agvs_b1_assy = [...]

# 조립 → Buffer2 AGV (4대)
agvs_assy_b2 = [...]

# Buffer2 → 충진 AGV (4대) 
agvs_b2_fill = [...]

# 충진 → Buffer3 AGV (4대)
agvs_fill_b3 = [...]

# Buffer3 → Unit3 AGV (4대)
agvs_b3_u3 = [...]
```

**Unit 내부 컨베이어:**
```python
# Unit1 내부 컨베이어 (라인별 2개씩, 총 8개)
unit1_conveyors = []
for i in range(4):
    conv1 = Transport(env, f'CONV_U1_L{i}_1', f'Unit1-라인{i}-컨베이어1', capacity=10, transport_speed=1.5, transport_type="conveyor")
    conv2 = Transport(env, f'CONV_U1_L{i}_2', f'Unit1-라인{i}-컨베이어2', capacity=10, transport_speed=1.5, transport_type="conveyor")

# Unit3 내부 컨베이어 (라인별 5개씩, 총 20개)
unit3_conveyors = []
for i in range(4):
    for j in range(5):
        conv = Transport(env, f'CONV_U3_L{i}_{j+1}', f'Unit3-라인{i}-컨베이어{j+1}', capacity=8, transport_speed=1.2, transport_type="conveyor")
```

**Buffer (버퍼):**
- `capacity`: 저장 용량
- `buffer_type`: 버퍼 종류 (raw_material, intermediate)

**실제 버퍼 목록 (scenario_resources.py 기준):**

**팰릿 버퍼 (원자재 보관, 4개):**
```python
side_panel_pallet_buffer = Buffer(env, 'PALLET_SIDE', 'Side Panel Pallet Stack', 'raw_material', capacity=50)
back_sheet_pallet_buffer = Buffer(env, 'PALLET_BACK', 'Back Sheet Pallet Stack', 'raw_material', capacity=50)
top_cover_pallet_buffer = Buffer(env, 'PALLET_TOP', 'Top Cover Pallet Stack', 'raw_material', capacity=50)
lower_cover_pallet_buffer = Buffer(env, 'PALLET_LOWER', 'Lower Cover Pallet Stack', 'raw_material', capacity=50)
```

**Unit 간 인터미디어트 버퍼 (라인별 4개씩, 총 12개):**
```python
# Unit1 → Unit2 버퍼 (4개)
buffers1 = [
    Buffer(env, 'BUFFER1_L1', 'Unit1->Unit2 Buffer Line1', 'intermediate', capacity=25),
    Buffer(env, 'BUFFER1_L2', 'Unit1->Unit2 Buffer Line2', 'intermediate', capacity=25),
    Buffer(env, 'BUFFER1_L3', 'Unit1->Unit2 Buffer Line3', 'intermediate', capacity=25),
    Buffer(env, 'BUFFER1_L4', 'Unit1->Unit2 Buffer Line4', 'intermediate', capacity=25)
]

# Unit2 내부 버퍼 (4개)
buffers2 = [
    Buffer(env, 'BUFFER2_L1', 'Unit2 Buffer Line1', 'intermediate', capacity=25),
    # ...
]

# Unit2 → Unit3 버퍼 (4개)
buffers3 = [
    Buffer(env, 'BUFFER3_L1', 'Unit2->Unit3 Buffer Line1', 'intermediate', capacity=25),
    # ...
]
```

**Product (제품):**
- `resource_type`: RAW_MATERIAL, SEMI_FINISHED, FINISHED_PRODUCT 구분

**실제 제품 목록 (scenario_resources.py 기준):**

**원자재 (4종):**
```python
side_panel_sheet = Product('R_SIDE_S', 'SidePanelSheet', '사이드패널시트', resource_type=ResourceType.RAW_MATERIAL)
back_sheet = Product('R_BACK_S', 'BackSheet', '백시트', resource_type=ResourceType.RAW_MATERIAL)
top_cover_sheet = Product('R_TOP_S', 'TopCoverSheet', '탑커버시트', resource_type=ResourceType.RAW_MATERIAL)
top_support_sheet = Product('R_SUPPORT_S', 'TopPanelSupportSheet', '탑패널서포트시트', resource_type=ResourceType.RAW_MATERIAL)
```

**반제품 (8종):**
```python
side_panel = Product('R_SIDE_P', 'SidePanel', '사이드패널', resource_type=ResourceType.SEMI_FINISHED)
back_panel = Product('R_BACK_P', 'BackPanel', '백패널', resource_type=ResourceType.SEMI_FINISHED)
top_cover = Product('R_TOP_P', 'TopCover', '탑커버', resource_type=ResourceType.SEMI_FINISHED)
top_support = Product('R_SUPPORT_P', 'TopPanelSupport', '탑패널서포트', resource_type=ResourceType.SEMI_FINISHED)
door_shell = Product('R_DOOR_SHELL', 'DoorShellAssembly', '도어쉘조립체', resource_type=ResourceType.SEMI_FINISHED)
main_body = Product('R_MAIN_BODY', 'RefrigeratorMainBody', '냉장고본체', resource_type=ResourceType.SEMI_FINISHED)
hinge = Product('R_HINGE', 'Hinge', '힌지', resource_type=ResourceType.SEMI_FINISHED)
functional_part = Product('R_FUNC_PART', 'FunctionalPart', '기능부품', resource_type=ResourceType.SEMI_FINISHED)
```

**완제품 (1종):**
```python
final_refrigerator = Product('R_FINAL', 'FinishedRefrigerator', '완성냉장고', resource_type=ResourceType.FINISHED_PRODUCT)
```

### 1.2 공정 (Processes)

#### **개별 공정 정의**
각 공정은 고유 ID, 이름, 타입을 가집니다.

**공정 타입:**
- `ManufacturingProcess`: 기본 제조 공정 (Blanking, Drawing, Piercing, Foam Filling 등)
- `AssemblyProcess`: 조립 공정 (DoorAssembly, MainAssembly)
- `TransportProcess`: 운송 공정 (자재 이동)
- `QualityControlProcess`: 품질 관리 공정 (Inspection)

**실제 공정 정의 (scenario_processes.py 기준):**

**Unit1 공정 (프레스 라인, 4개 라인 각 3개 공정):**
```python
# 라인별로 동일한 구조이지만 다른 재료 처리
part_info = [
    ("SidePanel", side_panel_sheet, side_panel),
    ("BackSheet", back_sheet, back_panel), 
    ("TopCover", top_cover_sheet, top_cover),
    ("TopSupport", top_support_sheet, top_support),
]

for i in range(4):
    p_name, p_in, p_out = part_info[i]
    
    # Blanking 공정 (10시간)
    blanking = ManufacturingProcess(
        env, f'P_BLANK_{i}', f'{p_name}-Blanking', 
        machines=[press_machines[i]], 
        input_map={p_in.name: 1}, 
        output_map={p_out.name: 1}, 
        processing_time=10
    )
    
    # Drawing 공정 (15시간)
    drawing = ManufacturingProcess(
        env, f'P_DRAW_{i}', f'{p_name}-Drawing',
        machines=[press_machines[i]],
        input_map={p_out.name: 1},
        output_map={p_out.name: 1},
        processing_time=15
    )
    
    # Piercing 공정 (5시간)
    piercing = ManufacturingProcess(
        env, f'P_PIERCE_{i}', f'{p_name}-Piercing',
        machines=[press_machines[i]],
        input_map={p_out.name: 1},
        output_map={p_out.name: 1}, 
        processing_time=5
    )
    
    # 라인 체인: blanking >> drawing >> piercing
```

**Unit2 공정 (도어 조립 + 발포 충진, 4개 라인 각 2개 공정):**
```python
for i in range(4):
    # 도어쉘 조립 (25시간) - 4개 부품을 1개로 조립
    door_assembly = AssemblyProcess(
        env, f'P_DOOR_ASSY_{i}', f'도어쉘조립{i}',
        machines=[assembly_robots[i]],
        input_map={
            side_panel.name: 1,
            back_panel.name: 1, 
            top_cover.name: 1,
            top_support.name: 1
        },
        output_map={door_shell.name: 1},
        processing_time=25
    )
    
    # 발포 충진 (50시간)
    foam_filling = ManufacturingProcess(
        env, f'P_FOAM_{i}', f'발포충진{i}',
        machines=[filling_machines[i]],
        input_map={door_shell.name: 1},
        output_map={door_shell.name: 1},
        processing_time=50
    )
    
    # 라인 체인: door_assembly >> foam_filling
```

**Unit3 공정 (최종 조립 + 검사, 4개 라인 각 6개 공정):**
```python
for i in range(4):
    # 본체 조립 (20시간)
    main_assy = AssemblyProcess(
        env, f'P_MAIN_ASSY_{i}', f'본체조립{i}',
        machines=[final_assembly_robots[i]],
        input_map={door_shell.name: 1, main_body.name: 1},
        output_map={final_refrigerator.name: 1},
        processing_time=20
    )
    
    # 힌지 결합 (15시간)
    hinge_inst = ManufacturingProcess(
        env, f'P_HINGE_{i}', f'힌지결합{i}',
        machines=[final_assembly_robots[i]],
        input_map={final_refrigerator.name: 1, hinge.name: 1},
        output_map={final_refrigerator.name: 1}, 
        processing_time=15
    )
    
    # 도어 결합 (15시간)
    door_inst = ManufacturingProcess(
        env, f'P_DOOR_INST_{i}', f'도어결합{i}',
        machines=[final_assembly_robots[i]],
        input_map={final_refrigerator.name: 1},
        output_map={final_refrigerator.name: 1},
        processing_time=15
    )
    
    # 기능부품 결합 (20시간)
    func_inst = ManufacturingProcess(
        env, f'P_FUNC_{i}', f'기능부품결합{i}',
        machines=[final_assembly_robots[i]],
        input_map={final_refrigerator.name: 1, functional_part.name: 1},
        output_map={final_refrigerator.name: 1},
        processing_time=20
    )
    
    # 최종 마감 (10시간)
    finishing = ManufacturingProcess(
        env, f'P_FINISH_{i}', f'최종마감{i}',
        machines=[final_assembly_robots[i]],
        input_map={final_refrigerator.name: 1},
        output_map={final_refrigerator.name: 1},
        processing_time=10
    )
    
    # 품질 검사 (20시간)
    inspection = QualityControlProcess(
        env, f'P_INSPECT_{i}', f'품질검사{i}',
        machines=[inspection_machines[i]],
        input_map={final_refrigerator.name: 1},
        output_map={final_refrigerator.name: 1},
        processing_time=20
    )
    
    # 라인 체인: main_assy >> hinge_inst >> door_inst >> func_inst >> finishing >> inspection
```

### 1.3 버퍼 매핑 (Buffer Mapping)

**실제 버퍼 매핑 정의 (scenario_processes.py 기준):**

**Unit1 공정 → Buffer1 매핑:**
```python
# 각 라인의 Piercing 공정에서 해당 라인의 Buffer1으로 출력
piercing.add_output_buffer_mapping(
    resource_id=p_out.name,  # side_panel, back_panel, top_cover, top_support
    buffer=buffers1[i],      # 라인별 Buffer1 (BUFFER1_L1~L4)
    output_quantity=1,
    resource_name=f"{p_out.name}_to_buffer1_line{i+1}"
)
```

**도어 조립 공정의 입력 버퍼 매핑:**
```python
# 4개 라인의 Buffer1에서 각각 다른 부품을 가져와서 조립
door_assembly.add_input_buffer_mapping(side_panel.name, buffers1[0], 1)   # 라인0에서 사이드패널
door_assembly.add_input_buffer_mapping(back_panel.name, buffers1[1], 1)   # 라인1에서 백패널  
door_assembly.add_input_buffer_mapping(top_cover.name, buffers1[2], 1)    # 라인2에서 탑커버
door_assembly.add_input_buffer_mapping(top_support.name, buffers1[3], 1)  # 라인3에서 탑서포트

# 도어 조립 완료 후 해당 라인의 Buffer2로 출력
door_assembly.add_output_buffer_mapping(
    resource_id=door_shell.name,
    buffer=buffers2[i],  # 라인별 Buffer2
    output_quantity=1,
    resource_name=f"{door_shell.name}_to_buffer2_line{i+1}"
)
```

**발포 충진 공정의 버퍼 매핑:**
```python
# Buffer2에서 입력받고 Buffer3으로 출력
foam_filling.add_input_buffer_mapping(door_shell.name, buffers2[i], 1)
foam_filling.add_output_buffer_mapping(
    resource_id=door_shell.name,
    buffer=buffers3[i],  # 라인별 Buffer3
    output_quantity=1,
    resource_name=f"{door_shell.name}_to_buffer3_line{i+1}"
)
```

**본체 조립 공정의 입력 버퍼 매핑:**
```python
# Buffer3에서 도어쉘을 가져와서 본체와 조립
main_assy.add_input_buffer_mapping(door_shell.name, buffers3[i], 1)
```

## 2. 관계 및 연결 (Relationships & Connections)

### 2.1 워크플로우 (Workflow)

**실제 워크플로우 구성 (scenario_processes.py 기준):**

**Unit1 프레스 라인 (4개):**
```python
# 각 라인별로 순차 연결
for i in range(4):
    press_lines[i] = blanking >> drawing >> piercing
```

**Unit2 조립/충진 라인 (4개):**
```python
# 각 라인별로 순차 연결
for i in range(4):
    unit2_lines[i] = door_assembly >> foam_filling
```

**Unit3 최종 조립 라인 (4개):**
```python
# 각 라인별로 순차 연결
for i in range(4):
    final_lines[i] = main_assy >> hinge_inst >> door_inst >> func_inst >> finishing >> inspection
```

**전체 파이프라인 워크플로우 (4개):**
```python
# 각 라인을 Unit1 → Unit2 → Unit3 순으로 연결
pipeline_workflows = []
for i in range(4):
    single_line_pipeline = press_lines[i] >> unit2_lines[i] >> final_lines[i]
    pipeline_workflows.append(single_line_pipeline)

# 라인별 이름:
# 라인 0: SidePanel 파이프라인
# 라인 1: BackSheet 파이프라인  
# 라인 2: TopCover 파이프라인
# 라인 3: TopSupport 파이프라인
```

**연속 주문 생성 시스템:**
```python
# 각 라인마다 독립적인 연속 주문 생성기
def continuous_order_generator_for_line(env, pipeline_workflow, line_name, line_id):
    order_count = 1
    while True:
        order = Product(f'{line_name}_ORDER_{order_count}', f'{line_name}파이프라인주문{order_count}')
        env.process(pipeline_workflow.execute(order))
        order_count += 1
        yield env.timeout(10)  # Blanking 공정 시간과 동일한 간격

# 4개 라인에서 동시에 연속 주문 공급
line_names = ['SidePanel', 'BackSheet', 'TopCover', 'TopSupport']
for i, (pipeline, line_name) in enumerate(zip(pipeline_workflows, line_names)):
    env.process(continuous_order_generator_for_line(env, pipeline, line_name, i))
```

### 2.2 운송 통합 (Transport Integration)

**자동화 운송 시스템 등록:**
```python
# 모든 TransportProcess를 ResourceManager에 등록
transport_count = 0
for i in range(4):
    # 라인별로 13개씩 총 52개 운송 프로세스 등록
    resource_manager.register_transport_process(f"transport_blank_draw_l{i}", transport_blank_draw)
    resource_manager.register_transport_process(f"transport_draw_pierce_l{i}", transport_draw_pierce)
    # ... (총 52개)
    transport_count += 13

return {'transport_count': transport_count, 'status': 'completed'}
```

**위치 기반 운송 매핑:**
실제 from_location과 to_location 정의:
```python
# Unit1 내부
from_location=f"BLANK_{i}", to_location=f"DRAW_{i}"
from_location=f"DRAW_{i}", to_location=f"PIERCE_{i}"

# Unit간 이동
from_location=f"PIERCE_{i}", to_location=f"BUFFER1_L{i}"
from_location=f"BUFFER1_L{i}", to_location=f"DOOR_ASSY_{i}"
from_location=f"DOOR_ASSY_{i}", to_location=f"BUFFER2_L{i}"
from_location=f"BUFFER2_L{i}", to_location=f"FOAM_{i}"
from_location=f"FOAM_{i}", to_location=f"BUFFER3_L{i}"
from_location=f"BUFFER3_L{i}", to_location=f"MAIN_ASSY_{i}"

# Unit3 내부
from_location=f"MAIN_ASSY_{i}", to_location=f"HINGE_{i}"
from_location=f"HINGE_{i}", to_location=f"DOOR_INST_{i}"
from_location=f"DOOR_INST_{i}", to_location=f"FUNC_{i}"
from_location=f"FUNC_{i}", to_location=f"FINISH_{i}"
from_location=f"FINISH_{i}", to_location=f"INSPECT_{i}"
```

## 3. 운영 매개변수 (Operational Parameters)

### 3.1 처리 시간 (Processing Times)

**실제 공정별 처리 시간 (scenario_processes.py 기준):**

**Unit1 공정 시간:**
- Blanking: 10시간
- Drawing: 15시간
- Piercing: 5시간
- Unit1 전체 cycle time: 30시간

**Unit2 공정 시간:**
- Door Assembly: 25시간 (4개 부품 조립)
- Foam Filling: 50시간
- Unit2 전체 cycle time: 75시간

**Unit3 공정 시간:**
- Main Assembly: 20시간 (도어쉘 + 본체 조립)
- Hinge Installation: 15시간
- Door Installation: 15시간
- Functional Parts: 20시간
- Finishing: 10시간
- Inspection: 20시간
- Unit3 전체 cycle time: 100시간

**운송 시간:**
```python
# AGV 운송 (Unit간)
loading_time=1.0, transport_time=3.0, unloading_time=1.0, cooldown_time=0.5
# 총 AGV 운송 시간: 5.5시간

# 컨베이어 운송 (Unit 내부)
# Unit1: transport_time=2.0시간 (로딩/언로딩 없음)
# Unit3: transport_time=1.5시간 (로딩/언로딩 없음)
```

**자재 보충 시간:**
```python
# 창고 → 팰릿 버퍼 보충
loading_time=1.0, transport_time=3.0, unloading_time=1.0, cooldown_time=0.5
# 총 보충 시간: 5.5시간
```

### 3.2 용량 및 수량 (Capacities & Quantities)

**실제 기계 용량:**
모든 제조 기계: capacity=1 (한 번에 하나씩 처리)
```python
press_machines: capacity=1
assembly_robots: capacity=1  
filling_machines: capacity=1
final_assembly_robots: capacity=1
inspection_machines: capacity=1
warehouse_equipment: capacity=1
```

**운송 자원 용량:**
```python
# AGV 용량
warehouse_agvs: capacity=5
inter_unit_agvs: capacity=3

# 컨베이어 용량  
pallet_conveyors: capacity=10
unit1_conveyors: capacity=10
unit3_conveyors: capacity=8
```

**버퍼 용량:**
```python
# 팰릿 버퍼 (원자재 보관)
pallet_buffers: capacity=50

# 중간 버퍼 (Unit간)
intermediate_buffers: capacity=25 (buffers1, buffers2, buffers3 모두 동일)
```

**자재 소모/생산 비율:**
```python
# 대부분 1:1 비율
input_map={product.name: 1}, output_map={product.name: 1}

# 도어 조립: 4:1 비율 (4개 부품 → 1개 조립품)
input_map={
    side_panel.name: 1,
    back_panel.name: 1, 
    top_cover.name: 1,
    top_support.name: 1
}, output_map={door_shell.name: 1}

# 본체 조립: 2:1 비율 (도어쉘 + 본체 → 냉장고)
input_map={door_shell.name: 1, main_body.name: 1}, output_map={final_refrigerator.name: 1}

# 기능부품 결합: 2:1 비율 (냉장고 + 기능부품 → 냉장고)
input_map={final_refrigerator.name: 1, functional_part.name: 1}, output_map={final_refrigerator.name: 1}
```

## 4. 공급망 및 운영 (Supply Chain & Operations)

### 4.1 자재 공급 (Material Supply)

**실제 MaterialSupplyManager 설정 (scenario_processes.py 기준):**

**자재 보충 전략:**
```python
material_supply_manager = MaterialSupplyManager(env)

# 각 원자재별 보충 설정
material_resources = [side_panel_sheet, back_sheet, top_cover_sheet, top_support_sheet]
for resource in material_resources:
    material_supply_manager.configure_material_resource(resource, {
        'default_quantity': 30,    # 기본 보충량
        'min_threshold': 10,       # 최소 임계값
        'warning_threshold': 20,   # 경고 임계값  
        'supply_time': 2.0        # 보충 시간
    })
    material_supply_manager.register_material(resource)
```

**자재 보충 루트:**
```python
# 4개의 SupplyRoute 정의
supply_routes = [
    SupplyRoute('route_side', side_panel_pallet_buffer, replenish_transport_side, side_panel_sheet),
    SupplyRoute('route_back', back_sheet_pallet_buffer, replenish_transport_back, back_sheet),
    SupplyRoute('route_top', top_cover_pallet_buffer, replenish_transport_top, top_cover_sheet),
    SupplyRoute('route_lower', lower_cover_pallet_buffer, replenish_transport_lower, top_support_sheet)
]

# SupplyRoute 등록 및 모니터링 시작
for route in supply_routes:
    material_supply_manager.register_supply_route(route.source_id, route)
material_supply_manager.start_supply_monitoring(SupplyStrategy.THRESHOLD_BASED)
material_supply_manager.setup_initial_inventory()
```

### 4.2 주문 생성 (Order Generation)

**연속 주문 생성 시스템 (scenario_processes.py 기준):**

**주문 생성 패턴:**
```python
def continuous_order_generator_for_line(env, pipeline_workflow, line_name, line_id):
    order_count = 1
    print(f"[라인 {line_id}] {line_name} 연속 주문 생성기 시작")
    
    while True:
        # 새로운 주문 생성
        order = Product(
            f'{line_name}_ORDER_{order_count}',
            f'{line_name}파이프라인주문{order_count}'
        )
        
        print(f"[시간 {env.now:.1f}] [라인 {line_id}] {line_name} 주문{order_count} 파이프라인 진입")
        
        # 파이프라인 워크플로우 실행 (비동기)
        env.process(pipeline_workflow.execute(order))
        
        order_count += 1
        
        # 다음 주문 생성 간격: Blanking 공정 시간(10시간)과 동일
        yield env.timeout(10)
```

**4개 라인 동시 주문 공급:**
```python
def start_all_pipeline_generators(env, pipeline_workflows):
    line_names = ['SidePanel', 'BackSheet', 'TopCover', 'TopSupport']
    generator_processes = []
    
    for i, (pipeline, line_name) in enumerate(zip(pipeline_workflows, line_names)):
        generator_process = env.process(
            continuous_order_generator_for_line(env, pipeline, line_name, i)
        )
        generator_processes.append(generator_process)
    
    return generator_processes
```

**파이프라인 동작 원리:**
```python
# 시뮬레이션 실행 흐름
시간 0:   4개 라인 모두 첫 번째 Blanking 시작
시간 10:  첫 번째 주문들이 Drawing으로, 두 번째 주문들이 Blanking 시작  
시간 20:  첫 번째→Piercing, 두 번째→Drawing, 세 번째→Blanking 시작
시간 30:  첫 번째→Unit2로, 두 번째→Piercing, 세 번째→Drawing, 네 번째→Blanking
...
```

### 4.3 시뮬레이션 실행 설정

**실제 실행 구성 (scenario.py 기준):**
```python
@log_execution("pipeline_scenario")
def main():
    # 파이프라인 시나리오 생성
    scenario_data = create_pipeline_refrigerator_scenario()
    env = scenario_data['env']
    engine = scenario_data['engine'] 
    pipeline_workflows = scenario_data['pipeline_workflows']
    
    # 4개 라인에 각각 연속 주문 공급 시작
    generator_processes = start_all_pipeline_generators(env, pipeline_workflows)
    
    # 파이프라인 효과를 충분히 관찰할 수 있도록 1000시간 실행
    engine.run(until=1000)
    
    print(f"실행된 연속 주문 생성기: {len(generator_processes)}개")
```

**자원 관리자 설정:**
```python
# SimulationEngine과 AdvancedResourceManager 초기화
env = simpy.Environment()
engine = SimulationEngine(env)
resource_manager = AdvancedResourceManager(env)

# Transport 자원 등록
resource_manager.register_resource("transport", capacity=10, resource_type="TRANSPORT")

# 총 52개의 TransportProcess를 ResourceManager에 등록
transport_count = create_transport_processes(env, all_resources, resource_manager)
# transport_count = 52 (4라인 × 13개 운송/라인)
```

## 5. 시스템 통합 요소 (System Integration Elements)

### 5.1 자원 관리 통합

**실제 AdvancedResourceManager 사용 (scenario.py 기준):**
```python
# ResourceManager 초기화 및 기본 설정
resource_manager = AdvancedResourceManager(env)

# Transport 자원 등록 (기본 용량 10)
resource_manager.register_resource(
    "transport",
    capacity=10,
    resource_type="TRANSPORT"
)

# 모든 TransportProcess를 ResourceManager에 등록
def create_transport_processes(env, all_resources, resource_manager):
    transport_count = 0
    for i in range(4):  # 4개 라인
        # 라인별로 13개씩 총 52개 TransportProcess 등록
        resource_manager.register_transport_process(f"transport_blank_draw_l{i}", transport_blank_draw)
        resource_manager.register_transport_process(f"transport_draw_pierce_l{i}", transport_draw_pierce)
        # ... (총 52개)
        transport_count += 13
    
    return {'transport_count': transport_count, 'status': 'completed'}
```

### 5.2 시뮬레이션 엔진 통합

**실제 SimulationEngine 사용:**
```python
# SimulationEngine 초기화
env = simpy.Environment()
engine = SimulationEngine(env)

# 파이프라인 워크플로우 실행
def main():
    scenario_data = create_pipeline_refrigerator_scenario()
    env = scenario_data['env']
    engine = scenario_data['engine']
    pipeline_workflows = scenario_data['pipeline_workflows']
    
    # 연속 주문 생성기 시작
    generator_processes = start_all_pipeline_generators(env, pipeline_workflows)
    
    # 1000시간 동안 시뮬레이션 실행
    engine.run(until=1000)
```

### 5.3 로깅 및 모니터링

**실제 로그 시스템 사용:**
```python
# 자동 로깅 시스템
from src.utils.log_util import LogContext, log_execution, quick_log

# 메인 함수에 로깅 데코레이터 적용
@log_execution("pipeline_scenario")  
def main():
    # 시뮬레이션 실행
    # 자동으로 MD 파일로 로그 저장
```

**시뮬레이션 결과 출력:**
```python
print("### 파이프라인 기반 냉장고 제조공정 시뮬레이션 초기화 ###")
print(f"   - 파이프라인 워크플로우: {len(pipeline_workflows)}개 라인")
print("   - 각 라인별 개별 공정 순차 연결: Unit1 → Unit2 → Unit3")
print("   - 연속 주문 공급 시스템: 각 라인마다 10시간 간격")
print(f"   - 자동화 운송 시스템: {transport_count}개 프로세스 등록")
print("   - 완전 자동화 공정: 모든 제조 및 운송 작업이 기계에 의해 수행")

print("### 파이프라인 시뮬레이션 완료 ###")
print("모든 로그가 자동으로 MD 파일로 저장되었습니다.")
print("파이프라인 vs 기존 순차 방식 비교:")
print("  - 기존: 주문1 완료 후 주문2 시작 (순차 처리)")
print("  - 파이프라인: 모든 공정에서 동시에 서로 다른 주문 처리 (병렬 처리)")
```

## 6. 전체 시스템 아키텍처

### 6.1 물리적 구성

**실제 시설 레이아웃:**
```
창고 ─AGV─→ 팰릿버퍼(4개) ─컨베이어─→ Unit1(4라인)
                                      ↓ AGV
                              버퍼1(4개) ─AGV─→ Unit2-조립(4라인)
                                      ↓ AGV 
                              버퍼2(4개) ─AGV─→ Unit2-충진(4라인)
                                      ↓ AGV
                              버퍼3(4개) ─AGV─→ Unit3(4라인) → 완제품
```

**라인별 제품 흐름:**
- 라인 0: 사이드패널시트 → 사이드패널 → 도어쉘조립 → 냉장고
- 라인 1: 백시트 → 백패널 → 도어쉘조립 → 냉장고  
- 라인 2: 탑커버시트 → 탑커버 → 도어쉘조립 → 냉장고
- 라인 3: 탑서포트시트 → 탑서포트 → 도어쉘조립 → 냉장고

### 6.2 제어 시스템

**파이프라인 제어 로직:**
```python
# 4개 라인 독립 파이프라인
for i in range(4):
    pipeline = press_lines[i] >> unit2_lines[i] >> final_lines[i]
    pipeline_workflows.append(pipeline)

# 각 라인별 연속 주문 공급 (10시간 간격)
for i, pipeline in enumerate(pipeline_workflows):
    env.process(continuous_order_generator_for_line(env, pipeline, line_names[i], i))
```

**자동화 시스템:**
- 52개 TransportProcess가 자동으로 자재 이동 처리
- MaterialSupplyManager가 원자재 자동 보충
- AdvancedResourceManager가 모든 자원 할당 최적화

## 6. 온톨로지 매핑 요구사항

### 6.1 필수 온톨로지 클래스

**Process 계층 (실제 사용되는 클래스):**
- `ManufacturingProcess`: Blanking, Drawing, Piercing, Foam Filling, Hinge Installation, Door Installation, Functional Parts, Finishing
- `AssemblyProcess`: Door Assembly, Main Assembly
- `TransportProcess`: 52개의 자재 이동 프로세스 (AGV, Conveyor)
- `QualityControlProcess`: Inspection

**Resource 계층 (실제 사용되는 클래스):**
- `Machine`: 
  - `PressMachine` (4대): PRESS_M1~M4
  - `AssemblyRobot` (4대): ASSEMBLY_R1~R4  
  - `FillingMachine` (4대): FILLING_M1~M4
  - `FinalAssemblyRobot` (4대): FINAL_R1~R4
  - `InspectionMachine` (4대): INSPECT_M1~M4
  - `WarehouseEquipment` (1대): WAREHOUSE_M1
- `Transport`:
  - `AGV`: 32대 (창고용 4대 + Inter-unit용 24대 + 기타 4대)
  - `Conveyor`: 28대 (팰릿용 4대 + Unit1용 8대 + Unit3용 20대)
- `Buffer`:
  - `PalletBuffer` (4개): 원자재 보관용 (capacity=50)
  - `IntermediateBuffer` (12개): Unit간 중간 저장용 (capacity=25)
- `Product`: 13종 (원자재 4종 + 반제품 8종 + 완제품 1종)

### 6.2 필수 Object Properties

**공정 관련 (실제 워크플로우 기준):**
- `precedes`: 실제 공정 순서 관계
  ```
  Blanking precedes Drawing
  Drawing precedes Piercing  
  Piercing precedes DoorAssembly (Unit1→Unit2 전환점)
  DoorAssembly precedes FoamFilling
  FoamFilling precedes MainAssembly (Unit2→Unit3 전환점)
  MainAssembly precedes HingeInstallation
  HingeInstallation precedes DoorInstallation
  DoorInstallation precedes FunctionalParts
  FunctionalParts precedes Finishing
  Finishing precedes Inspection
  ```

- `usesResource`: 공정이 사용하는 실제 자원
  ```
  P_BLANK_0 usesResource PRESS_M1
  P_DOOR_ASSY_0 usesResource ASSEMBLY_R1
  T_U1_B1_L0_RM usesResource AGV_U1_B1_L1
  ```

- `hasInput`/`hasOutput`: 실제 입출력 자원
  ```
  P_BLANK_0 hasInput SidePanelSheet(1), hasOutput SidePanel(1)
  P_DOOR_ASSY_0 hasInput SidePanel(1)+BackPanel(1)+TopCover(1)+TopSupport(1), hasOutput DoorShell(1)
  ```

**자원 관련 (실제 버퍼 매핑 기준):**
- `isStoredIn`: 제품이 저장되는 실제 버퍼
  ```
  SidePanel isStoredIn BUFFER1_L1
  DoorShell isStoredIn BUFFER2_L1, BUFFER3_L1
  ```

- `transportsFrom`/`transportsTo`: 실제 운송 경로
  ```
  T_U1_B1_L0_RM transportsFrom PIERCE_0, transportsTo BUFFER1_L0
  T_B1_ASSY_L0_RM transportsFrom BUFFER1_L0, transportsTo DOOR_ASSY_0
  ```

### 6.3 필수 Data Properties

**시간 관련 (실제 사용 시간):**
- `hasProcessingTime`: 
  - Blanking: 10, Drawing: 15, Piercing: 5
  - DoorAssembly: 25, FoamFilling: 50
  - MainAssembly: 20, HingeInstallation: 15, DoorInstallation: 15, FunctionalParts: 20, Finishing: 10, Inspection: 20
- `hasTransportTime`: AGV=3.0, Conveyor=1.5~2.0
- `hasLoadingTime`: AGV=1.0, Conveyor=0
- `hasUnloadingTime`: AGV=1.0, Conveyor=0
- `hasCooldownTime`: AGV=0.5, Conveyor=0

**용량 관련 (실제 사용 용량):**
- `hasCapacity`: 
  - Machine=1, AGV=3~5, Conveyor=8~10
  - PalletBuffer=50, IntermediateBuffer=25
- `hasQuantity`: 기본 자재 소모/생산 수량=1 (조립공정 제외)
- `hasMinThreshold`: 10 (자재 보충 최소 임계값)
- `hasSupplyTime`: 2.0 (자재 보충 시간)

### 6.4 SWRL 추론 목표

**공정 순서 추론 (실제 워크플로우 기반):**
```swrl
Process(?p1) ∧ Process(?p2) ∧ hasOutput(?p1, ?product) ∧ hasInput(?p2, ?product) ∧ sameProductionLine(?p1, ?p2) → precedes(?p1, ?p2)
```

**자원 할당 추론 (실제 할당 패턴 기반):**
```swrl
ManufacturingProcess(?p) ∧ hasProcessType(?p, "Blanking") ∧ ProductionLine(?p, ?line) → usesResource(?p, PressMachine(?line))
```

**버퍼 매핑 추론 (실제 매핑 로직 기반):**
```swrl
Process(?p1) ∧ Process(?p2) ∧ precedes(?p1, ?p2) ∧ differentUnit(?p1, ?p2) → needsIntermediateBuffer(?p1, ?p2)
```

**운송 요구사항 추론 (실제 운송 생성 로직 기반):**
```swrl
Process(?p1) ∧ Process(?p2) ∧ precedes(?p1, ?p2) ∧ sameUnit(?p1, ?p2) → needsConveyorTransport(?p1, ?p2)
Process(?p1) ∧ Process(?p2) ∧ precedes(?p1, ?p2) ∧ differentUnit(?p1, ?p2) → needsAGVTransport(?p1, ?p2)
```

이러한 SWRL 규칙들이 scenario 폴더의 실제 코드와 동등한 시뮬레이션을 자동으로 생성할 수 있도록 설계되어야 합니다.