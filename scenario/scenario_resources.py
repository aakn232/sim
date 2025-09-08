# -*- coding: utf-8 -*-
"""
파이프라인 시나리오용 Resource 정의 모듈

기존 scenario_resources.py를 그대로 재사용합니다.
파이프라인 시나리오는 동일한 자원을 사용하되, 사용 패턴만 변경합니다.

자동 출력 버퍼 사용:
- 모든 제조 공정은 자동으로 output_store를 생성
- 제품 흐름: raw_materials → semi_finished → finished_product
- 각 공정 완료 시 자동으로 다음 공정의 입력 버퍼로 제품 이동
"""

import os
import sys

# 프로젝트 루트를 파이썬 모듈 검색 경로에 추가
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from src.Resource.machine import Machine
from src.Resource.transport import Transport
from src.Resource.buffer import Buffer
from src.Resource.product import Product
from src.Resource.worker import Worker
from src.Resource.resource_base import Resource, ResourceType, ResourceRequirement


def create_products(resource_manager=None):
    """제품(Product) 객체들을 생성하여 카테고리별 딕셔너리로 반환합니다.

    각 제품은 시뮬레이션에서 사용되는 자원(Resource)으로 정의되며,
    원자재(raw), 반제품(semi-finished), 완제품(finished)의 분류로 정리됩니다.

    Args:
        resource_manager: 자원 관리자 인스턴스 (자동 등록용)

    Returns:
        dict: 'raw_materials', 'semi_finished', 'finished_product' 키를 가진 제품 사전
    """
    side_panel_sheet = Product('SidePanelSheet', 'R_SIDE_S', resource_type=ResourceType.RAW_MATERIAL, resource_manager=resource_manager)
    back_sheet = Product('BackSheet', 'R_BACK_S', resource_type=ResourceType.RAW_MATERIAL, resource_manager=resource_manager)
    top_cover_sheet = Product('TopCoverSheet', 'R_TOP_S', resource_type=ResourceType.RAW_MATERIAL, resource_manager=resource_manager)
    top_support_sheet = Product('TopPanelSupportSheet', 'R_SUPPORT_S', resource_type=ResourceType.RAW_MATERIAL, resource_manager=resource_manager)

    side_panel = Product('SidePanel', 'R_SIDE_P', resource_type=ResourceType.SEMI_FINISHED, resource_manager=resource_manager)
    back_panel = Product('BackPanel', 'R_BACK_P', resource_type=ResourceType.SEMI_FINISHED, resource_manager=resource_manager)
    top_cover = Product('TopCover', 'R_TOP_P', resource_type=ResourceType.SEMI_FINISHED, resource_manager=resource_manager)
    top_support = Product('TopPanelSupport', 'R_SUPPORT_P', resource_type=ResourceType.SEMI_FINISHED, resource_manager=resource_manager)
    door_shell = Product('DoorShellAssembly', 'R_DOOR_SHELL', resource_type=ResourceType.SEMI_FINISHED, resource_manager=resource_manager)
    foamed_door_shell = Product('FoamedDoorShell', 'R_FOAMED_DOOR_SHELL', resource_type=ResourceType.SEMI_FINISHED, resource_manager=resource_manager)
    main_body = Product('RefrigeratorMainBody', 'R_MAIN_BODY', resource_type=ResourceType.RAW_MATERIAL, resource_manager=resource_manager)
    hinge = Product('Hinge', 'R_HINGE', resource_type=ResourceType.RAW_MATERIAL, resource_manager=resource_manager)
    functional_part = Product('FunctionalPart', 'R_FUNC_PART', resource_type=ResourceType.RAW_MATERIAL, resource_manager=resource_manager)
    
    # Unit3 중간 단계 제품들
    assembled_body = Product('AssembledBody', 'R_ASSEMBLED_BODY', resource_type=ResourceType.SEMI_FINISHED, resource_manager=resource_manager)
    hinge_attached_body = Product('HingeAttachedBody', 'R_HINGE_ATTACHED', resource_type=ResourceType.SEMI_FINISHED, resource_manager=resource_manager)
    door_attached_body = Product('DoorAttachedBody', 'R_DOOR_ATTACHED', resource_type=ResourceType.SEMI_FINISHED, resource_manager=resource_manager)
    functional_body = Product('FunctionalBody', 'R_FUNCTIONAL_BODY', resource_type=ResourceType.SEMI_FINISHED, resource_manager=resource_manager)

    # Unit4 최종 제품ㄷ들
    finished_refrigerator = Product('FinishedRefrigerator', 'R_FINISHED', resource_type=ResourceType.FINISHED_PRODUCT, resource_manager=resource_manager)
    complete_refrigerator = Product('Complete_refrigerator', 'R_COMPLETE', resource_type=ResourceType.FINISHED_PRODUCT, resource_manager=resource_manager)

    return {
        'raw_materials': {
            'side_panel_sheet': side_panel_sheet,
            'back_sheet': back_sheet,
            'top_cover_sheet': top_cover_sheet,
            'top_support_sheet': top_support_sheet,
            'main_body': main_body,
            'hinge': hinge,
            'functional_part': functional_part,
        },
        'semi_finished': {
            'side_panel': side_panel,
            'back_panel': back_panel,
            'top_cover': top_cover,
            'top_support': top_support,
            'door_shell': door_shell,
            'foamed_door_shell': foamed_door_shell,
            'assembled_body': assembled_body,
            'hinge_attached_body': hinge_attached_body,
            'door_attached_body': door_attached_body,
            'functional_body': functional_body,
        },
        'finished_product': {
            'complete_refrigerator': complete_refrigerator,
            'finished_refrigerator': finished_refrigerator,
        },
    }


