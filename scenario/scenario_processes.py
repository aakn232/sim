# -*- coding: utf-8 -*-
"""
파이프라인 시나리오용 Process 정의 모듈

Unit 기반 병렬 실행을 개별 공정 기반 순차 파이프라인으로 변환합니다.
4개 라인 각각에 대해 독립적인 파이프라인을 구성하여 연속적인 주문 처리를 지원합니다.

# 주요 프로세스/트랜스포트 생성자 파라미터 설명
# TransportProcess(
#   env, id, name, transports, required_resources, input_map, output_map, buffer_mappings,
#   loading_time, transport_time, unloading_time, cooldown_time, from_location=None, to_location=None)
# ManufacturingProcess(
#   env, id, name, machines, workers, input_map, output_map, buffer_mappings, processing_time, resource_manager=None)
# AssemblyProcess(
#   env, id, name, machines, workers, input_map, output_map, buffer_mappings, processing_time, resource_manager=None)
# QualityControlProcess(
#   env, id, name, machines, workers, input_map, output_map, buffer_mappings, processing_time)
#
# 자동 출력 스토어 사용:
# - 모든 제조 공정(ManufacturingProcess, AssemblyProcess, QualityControlProcess)은 자동으로 output_store를 생성
# - output_store는 SimPy Store 객체로 process_name + "_output_store" 형태의 ID를 가짐
# - 상품 생산 완료 시 자동으로 output_store에 저장됨
# - 다음 공정은 이 output_store에서 제품을 가져와서 처리
# - supply와 transport 공정은 자동 출력 버퍼를 사용하지 않음
"""

import os
import sys

# 프로젝트 루트를 파이썬 모듈 검색 경로에 추가
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

# 표준화된 import 그룹: core, Processes, Resource
from src.Processes.supply import (
    MaterialSupplyManager,
    SupplyStrategy,
)
from src.Processes.transport_process import TransportProcess
from src.Processes.manufacturing_process import ManufacturingProcess
from src.Processes.assembly_process import AssemblyProcess
from src.Processes.quality_control_process import QualityControlProcess

from src.Resource.machine import Machine
from src.Resource.transport import Transport
from src.Resource.buffer import Buffer
from src.Resource.product import Product
from src.Resource.resource_base import Resource, ResourceType, ResourceRequirement

# 파이프 시나리오용 프로세스 생성 함수들

def create_resource_requirements(input_resources, output_resources):
    """입력/출력 자원 딕셔너리를 ResourceRequirement 리스트로 변환"""
    requirements = []
    
    # 입력 자원 요구사항 생성
    for resource_name, quantity in input_resources.items():
        requirements.append(ResourceRequirement(
            resource_type=ResourceType.RAW_MATERIAL,  # 기본값, 필요시 수정
            resource_name=resource_name,
            required_quantity=int(quantity),
            is_mandatory=True
        ))
    
    # 출력 자원 요구사항 생성
    for resource_name, quantity in output_resources.items():
        requirements.append(ResourceRequirement(
            resource_type=ResourceType.SEMI_FINISHED,  # 기본값, 필요시 수정
            resource_name=resource_name,
            required_quantity=int(quantity),
            is_mandatory=True
        ))
    
    return requirements