def create_buffers(env, resource_manager=None):
    """시뮬레이션에서 사용하는 버퍼(Buffer)들을 생성하여 반환합니다.

    버퍼는 원자재 팔레트 버퍼 및 공정 간(intermediate) 버퍼(라인별)를 포함합니다.

    Args:
        env: simpy.Environment 인스턴스
        resource_manager: 자원 관리자 인스턴스 (자동 등록용)

    Returns:
        dict: 'pallet_buffers' 및 'intermediate_buffers'를 포함한 버퍼 사전
    """
    # Pallet buffers (원자재 보관)
    side_panel_pallet_buffer = Buffer(env, 'PALLET_SIDE', 'Side_Panel_Pallet_Stack', 'raw_material', capacity=50, resource_manager=resource_manager)
    back_sheet_pallet_buffer = Buffer(env, 'PALLET_BACK', 'Back_Sheet_Pallet_Stack', 'raw_material', capacity=50, resource_manager=resource_manager)
    top_cover_pallet_buffer = Buffer(env, 'PALLET_TOP', 'Top_Cover_Pallet_Stack', 'raw_material', capacity=50, resource_manager=resource_manager)
    lower_cover_pallet_buffer = Buffer(env, 'PALLET_LOWER', 'Lower_Cover_Pallet_Stack', 'raw_material', capacity=50, resource_manager=resource_manager)
    pallet_buffers = [
        side_panel_pallet_buffer,
        back_sheet_pallet_buffer,
        top_cover_pallet_buffer,
        lower_cover_pallet_buffer,
    ]

    # Unit 간 인터미디어트 버퍼 (4 라인)
    buffer1_line0 = Buffer(env, 'BUFFER1_L0', 'Unit1_To_Unit2_Buffer_Line0', 'intermediate', capacity=25, resource_manager=resource_manager)
    buffer1_line1 = Buffer(env, 'BUFFER1_L1', 'Unit1_To_Unit2_Buffer_Line1', 'intermediate', capacity=25, resource_manager=resource_manager)
    buffer1_line2 = Buffer(env, 'BUFFER1_L2', 'Unit1_To_Unit2_Buffer_Line2', 'intermediate', capacity=25, resource_manager=resource_manager)
    buffer1_line3 = Buffer(env, 'BUFFER1_L3', 'Unit1_To_Unit2_Buffer_Line3', 'intermediate', capacity=25, resource_manager=resource_manager)
    buffers1 = [buffer1_line0, buffer1_line1, buffer1_line2, buffer1_line3]

    buffer2_line0 = Buffer(env, 'BUFFER2_L0', 'Unit2_Buffer_Line0', 'intermediate', capacity=25, resource_manager=resource_manager)
    buffer2_line1 = Buffer(env, 'BUFFER2_L1', 'Unit2_Buffer_Line1', 'intermediate', capacity=25, resource_manager=resource_manager)
    buffer2_line2 = Buffer(env, 'BUFFER2_L2', 'Unit2_Buffer_Line2', 'intermediate', capacity=25, resource_manager=resource_manager)
    buffer2_line3 = Buffer(env, 'BUFFER2_L3', 'Unit2_Buffer_Line3', 'intermediate', capacity=25, resource_manager=resource_manager)
    buffers2 = [buffer2_line0, buffer2_line1, buffer2_line2, buffer2_line3]

    buffer3_line0 = Buffer(env, 'BUFFER3_L0', 'Unit2_To_Unit3_Buffer_Line0', 'intermediate', capacity=25, resource_manager=resource_manager)
    buffer3_line1 = Buffer(env, 'BUFFER3_L1', 'Unit2_To_Unit3_Buffer_Line1', 'intermediate', capacity=25, resource_manager=resource_manager)
    buffer3_line2 = Buffer(env, 'BUFFER3_L2', 'Unit2_To_Unit3_Buffer_Line2', 'intermediate', capacity=25, resource_manager=resource_manager)
    buffer3_line3 = Buffer(env, 'BUFFER3_L3', 'Unit2_To_Unit3_Buffer_Line3', 'intermediate', capacity=25, resource_manager=resource_manager)
    buffers3 = [buffer3_line0, buffer3_line1, buffer3_line2, buffer3_line3]

    return {
        'pallet_buffers': {
            'side_panel_pallet_buffer': side_panel_pallet_buffer,
            'back_sheet_pallet_buffer': back_sheet_pallet_buffer,
            'top_cover_pallet_buffer': top_cover_pallet_buffer,
            'lower_cover_pallet_buffer': lower_cover_pallet_buffer,
            'list': pallet_buffers,
        },
        'intermediate_buffers': {
            'buffers1': buffers1,
            'buffers2': buffers2,
            'buffers3': buffers3,
            'individual': {
                'buffer1_line0': buffer1_line0,
                'buffer1_line1': buffer1_line1,
                'buffer1_line2': buffer1_line2,
                'buffer1_line3': buffer1_line3,
                'buffer2_line0': buffer2_line0,
                'buffer2_line1': buffer2_line1,
                'buffer2_line2': buffer2_line2,
                'buffer2_line3': buffer2_line3,
                'buffer3_line0': buffer3_line0,
                'buffer3_line1': buffer3_line1,
                'buffer3_line2': buffer3_line2,
                'buffer3_line3': buffer3_line3,
            },
        },
    }