def create_material_supply_system(env, all_resources, resource_manager):
    """MaterialSupplyManager 기반의 자재 보충 시스템을 구성합니다.

    이 함수는 원자재 제품, 해당 팔레트 버퍼, 그리고 창고 AGV를 연계하여
    자재 보충용 TransportProcess를 생성하고 SupplyRoute에 등록합니다.

    Args:
        env: simpy.Environment 인스턴스
        all_resources: `create_all_resources`로 생성된 전체 자원 딕셔너리

    Returns:
        dict: material_supply_manager, replenish_transports 항목을 포함
    """
    products = all_resources['products']
    transports = all_resources['transports']
    buffers = all_resources['buffers']
    side_panel_sheet = products['raw_materials']['side_panel_sheet']
    back_sheet = products['raw_materials']['back_sheet']
    top_cover_sheet = products['raw_materials']['top_cover_sheet']
    top_support_sheet = products['raw_materials']['top_support_sheet']
    side_panel_pallet_buffer = buffers['pallet_buffers']['side_panel_pallet_buffer']
    back_sheet_pallet_buffer = buffers['pallet_buffers']['back_sheet_pallet_buffer']
    top_cover_pallet_buffer = buffers['pallet_buffers']['top_cover_pallet_buffer']
    lower_cover_pallet_buffer = buffers['pallet_buffers']['lower_cover_pallet_buffer']
    agv_warehouse_side = transports['warehouse_agvs']['agv_warehouse_side']
    agv_warehouse_back = transports['warehouse_agvs']['agv_warehouse_back']
    agv_warehouse_top = transports['warehouse_agvs']['agv_warehouse_top']
    agv_warehouse_lower = transports['warehouse_agvs']['agv_warehouse_lower']

    
    material_supply_manager = MaterialSupplyManager(
        env=env,
        resource_name="자재보충관리자",
        target_buffer=side_panel_pallet_buffer,  # 버퍼 객체 직접 전달
        supply_time=2.0,
        transport_time=4.5,  # loading_time + transport_time + unloading_time + cooldown_time
        initial_inventory_count=30,
        resource_manager=resource_manager
    )
    # MaterialSupplyManager 설정
    material_supply_manager.configure(
        min_threshold=10,
        warn_quantity=20,
        supply_quantity=30
    )
    # TransportProcess signature:
    # TransportProcess(env, id, name, machines, workers, resource_requirements,
    #                  loading_time, transport_time, unloading_time, from_location, to_location,
    #                  cooldown_time, capacity, failure_weight_machine, failure_weight_worker,
    #                  input_resources, output_resources, resource_manager)
    
    # 자재 보충용 TransportProcess들 생성
    side_requirements = create_resource_requirements({"SidePanelSheet": 1}, {"SidePanelSheet": 1})
    replenish_transport_side = TransportProcess(
        env, 'T_REPLENISH_SIDE', '창고→사이드팰릿보충운송', 
        [agv_warehouse_side], [], side_requirements,
        1.0, 3.0, 1.0, None, side_panel_pallet_buffer,
        0.5, 1, 1.0, 1.0, {"SidePanelSheet": 1}, {"SidePanelSheet": 1}, resource_manager
    )
    
    back_requirements = create_resource_requirements({"BackSheet": 1}, {"BackSheet": 1})
    replenish_transport_back = TransportProcess(
        env, 'T_REPLENISH_BACK', '창고→백시트팰릿보충운송', 
        [agv_warehouse_back], [], back_requirements,
        1.0, 3.0, 1.0, None, back_sheet_pallet_buffer,
        0.5, 1, 1.0, 1.0, {"BackSheet": 1}, {"BackSheet": 1}, resource_manager
    )
    
    top_requirements = create_resource_requirements({"TopCoverSheet": 1}, {"TopCoverSheet": 1})
    replenish_transport_top = TransportProcess(
        env, 'T_REPLENISH_TOP', '창고→탑커버팰릿보충운송', 
        [agv_warehouse_top], [], top_requirements,
        1.0, 3.0, 1.0, None, top_cover_pallet_buffer,
        0.5, 1, 1.0, 1.0, {"TopCoverSheet": 1}, {"TopCoverSheet": 1}, resource_manager
    )
    
    lower_requirements = create_resource_requirements({"TopPanelSupportSheet": 1}, {"TopPanelSupportSheet": 1})
    replenish_transport_lower = TransportProcess(
        env, 'T_REPLENISH_LOWER', '창고→로워커버팰릿보충운송', 
        [agv_warehouse_lower], [], lower_requirements,
        1.0, 3.0, 1.0, None, lower_cover_pallet_buffer,
        0.5, 1, 1.0, 1.0, {"TopPanelSupportSheet": 1}, {"TopPanelSupportSheet": 1}, resource_manager
    )
    
    # 자재 보충 TransportProcess들의 버퍼 설정 (창고 → 팰릿 버퍼)
    # 생성자에서 이미 to_location이 설정되었으므로 set_transport_route 호출 불필요
    # replenish_transport_side.set_transport_route(from_location=None, to_location=side_panel_pallet_buffer, quantity=1)  # 창고에서 생성된 자재를 팰릿 버퍼로
    # replenish_transport_back.set_transport_route(from_location=None, to_location=back_sheet_pallet_buffer, quantity=1)
    # replenish_transport_top.set_transport_route(from_location=None, to_location=top_cover_pallet_buffer, quantity=1)
    # replenish_transport_lower.set_transport_route(from_location=None, to_location=lower_cover_pallet_buffer, quantity=1)
    replenish_transports = [replenish_transport_side, replenish_transport_back, replenish_transport_top, replenish_transport_lower]
    
    # MaterialSupplyManager에 TransportProcess 등록 (자동 등록됨)
    # TransportProcess 생성자에서 resource_manager가 제공되면 자동으로 등록됨
    
    # 자재 보충 모니터링 시작 (임계값 기반)
    material_supply_manager.start_supply_monitoring(
        product_name="SidePanelSheet",  # 기본 제품
        supply_quantity=30
    )
    
    # 원자재를 각 공정의 입력 스토어에 초기 공급
    for i in range(4):
        # Unit1의 첫 번째 공정(Blanking)에 원자재 공급
        side_panel_sheet = products['raw_materials']['side_panel_sheet']
        back_sheet = products['raw_materials']['back_sheet']
        top_cover_sheet = products['raw_materials']['top_cover_sheet']
        top_support_sheet = products['raw_materials']['top_support_sheet']
        
        # 각 라인별로 해당 원자재를 첫 번째 공정에 공급
        raw_materials = [side_panel_sheet, back_sheet, top_cover_sheet, top_support_sheet]
        
        # 원자재를 각 공정의 입력 스토어에 직접 추가
        for j, material in enumerate(raw_materials):
            # 각 라인의 첫 번째 공정(Blanking)에 원자재 공급
            # 이는 나중에 create_unit1_processes에서 생성될 공정들에 적용됨
            pass
    return {
        'material_supply_manager': material_supply_manager,
        'replenish_transports': replenish_transports
    }


def create_four_pipeline_workflows(press_lines, unit2_lines, final_lines):
    """4개 라인 각각에 대해 개별 파이프라인 워크플로우 생성
    
    기존의 Unit별 병렬 실행을 개별 공정의 순차 파이프라인으로 변환합니다.
    각 라인마다 Unit1 → Unit2 → Unit3의 모든 공정이 순차적으로 연결됩니다.
    
    Args:
        press_lines: Unit1의 4개 프레스 라인 프로세스들
        unit2_lines: Unit2의 4개 도어쉘 조립/충진 라인 프로세스들  
        final_lines: Unit3의 4개 최종 조립 라인 프로세스들
        
    Returns:
        list: 4개의 독립적인 파이프라인 워크플로우 리스트
    """
    pipeline_workflows = []
    line_names = [
        'SidePanel',
        'BackSheet',
        'TopCover',
        'TopSupport',
    ]
    
    print(f"\n=== 4개 라인 파이프라인 워크플로우 생성 ===")
    
    for i in range(4):
        # 각 라인의 전체 공정을 순차 연결
        # Unit1 → Unit2 → Unit3 순차 파이프라인
        single_line_pipeline = press_lines[i] >> unit2_lines[i] >> final_lines[i]
        
        pipeline_workflows.append(single_line_pipeline)
        
        print(f"라인 {i} ({line_names[i]}) 파이프라인 생성 완료:")
        print(f"  - Unit1: {press_lines[i].process_name}")
        print(f"  - Unit2: {unit2_lines[i].process_name}") 
        print(f"  - Unit3: {final_lines[i].process_name}")
    
    print(f"총 {len(pipeline_workflows)}개 파이프라인 워크플로우 생성 완료\n")
    
    return pipeline_workflows


def continuous_order_generator_for_line(env, pipeline_workflow, line_name, line_id):
    """특정 라인에 대한 연속 주문 생성기
    
    각 라인마다 독립적으로 연속적인 주문을 생성하여 파이프라인에 공급합니다.
    첫 공정(Blanking)의 완료 시간에 맞춰 새로운 주문을 투입합니다.
    
    Args:
        env: SimPy 환경
        pipeline_workflow: 해당 라인의 파이프라인 워크플로우
        line_name: 라인 이름 (예: 'SidePanel')
        line_id: 라인 ID (0~3)
        
    Yields:
        simpy.Event: SimPy 이벤트들
    """
    order_count = 1

    print(f"[라인 {line_id}] {line_name} 연속 주문 생성기 시작")

    while True:
        # 새로운 주문 생성
        order = Product(
            f'{line_name}파이프라인주문{order_count}',
            f'{line_name}_ORDER_{order_count}',
        )

        print(
            f"[시간 {env.now:.1f}] [라인 {line_id}] {line_name} 주문{order_count} 파이프라인 진입"
        )

        # 파이프라인 워크플로우 실행 (비동기)
        env.process(pipeline_workflow.execute(order))

        order_count += 1

        # 다음 주문 생성 간격 - Blanking 공정 시간(10시간)과 동일하게 설정
        # 이렇게 하면 이전 주문이 Drawing으로 넘어갈 때 새 주문이 Blanking을 시작
        yield env.timeout(10)


def start_all_pipeline_generators(env, pipeline_workflows):
    """4개 라인에 각각 연속 주문 공급 시작
    
    4개의 파이프라인 워크플로우에 각각 독립적인 연속 주문 생성기를 연결합니다.
    이를 통해 모든 라인에서 동시에 파이프라인 방식의 제조가 진행됩니다.
    
    Args:
        env: SimPy 환경
        pipeline_workflows: 4개 라인의 파이프라인 워크플로우 리스트
        
    Returns:
        list: 시작된 연속 주문 생성기들의 프로세스 리스트
    """
    line_names = ['SidePanel', 'BackSheet', 'TopCover', 'TopSupport']
    generator_processes = []
    
    print(f"\n=== 4개 라인 연속 주문 공급 시작 ===")
    
    for i, (pipeline, line_name) in enumerate(zip(pipeline_workflows, line_names)):
        # 각 라인마다 독립적인 연속 주문 생성기 시작
        generator_process = env.process(
            continuous_order_generator_for_line(env, pipeline, line_name, i)
        )
        generator_processes.append(generator_process)
        
        print(f"라인 {i} ({line_name}) 연속 주문 생성기 시작됨")
    
    print(f"총 {len(generator_processes)}개 라인에서 연속 주문 공급 시작\n")
    
    return generator_processes



def create_unit1_processes(env, all_resources, resource_manager):
    """Unit1(프레스) 관련 공정 프로세스들을 생성하여 리스트로 반환합니다.

    각 라인별로 Blanking, Drawing, Piercing 공정을 생성하고
    필요한 machine, input/output 매핑, buffer 매핑을 설정합니다.

    Args:
        env: simpy.Environment 인스턴스
        all_resources: 전체 자원 딕셔너리
        resource_manager: 자원 관리자 인스턴스 (Transport 등록 등에 사용)

    Returns:
        list: 4개 라인에 해당하는 Unit1 공정 워크플로우(각각은 프로세스 체인)
    """
    products = all_resources['products']
    machines = all_resources['machines']
    transports = all_resources['transports']
    buffers = all_resources['buffers']
    side_panel_sheet = products['raw_materials']['side_panel_sheet']
    back_sheet = products['raw_materials']['back_sheet']
    top_cover_sheet = products['raw_materials']['top_cover_sheet']
    top_support_sheet = products['raw_materials']['top_support_sheet']
    side_panel = products['semi_finished']['side_panel']
    back_panel = products['semi_finished']['back_panel']
    top_cover = products['semi_finished']['top_cover']
    top_support = products['semi_finished']['top_support']
    press_machines = machines['press_machines']
    buffers1 = buffers['intermediate_buffers']['buffers1']
    pallet_to_unit1_conveyors = transports['pallet_conveyors']['list']
    unit1_conveyors = transports['process_conveyors']['unit1_conveyors']
    press_lines = []
    part_info = [
        ("SidePanel", side_panel_sheet, side_panel),
        ("BackSheet", back_sheet, back_panel),
        ("TopCover", top_cover_sheet, top_cover),
        ("TopSupport", top_support_sheet, top_support),
    ]
    for i in range(4):
        p_name, p_in, p_out = part_info[i]
        # ManufacturingProcess signature:
        # ManufacturingProcess(env, id, name, machines, workers, input_resources, output_resources,
        #                      resource_requirements, processing_time, failure_weight_machine, failure_weight_worker,
        #                      resource_manager, transport_process)
        
        # Blanking 공정
        blanking_requirements = create_resource_requirements({p_in.resource_name: 1}, {p_out.resource_name: 1})
        blanking = ManufacturingProcess(
            env, f'P_BLANK_{i}', f'{p_name}-Blanking', 
            [press_machines[i]], [], 
            {p_in.resource_name: 1}, {p_out.resource_name: 1},
            blanking_requirements, 10, 1.0, 1.0, resource_manager
        )
        blanking.set_output_store_capacity(50)  # 출력 스토어 용량 더 크게 증가
        blanking.enable_output_blocking_feature(False)  # 출력 blocking 비활성화

        # Drawing 공정
        drawing_requirements = create_resource_requirements({p_out.resource_name: 1}, {p_out.resource_name: 1})
        drawing = ManufacturingProcess(
            env, f'P_DRAW_{i}', f'{p_name}-Drawing', 
            [press_machines[i]], [], 
            {p_out.resource_name: 1}, {p_out.resource_name: 1},
            drawing_requirements, 15, 1.0, 1.0, resource_manager
        )
        drawing.set_output_store_capacity(50)  # 출력 스토어 용량 더 크게 증가
        drawing.enable_output_blocking_feature(False)  # 출력 blocking 비활성화

        # Piercing 공정
        piercing_requirements = create_resource_requirements({p_out.resource_name: 1}, {p_out.resource_name: 1})
        piercing = ManufacturingProcess(
            env, f'P_PIERCE_{i}', f'{p_name}-Piercing', 
            [press_machines[i]], [], 
            {p_out.resource_name: 1}, {p_out.resource_name: 1},
            piercing_requirements, 5, 1.0, 1.0, resource_manager
        )
        piercing.set_output_store_capacity(50)  # 출력 스토어 용량 더 크게 증가
        piercing.enable_output_blocking_feature(False)  # 출력 blocking 비활성화


        # 자동 출력 버퍼를 사용하여 다음 공정으로 연결
        # piercing의 자동 출력 버퍼에서 다음 공정이 자동으로 제품을 가져올 수 있음
        print(f"[{p_name} 라인 {i}] piercing 자동 출력 스토어: {piercing.output_store}")

        press_lines.append(blanking >> drawing >> piercing)
    return press_lines