def create_machines(env, resource_manager=None):
    """공정에서 사용할 기계 및 설비(Machine) 인스턴스들을 생성하여 반환합니다.

    각 Unit 및 공정 유형별로 필요한 기계(프레스, 조립로봇, 충진기, 검사기 등)를
    라인 수(4) 기준으로 생성합니다.

    Args:
        env: simpy.Environment 인스턴스
        resource_manager: 자원 관리자 인스턴스 (자동 등록용)

    Returns:
        dict: 기계군을 키로 갖는 딕셔너리
    """
    press_machines = [
        Machine(env, f'PRESS_M{i}', f'프레스기계{i}', capacity=1, processing_time=1, resource_manager=resource_manager)
        for i in range(0, 4)
    ]

    assembly_robots = [
        Machine(env, f'ASSEMBLY_R{i}', f'도어조립로봇{i}', capacity=1, processing_time=25, resource_manager=resource_manager)
        for i in range(0, 4)
    ]

    filling_machines = [
        Machine(env, f'FILLING_M{i}', f'발포충진기{i}', capacity=1, processing_time=50, resource_manager=resource_manager)
        for i in range(0, 4)
    ]

    final_assembly_robots = [
        Machine(env, f'FINAL_R{i}', f'최종조립로봇{i}', capacity=1, processing_time=20, resource_manager=resource_manager)
        for i in range(0, 4)
    ]

    inspection_machines = [
        Machine(env, f'INSPECT_M{i}', f'품질검사기{i}', capacity=1, processing_time=15, resource_manager=resource_manager)
        for i in range(0, 4)
    ]

    warehouse_equipment = [Machine(env, 'WAREHOUSE_M1', '자재창고장비', capacity=1, processing_time=2.0, resource_manager=resource_manager)]

    return {
        'press_machines': press_machines,
        'assembly_robots': assembly_robots,
        'filling_machines': filling_machines,
        'final_assembly_robots': final_assembly_robots,
        'inspection_machines': inspection_machines,
        'warehouse_equipment': warehouse_equipment,
    }