def create_unit2_processes(env, all_resources, resource_manager):
    """Unit2(도어쉘 조립 및 발포충진) 관련 공정들을 생성합니다.

    각 라인별로 도어 조립(AssemblyProcess)과 발포충진(ManufacturingProcess)을
    생성하고 필요한 버퍼와 입력 맵핑을 설정합니다.

    Args:
        env: simpy.Environment 인스턴스
        all_resources: 전체 자원 딕셔너리
        resource_manager: 자원 관리자

    Returns:
        list: 4개 라인에 대한 Unit2 공정 워크플로우 리스트
    """
    products = all_resources['products']
    machines = all_resources['machines']
    transports = all_resources['transports']
    buffers = all_resources['buffers']
    side_panel = products['semi_finished']['side_panel']
    back_panel = products['semi_finished']['back_panel']
    top_cover = products['semi_finished']['top_cover']
    top_support = products['semi_finished']['top_support']
    door_shell = products['semi_finished']['door_shell']
    foamed_door_shell = products['semi_finished']['foamed_door_shell']
    assembly_robots = machines['assembly_robots']
    filling_machines = machines['filling_machines']
    buffers1 = buffers['intermediate_buffers']['buffers1']
    buffers2 = buffers['intermediate_buffers']['buffers2']
    buffers3 = buffers['intermediate_buffers']['buffers3']
    agvs_u1_b1 = transports['inter_unit_agvs']['agvs_u1_b1']
    agvs_b1_assy = transports['inter_unit_agvs']['agvs_b1_assy']
    agvs_assy_b2 = transports['inter_unit_agvs']['agvs_assy_b2']
    agvs_b2_fill = transports['inter_unit_agvs']['agvs_b2_fill']
    agvs_fill_b3 = transports['inter_unit_agvs']['agvs_fill_b3']
    unit2_lines = []
    for i in range(4):
        # AssemblyProcess signature:
        # AssemblyProcess(env, id, name, machines, workers, input_resources, output_resources,
        #                 resource_requirements, assembly_time, failure_weight_machine, failure_weight_worker,
        #                 resource_manager, transport_process)
        
        # Door Assembly 공정
        door_assembly_input = {side_panel.resource_name:1, back_panel.resource_name:1, top_cover.resource_name:1, top_support.resource_name:1}
        door_assembly_output = {door_shell.resource_name:1}
        door_assembly_requirements = create_resource_requirements(door_assembly_input, door_assembly_output)
        door_assembly = AssemblyProcess(
            env, f'P_DOOR_ASSY_{i}', f'도어쉘조립{i}', 
            [assembly_robots[i]], [], 
            door_assembly_input, door_assembly_output,
            door_assembly_requirements, 25, 1.0, 1.0, resource_manager
        )
        door_assembly.set_output_store_capacity(10)  # 출력 스토어 용량 증가

        # 자동 출력 버퍼를 사용하여 다음 공정으로 연결
        print(f"[라인 {i}] door_assembly 자동 출력 스토어: {door_assembly.output_store}")

        # Foam Filling 공정 (ManufacturingProcess)
        foam_filling_input = {door_shell.resource_name:1}
        foam_filling_output = {foamed_door_shell.resource_name:1}
        foam_filling_requirements = create_resource_requirements(foam_filling_input, foam_filling_output)
        foam_filling = ManufacturingProcess(
            env, f'P_FOAM_{i}', f'발포충진{i}', 
            [filling_machines[i]], [], 
            foam_filling_input, foam_filling_output,
            foam_filling_requirements, 50, 1.0, 1.0, resource_manager
        )
        foam_filling.set_output_store_capacity(10)  # 출력 스토어 용량 증가

        # 자동 출력 버퍼를 사용하여 다음 공정으로 연결
        print(f"[라인 {i}] foam_filling 자동 출력 스토어: {foam_filling.output_store}")

        unit2_lines.append(door_assembly >> foam_filling)
    return unit2_lines


def create_unit3_processes(env, all_resources, resource_manager):
    """Unit3(최종 조립/검사) 관련 공정들을 생성합니다.

    각 라인별로 본체조립, 힌지결합, 도어결합, 기능부품 결합, 마감, 검사 등
    최종 공정 체인을 생성합니다.

    Args:
        env: simpy.Environment 인스턴스
        all_resources: 전체 자원 딕셔너리
        resource_manager: 자원 관리자

    Returns:
        list: 4개 라인에 대한 Unit3 공정 워크플로우 리스트
    """
    products = all_resources['products']
    machines = all_resources['machines']
    transports = all_resources['transports']
    buffers = all_resources['buffers']
    workers = all_resources['workers']
    door_shell = products['semi_finished']['door_shell']
    foamed_door_shell = products['semi_finished']['foamed_door_shell']
    main_body = products['raw_materials']['main_body']
    hinge = products['raw_materials']['hinge']
    functional_part = products['raw_materials']['functional_part']
    assembled_body = products['semi_finished']['assembled_body']
    hinge_attached_body = products['semi_finished']['hinge_attached_body']
    door_attached_body = products['semi_finished']['door_attached_body']
    functional_body = products['semi_finished']['functional_body']
    complete_refrigerator = products['finished_product']['complete_refrigerator']
    finished_refrigerator = products['finished_product']['finished_refrigerator']
    final_assembly_robots = machines['final_assembly_robots']
    inspection_machines = machines['inspection_machines']
    inspection_workers = workers['inspection_workers']
    buffers3 = buffers['intermediate_buffers']['buffers3']
    agvs_b3_u3 = transports['inter_unit_agvs']['agvs_b3_u3']
    unit3_conveyors = transports['process_conveyors']['unit3_conveyors']
    final_lines = []
    for i in range(4):
        # Main Assembly 공정
        main_assy_input = {foamed_door_shell.resource_name:1, main_body.resource_name:1}
        main_assy_output = {assembled_body.resource_name:1}
        main_assy_requirements = create_resource_requirements(main_assy_input, main_assy_output)
        main_assy = AssemblyProcess(
            env, f'P_MAIN_ASSY_{i}', f'본체조립{i}', 
            [final_assembly_robots[i]], [], 
            main_assy_input, main_assy_output,
            main_assy_requirements, 20, 1.0, 1.0, resource_manager
        )
        main_assy.set_output_store_capacity(10)  # 출력 스토어 용량 증가

        # 자동 출력 버퍼를 사용하여 다음 공정으로 연결
        print(f"[라인 {i}] main_assy 자동 출력 스토어: {main_assy.output_store}")
        
        # Hinge Installation 공정
        hinge_inst_input = {assembled_body.resource_name:1, hinge.resource_name:1}
        hinge_inst_output = {hinge_attached_body.resource_name:1}
        hinge_inst_requirements = create_resource_requirements(hinge_inst_input, hinge_inst_output)
        hinge_inst = ManufacturingProcess(
            env, f'P_HINGE_{i}', f'힌지결합{i}', 
            [final_assembly_robots[i]], [], 
            hinge_inst_input, hinge_inst_output,
            hinge_inst_requirements, 15, 1.0, 1.0, resource_manager
        )
        hinge_inst.set_output_store_capacity(10)  # 출력 스토어 용량 증가
        print(f"[라인 {i}] hinge_inst 자동 출력 스토어: {hinge_inst.output_store}")
        
        # Door Installation 공정
        door_inst_input = {hinge_attached_body.resource_name:1}
        door_inst_output = {door_attached_body.resource_name:1}
        door_inst_requirements = create_resource_requirements(door_inst_input, door_inst_output)
        door_inst = ManufacturingProcess(
            env, f'P_DOOR_INST_{i}', f'도어결합{i}', 
            [final_assembly_robots[i]], [], 
            door_inst_input, door_inst_output,
            door_inst_requirements, 15, 1.0, 1.0, resource_manager
        )
        door_inst.set_output_store_capacity(10)  # 출력 스토어 용량 증가
        print(f"[라인 {i}] door_inst 자동 출력 스토어: {door_inst.output_store}")
        
        # Functional Parts Installation 공정
        func_inst_input = {door_attached_body.resource_name:1, functional_part.resource_name:1}
        func_inst_output = {functional_body.resource_name:1}
        func_inst_requirements = create_resource_requirements(func_inst_input, func_inst_output)
        func_inst = ManufacturingProcess(
            env, f'P_FUNC_{i}', f'기능부품결합{i}', 
            [final_assembly_robots[i]], [], 
            func_inst_input, func_inst_output,
            func_inst_requirements, 20, 1.0, 1.0, resource_manager
        )
        func_inst.set_output_store_capacity(10)  # 출력 스토어 용량 증가
        print(f"[라인 {i}] func_inst 자동 출력 스토어: {func_inst.output_store}")
        
        # Finishing 공정
        finishing_input = {functional_body.resource_name:1}
        finishing_output = {finished_refrigerator.resource_name:1}
        finishing_requirements = create_resource_requirements(finishing_input, finishing_output)
        finishing = ManufacturingProcess(
            env, f'P_FINISH_{i}', f'최종마감{i}', 
            [final_assembly_robots[i]], [], 
            finishing_input, finishing_output,
            finishing_requirements, 10, 1.0, 1.0, resource_manager
        )
        finishing.set_output_store_capacity(10)  # 출력 스토어 용량 증가
        print(f"[라인 {i}] finishing 자동 출력 스토어: {finishing.output_store}")
        
        # Inspection 공정
        inspection_input = {finished_refrigerator.resource_name:1}
        inspection_output = {complete_refrigerator.resource_name:1}
        inspection_requirements = create_resource_requirements(inspection_input, inspection_output)
        inspection = QualityControlProcess(
            env, f'P_INSPECT_{i}', f'품질검사{i}', 
            [inspection_machines[i]], [inspection_workers[i]], 
            inspection_input, inspection_output,
            inspection_requirements, 20, 1.0, 1.0
        )
        inspection.set_output_store_capacity(10)  # 출력 스토어 용량 증가
        print(f"[라인 {i}] inspection 자동 출력 스토어: {inspection.output_store}")

        final_lines.append(
            main_assy >> hinge_inst >> door_inst >> func_inst >> finishing >> inspection
        )
    return final_lines