def create_workers(env, resource_manager=None):
    """공정에서 사용할 작업자(Worker) 인스턴스들을 생성하여 반환합니다.

    품질 검사 등 특정 작업을 수행하는 작업자들을 생성합니다.

    Args:
        env: simpy.Environment 인스턴스
        resource_manager: 자원 관리자 인스턴스 (자동 등록용)

    Returns:
        dict: 작업자군을 키로 갖는 딕셔너리
    """
    inspection_workers = [
        Worker(env, f'INSPECT_W{i}', f'품질검사작업자{i}', skills=['quality_inspection'], resource_manager=resource_manager)
        for i in range(0, 4)
    ]

    return {
        'inspection_workers': inspection_workers,
    }


def create_transports(env, resource_manager=None):
    """운송 수단(Transport) 인스턴스들(AGV, 컨베이어 등)을 생성하여 반환합니다.

    창고↔원자재용 AGV, 팰릿용 컨베이어, Unit 간 AGV 및 Unit 내부 컨베이어들을
    라인별로 생성하여 구조화된 딕셔너리로 반환합니다.

    Args:
        env: simpy.Environment 인스턴스
        resource_manager: 자원 관리자 인스턴스 (자동 등록용)

    Returns:
        dict: 운송 수단들을 분류한 딕셔너리
    """
    # 창고 <-> 원자재 AGV
    agv_warehouse_side = Transport(env, 'AGV_WH_SIDE', '창고→사이드팰릿-AGV', capacity=5, transport_speed=2.0, transport_type="agv", resource_manager=resource_manager)
    agv_warehouse_back = Transport(env, 'AGV_WH_BACK', '창고→백시트팰릿-AGV', capacity=5, transport_speed=2.0, transport_type="agv", resource_manager=resource_manager)
    agv_warehouse_top = Transport(env, 'AGV_WH_TOP', '창고→탑커버팰릿-AGV', capacity=5, transport_speed=2.0, transport_type="agv", resource_manager=resource_manager)
    agv_warehouse_lower = Transport(env, 'AGV_WH_LOWER', '창고→로워커버팰릿-AGV', capacity=5, transport_speed=2.0, transport_type="agv", resource_manager=resource_manager)

    warehouse_agvs = [agv_warehouse_side, agv_warehouse_back, agv_warehouse_top, agv_warehouse_lower]

    # 팰릿 -> Unit1 컨베이어
    conv_pallet_to_unit1_side = Transport(env, 'CONV_PALLET_SIDE', '사이드팰릿→Unit1-컨베이어', capacity=10, transport_speed=1.5, transport_type="conveyor", resource_manager=resource_manager)
    conv_pallet_to_unit1_back = Transport(env, 'CONV_PALLET_BACK', '백시트팰릿→Unit1-컨베이어', capacity=10, transport_speed=1.5, transport_type="conveyor", resource_manager=resource_manager)
    conv_pallet_to_unit1_top = Transport(env, 'CONV_PALLET_TOP', '탑커버팰릿→Unit1-컨베이어', capacity=10, transport_speed=1.5, transport_type="conveyor", resource_manager=resource_manager)
    conv_pallet_to_unit1_lower = Transport(env, 'CONV_PALLET_LOWER', '로워커버팰릿→Unit1-컨베이어', capacity=10, transport_speed=1.5, transport_type="conveyor", resource_manager=resource_manager)

    pallet_to_unit1_conveyors = [
        conv_pallet_to_unit1_side,
        conv_pallet_to_unit1_back,
        conv_pallet_to_unit1_top,
        conv_pallet_to_unit1_lower,
    ]

    # Unit1 -> Buffer1 AGV (라인별)
    agvs_u1_b1 = [
        Transport(env, f'AGV_U1_B1_L{i}', f'Unit1→Buffer1-라인{i}-AGV', capacity=3, transport_speed=2.0, transport_type="agv", resource_manager=resource_manager)
        for i in range(0, 4)
    ]

    # Buffer1 -> 조립 AGV
    agvs_b1_assy = [
        Transport(env, f'AGV_B1_ASSY_L{i}', f'Buffer1→조립-라인{i}-AGV', capacity=3, transport_speed=2.0, transport_type="agv", resource_manager=resource_manager)
        for i in range(0, 4)
    ]

    # 조립 -> Buffer2 AGV
    agvs_assy_b2 = [
        Transport(env, f'AGV_ASSY_B2_L{i}', f'조립→Buffer2-라인{i}-AGV', capacity=3, transport_speed=2.0, transport_type="agv", resource_manager=resource_manager)
        for i in range(0, 4)
    ]

    # Buffer2 -> 충진 AGV
    agvs_b2_fill = [
        Transport(env, f'AGV_B2_FILL_L{i}', f'Buffer2→충진-라인{i}-AGV', capacity=3, transport_speed=2.0, transport_type="agv", resource_manager=resource_manager)
        for i in range(0, 4)
    ]

    # 충진 -> Buffer3 AGV
    agvs_fill_b3 = [
        Transport(env, f'AGV_FILL_B3_L{i}', f'충진→Buffer3-라인{i}-AGV', capacity=3, transport_speed=2.0, transport_type="agv", resource_manager=resource_manager)
        for i in range(0, 4)
    ]

    # Buffer3 -> Unit3 AGV
    agvs_b3_u3 = [
        Transport(env, f'AGV_B3_U3_L{i}', f'Buffer3→Unit3-라인{i}-AGV', capacity=3, transport_speed=2.0, transport_type="agv", resource_manager=resource_manager)
        for i in range(0, 4)
    ]

    # Unit1 내부 컨베이어 (라인별, 2개씩)
    unit1_conveyors = []
    for i in range(4):
        conv1 = Transport(env, f'CONV_U1_L{i}_0', f'Unit1-라인{i}-컨베이어0', capacity=10, transport_speed=1.5, transport_type="conveyor", resource_manager=resource_manager)
        conv2 = Transport(env, f'CONV_U1_L{i}_1', f'Unit1-라인{i}-컨베이어1', capacity=10, transport_speed=1.5, transport_type="conveyor", resource_manager=resource_manager)
        unit1_conveyors.extend([conv1, conv2])

    # Unit3 내부 컨베이어 (라인별, 5개씩)
    unit3_conveyors = []
    for i in range(4):
        for j in range(5):
            conv = Transport(env, f'CONV_U3_L{i}_{j}', f'Unit3-라인{i}-컨베이어{j}', capacity=8, transport_speed=1.2, transport_type="conveyor", resource_manager=resource_manager)
            unit3_conveyors.append(conv)

    return {
        'warehouse_agvs': {
            'agv_warehouse_side': agv_warehouse_side,
            'agv_warehouse_back': agv_warehouse_back,
            'agv_warehouse_top': agv_warehouse_top,
            'agv_warehouse_lower': agv_warehouse_lower,
            'list': warehouse_agvs,
        },
        'pallet_conveyors': {
            'conv_pallet_to_unit1_side': conv_pallet_to_unit1_side,
            'conv_pallet_to_unit1_back': conv_pallet_to_unit1_back,
            'conv_pallet_to_unit1_top': conv_pallet_to_unit1_top,
            'conv_pallet_to_unit1_lower': conv_pallet_to_unit1_lower,
            'list': pallet_to_unit1_conveyors,
        },
        'inter_unit_agvs': {
            'agvs_u1_b1': agvs_u1_b1,
            'agvs_b1_assy': agvs_b1_assy,
            'agvs_assy_b2': agvs_assy_b2,
            'agvs_b2_fill': agvs_b2_fill,
            'agvs_fill_b3': agvs_fill_b3,
            'agvs_b3_u3': agvs_b3_u3,
        },
        'process_conveyors': {
            'unit1_conveyors': unit1_conveyors,
            'unit3_conveyors': unit3_conveyors,
        },
    }


def create_all_resources(env, resource_manager=None):
    """모든 자원(제품, 기계, 운송, 버퍼, 작업자)을 생성하여 하나의 딕셔너리로 결합하여 반환합니다.

    이 함수는 시나리오 초기화 시 호출되어 시뮬레이션 전반에서 사용할
    리소스 구조를 일괄 생성합니다.

    Args:
        env: simpy.Environment 인스턴스
        resource_manager: 자원 관리자 인스턴스 (자동 등록용)

    Returns:
        dict: 'products','machines','transports','buffers','workers'를 포함한 전체 자원 딕셔너리
    """
    products = create_products(resource_manager)
    machines = create_machines(env, resource_manager)
    transports = create_transports(env, resource_manager)
    buffers = create_buffers(env, resource_manager)
    workers = create_workers(env, resource_manager)

    return {
        'products': products,
        'machines': machines,
        'transports': transports,
        'buffers': buffers,
        'workers': workers,
    }