def create_transport_processes(env, all_resources, resource_manager):
    """모든 TransportProcess 인스턴스를 생성하고 ResourceManager에 등록합니다.

    Unit 간 이동, 공정 내부 이동 등 라인별로 필요한 운송 프로세스를 생성하고
    resource_manager.register_transport_process로 등록하여 중앙에서 관리되도록 합니다.

    Args:
        env: simpy.Environment 인스턴스
        all_resources: 전체 자원 딕셔너리
        resource_manager: 자원 관리자

    Returns:
        dict: 등록된 transport_count 및 상태 정보
    """
    transports = all_resources['transports']
    unit1_conveyors = transports['process_conveyors']['unit1_conveyors']
    unit3_conveyors = transports['process_conveyors']['unit3_conveyors']
    agvs_u1_b1 = transports['inter_unit_agvs']['agvs_u1_b1']
    agvs_b1_assy = transports['inter_unit_agvs']['agvs_b1_assy']
    agvs_assy_b2 = transports['inter_unit_agvs']['agvs_assy_b2']
    agvs_b2_fill = transports['inter_unit_agvs']['agvs_b2_fill']
    agvs_fill_b3 = transports['inter_unit_agvs']['agvs_fill_b3']
    agvs_b3_u3 = transports['inter_unit_agvs']['agvs_b3_u3']
    transport_count = 0

    # 버퍼와 공정들을 가져옴 (TransportProcess 설정을 위해)
    buffers = all_resources['buffers']
    buffers1 = buffers['intermediate_buffers']['buffers1']
    buffers2 = buffers['intermediate_buffers']['buffers2']
    buffers3 = buffers['intermediate_buffers']['buffers3']
    
    # Unit1, Unit2, Unit3 공정들을 가져옴 (TransportProcess 설정을 위해)
    unit1_lines = create_unit1_processes(env, all_resources, resource_manager)
    unit2_lines = create_unit2_processes(env, all_resources, resource_manager)
    unit3_lines = create_unit3_processes(env, all_resources, resource_manager)
    
    for i in range(4):
        # 공정 간 컨베이어 운송 (공정 → 공정)
        blanking_process = unit1_lines[i].processes[0]  # blanking는 첫 번째 공정
        drawing_process = unit1_lines[i].processes[1]   # drawing는 두 번째 공정
        piercing_process = unit1_lines[i].processes[2]  # piercing는 세 번째 공정
        material_names = ["SidePanel", "BackPanel", "TopCover", "TopPanelSupport"]
        
        # Blanking → Drawing 운송
        blank_draw_requirements = create_resource_requirements({f"{material_names[i]}": 1}, {f"{material_names[i]}": 1})
        transport_blank_draw = TransportProcess(
            env, f'T_U1_L{i}_BD_RM', f'Unit1-라인{i}-Blanking→Drawing-RM운송', 
            [unit1_conveyors[i * 2]], [], blank_draw_requirements,
            0, 2.0, 0, blanking_process.output_store, drawing_process,
            0, 1, 1.0, 1.0, {f"{material_names[i]}": 1}, {f"{material_names[i]}": 1}, resource_manager
        )
        
        # Blanking 공정에 TransportProcess 할당
        blanking_process.set_transport_process(transport_blank_draw)
        transport_count += 1

        # Drawing → Piercing 운송
        draw_pierce_requirements = create_resource_requirements({f"{material_names[i]}": 1}, {f"{material_names[i]}": 1})
        transport_draw_pierce = TransportProcess(
            env, f'T_U1_L{i}_DP_RM', f'Unit1-라인{i}-Drawing→Piercing-RM운송', 
            [unit1_conveyors[i * 2 + 1]], [], draw_pierce_requirements,
            0, 2.0, 0, drawing_process.output_store, piercing_process,
            0, 1, 1.0, 1.0, {f"{material_names[i]}": 1}, {f"{material_names[i]}": 1}, resource_manager
        )
        
        # Drawing 공정에 TransportProcess 할당
        drawing_process.set_transport_process(transport_draw_pierce)
        transport_count += 1

        # Unit1의 piercing 공정에서 자동 출력 버퍼로 제품을 가져와서 Buffer1로 운송 (공정 → 버퍼)
        u1_b1_requirements = create_resource_requirements({f"{material_names[i]}": 1}, {f"{material_names[i]}": 1})
        transport_u1_b1 = TransportProcess(
            env, f'T_U1_B1_L{i}_RM', f'Unit1→Buffer1-라인{i}-RM운송', 
            [agvs_u1_b1[i]], [], u1_b1_requirements,
            1.0, 3.0, 1.0, piercing_process.output_store, buffers1[i],
            0.5, 1, 1.0, 1.0, {f"{material_names[i]}": 1}, {f"{material_names[i]}": 1}, resource_manager
        )
        
        # Piercing 공정에 TransportProcess 할당
        piercing_process.set_transport_process(transport_u1_b1)
        transport_count += 1

        # Buffer1에서 door_assembly 공정으로 제품 운송 (버퍼 → 공정)
        door_assembly_process = unit2_lines[i].processes[0]  # door_assembly는 첫 번째 공정
        b1_assy_requirements = create_resource_requirements({f"{material_names[i]}": 1}, {f"{material_names[i]}": 1})
        transport_b1_assy = TransportProcess(
            env, f'T_B1_ASSY_L{i}_RM', f'Buffer1→조립-라인{i}-RM운송', 
            [agvs_b1_assy[i]], [], b1_assy_requirements,
            1.0, 3.0, 1.0, buffers1[i], door_assembly_process,
            0.5, 1, 1.0, 1.0, {f"{material_names[i]}": 1}, {f"{material_names[i]}": 1}, resource_manager
        )
        transport_count += 1

        # door_assembly 공정에서 자동 출력 버퍼로 제품을 가져와서 Buffer2로 운송 (공정 → 버퍼)
        assy_b2_requirements = create_resource_requirements({"DoorShellAssembly": 1}, {"DoorShellAssembly": 1})
        transport_assy_b2 = TransportProcess(
            env, f'T_ASSY_B2_L{i}_RM', f'조립→Buffer2-라인{i}-RM운송', 
            [agvs_assy_b2[i]], [], assy_b2_requirements,
            1.0, 3.0, 1.0, door_assembly_process.output_store, buffers2[i],
            0.5, 1, 1.0, 1.0, {"DoorShellAssembly": 1}, {"DoorShellAssembly": 1}, resource_manager
        )
        transport_count += 1

        # Buffer2에서 foam_filling 공정으로 제품 운송 (버퍼 → 공정)
        foam_filling_process = unit2_lines[i].processes[1]  # foam_filling은 두 번째 공정
        b2_fill_requirements = create_resource_requirements({"DoorShellAssembly": 1}, {"DoorShellAssembly": 1})
        transport_b2_fill = TransportProcess(
            env, f'T_B2_FILL_L{i}_RM', f'Buffer2→충진-라인{i}-RM운송', 
            [agvs_b2_fill[i]], [], b2_fill_requirements,
            1.0, 3.0, 1.0, buffers2[i], foam_filling_process,
            0.5, 1, 1.0, 1.0, {"DoorShellAssembly": 1}, {"DoorShellAssembly": 1}, resource_manager
        )
        transport_count += 1

        # foam_filling 공정에서 자동 출력 버퍼로 제품을 가져와서 Buffer3로 운송 (공정 → 버퍼)
        fill_b3_requirements = create_resource_requirements({"FoamedDoorShell": 1}, {"FoamedDoorShell": 1})
        transport_fill_b3 = TransportProcess(
            env, f'T_FILL_B3_L{i}_RM', f'충진→Buffer3-라인{i}-RM운송', 
            [agvs_fill_b3[i]], [], fill_b3_requirements,
            1.0, 3.0, 1.0, foam_filling_process.output_store, buffers3[i],
            0.5, 1, 1.0, 1.0, {"FoamedDoorShell": 1}, {"FoamedDoorShell": 1}, resource_manager
        )
        transport_count += 1

        # Buffer3에서 main_assy 공정으로 제품 운송 (버퍼 → 공정)
        main_assy_process = unit3_lines[i].processes[0]  # main_assy는 첫 번째 공정
        b3_u3_requirements = create_resource_requirements({"FoamedDoorShell": 1}, {"FoamedDoorShell": 1})
        transport_b3_u3 = TransportProcess(
            env, f'T_B3_U3_L{i}_RM', f'Buffer3→Unit3-라인{i}-RM운송', 
            [agvs_b3_u3[i]], [], b3_u3_requirements,
            1.0, 3.0, 1.0, buffers3[i], main_assy_process,
            0.5, 1, 1.0, 1.0, {"FoamedDoorShell": 1}, {"FoamedDoorShell": 1}, resource_manager
        )
        transport_count += 1

        # main_assy 공정에서 자동 출력 버퍼로 제품을 가져와서 hinge_inst 공정으로 운송 (공정 → 공정)
        hinge_inst_process = unit3_lines[i].processes[1]  # hinge_inst는 두 번째 공정
        main_hinge_requirements = create_resource_requirements({"AssembledBody": 1}, {"AssembledBody": 1})
        transport_main_hinge = TransportProcess(
            env, f'T_U3_L{i}_MH_RM', f'Unit3-라인{i}-본체조립→힌지결합-RM운송', 
            [unit3_conveyors[i * 5]], [], main_hinge_requirements,
            0, 1.5, 0, main_assy_process.output_store, hinge_inst_process,
            0, 1, 1.0, 1.0, {"AssembledBody": 1}, {"AssembledBody": 1}, resource_manager
        )
        transport_count += 1

        # hinge_inst 공정에서 자동 출력 버퍼로 제품을 가져와서 door_inst 공정으로 운송 (공정 → 공정)
        door_inst_process = unit3_lines[i].processes[2]  # door_inst는 세 번째 공정
        hinge_door_requirements = create_resource_requirements({"HingeAttachedBody": 1}, {"HingeAttachedBody": 1})
        transport_hinge_door = TransportProcess(
            env, f'T_U3_L{i}_HD_RM', f'Unit3-라인{i}-힌지결합→도어결합-RM운송', 
            [unit3_conveyors[i * 5 + 1]], [], hinge_door_requirements,
            0, 1.5, 0, hinge_inst_process.output_store, door_inst_process,
            0, 1, 1.0, 1.0, {"HingeAttachedBody": 1}, {"HingeAttachedBody": 1}, resource_manager
        )
        transport_count += 1

        # door_inst 공정에서 자동 출력 버퍼로 제품을 가져와서 func_inst 공정으로 운송 (공정 → 공정)
        func_inst_process = unit3_lines[i].processes[3]  # func_inst는 네 번째 공정
        door_func_requirements = create_resource_requirements({"DoorAttachedBody": 1}, {"DoorAttachedBody": 1})
        transport_door_func = TransportProcess(
            env, f'T_U3_L{i}_DF_RM', f'Unit3-라인{i}-도어결합→기능부품결합-RM운송', 
            [unit3_conveyors[i * 5 + 2]], [], door_func_requirements,
            0, 1.5, 0, door_inst_process.output_store, func_inst_process,
            0, 1, 1.0, 1.0, {"DoorAttachedBody": 1}, {"DoorAttachedBody": 1}, resource_manager
        )
        transport_count += 1

        # func_inst 공정에서 자동 출력 버퍼로 제품을 가져와서 finishing 공정으로 운송 (공정 → 공정)
        finishing_process = unit3_lines[i].processes[4]  # finishing은 다섯 번째 공정
        func_finish_requirements = create_resource_requirements({"FunctionalBody": 1}, {"FunctionalBody": 1})
        transport_func_finish = TransportProcess(
            env, f'T_U3_L{i}_FF_RM', f'Unit3-라인{i}-기능부품결합→최종마감-RM운송', 
            [unit3_conveyors[i * 5 + 3]], [], func_finish_requirements,
            0, 1.5, 0, func_inst_process.output_store, finishing_process,
            0, 1, 1.0, 1.0, {"FunctionalBody": 1}, {"FunctionalBody": 1}, resource_manager
        )
        transport_count += 1

        # finishing 공정에서 자동 출력 버퍼로 제품을 가져와서 inspection 공정으로 운송 (공정 → 공정)
        inspection_process = unit3_lines[i].processes[5]  # inspection은 여섯 번째 공정
        finish_inspect_requirements = create_resource_requirements({"FinishedRefrigerator": 1}, {"FinishedRefrigerator": 1})
        transport_finish_inspect = TransportProcess(
            env, f'T_U3_L{i}_FI_RM', f'Unit3-라인{i}-최종마감→품질검사-RM운송', 
            [unit3_conveyors[i * 5 + 4]], [], finish_inspect_requirements,
            0, 1.5, 0, finishing_process.output_store, inspection_process,
            0, 1, 1.0, 1.0, {"FinishedRefrigerator": 1}, {"FinishedRefrigerator": 1}, resource_manager
        )
        transport_count += 1
    return {
        'transport_count': transport_count,
        'status': 'completed'
    }


def setup_initial_material_supply(env, unit1_lines, all_resources):
    """각 라인의 첫 번째 공정(Blanking)에 원자재를 초기 공급합니다."""
    products = all_resources['products']
    side_panel_sheet = products['raw_materials']['side_panel_sheet']
    back_sheet = products['raw_materials']['back_sheet']
    top_cover_sheet = products['raw_materials']['top_cover_sheet']
    top_support_sheet = products['raw_materials']['top_support_sheet']
    
    raw_materials = [side_panel_sheet, back_sheet, top_cover_sheet, top_support_sheet]
    
    for i, (line, material) in enumerate(zip(unit1_lines, raw_materials)):
        # 각 라인의 첫 번째 공정(Blanking)에 원자재 공급
        blanking_process = line.processes[0]  # 첫 번째 공정은 Blanking
        
        # 원자재를 입력 스토어에 추가 (Product 객체를 넣어야 함)
        def supply_material(process, material_template):
            # Product 템플릿에서 새로운 인스턴스를 생성하여 공급
            from src.Resource.product import Product
            from src.Resource.resource_base import ResourceType
            
            # 템플릿에서 새로운 Product 인스턴스 생성
            new_material = Product(
                resource_name=material_template.resource_name,
                resource_id=f"{material_template.resource_id}_instance_{env.now}",
                resource_type=material_template.resource_type
            )
            
            # SimPy Store에 새로운 Product 인스턴스를 넣음
            yield process.input_store.put(new_material)
        
        # 비동기적으로 원자재 공급 (Product 템플릿을 사용하여 새 인스턴스 생성)
        env.process(supply_material(blanking_process, material))
        print(f"[라인 {i}] {material.resource_name} 원자재 공급 완료")


def create_pipeline_scenario_components(env, all_resources, resource_manager):
    """파이프라인 시나리오의 모든 컴포넌트를 생성합니다.
    
    기존 scenario_processes의 함수들을 재사용하여 Unit별 프로세스를 생성한 후,
    이를 개별 공정 기반 파이프라인으로 재구성합니다.
    
    Args:
        env: SimPy 환경
        all_resources: 모든 자원이 포함된 딕셔너리
        resource_manager: 자원 관리자
        
    Returns:
        dict: 파이프라인 시나리오 컴포넌트들
    """
    # === 기존 방식으로 Unit별 프로세스 생성 ===
    print("기존 Unit별 프로세스 생성 중...")
    
    # MaterialSupplyManager 기반 자재 보충 시스템 생성
    material_supply_components = create_material_supply_system(env, all_resources, resource_manager)
    material_supply_manager = material_supply_components['material_supply_manager']
    
    # Unit별 프로세스 생성 (기존 함수 재사용)
    press_lines = create_unit1_processes(env, all_resources, resource_manager)
    unit2_lines = create_unit2_processes(env, all_resources, resource_manager)
    final_lines = create_unit3_processes(env, all_resources, resource_manager)
        
    # TransportProcess들을 ResourceManager에 등록
    transport_result = create_transport_processes(env, all_resources, resource_manager)
    transport_count = transport_result['transport_count']
    
    print(f"기존 Unit별 프로세스 생성 완료:")
    print(f"  - Unit1 프레스 라인: {len(press_lines)}개")
    print(f"  - Unit2 조립/충진 라인: {len(unit2_lines)}개") 
    print(f"  - Unit3 최종 조립 라인: {len(final_lines)}개")
    print(f"  - 등록된 TransportProcess: {transport_count}개")
    
    # === 초기 원자재 공급 설정 ===
    print("\n초기 원자재 공급 설정 중...")
    setup_initial_material_supply(env, press_lines, all_resources)
    
    # === 파이프라인 워크플로우로 재구성 ===
    print("\n파이프라인 워크플로우로 재구성 중...")
    
    # 4개 라인 각각을 독립적인 파이프라인으로 구성
    pipeline_workflows = create_four_pipeline_workflows(press_lines, unit2_lines, final_lines)
    
    return {
        'env': env,
        'pipeline_workflows': pipeline_workflows,
        'material_supply_manager': material_supply_manager,
        'transport_count': transport_count,
        'press_lines': press_lines,
        'unit2_lines': unit2_lines, 
        'final_lines': final_lines
    }