# -*- coding: utf-8 -*-
"""
냉장고 시나리오용 Resource 정의 모듈

이 모듈은 냉장고 제조공정 시나리오에서 사용되는 모든 resource들을 
함수 형태로 분리하여 재사용성과 가독성을 향상시킵니다.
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
from src.Resource.resource_base import Resource, ResourceType


def create_products():
    """냉장고 제조에 필요한 모든 제품 및 원자재를 생성합니다."""
    
    # 원자재
    side_panel_sheet = Product('R_SIDE_S', 'SidePanelSheet', '사이드패널시트', resource_type=ResourceType.RAW_MATERIAL)
    back_sheet = Product('R_BACK_S', 'BackSheet', '백시트', resource_type=ResourceType.RAW_MATERIAL)
    top_cover_sheet = Product('R_TOP_S', 'TopCoverSheet', '탑커버시트', resource_type=ResourceType.RAW_MATERIAL)
    top_support_sheet = Product('R_SUPPORT_S', 'TopPanelSupportSheet', '탑패널서포트시트', resource_type=ResourceType.RAW_MATERIAL)
    
    # 반제품
    side_panel = Product('R_SIDE_P', 'SidePanel', '사이드패널', resource_type=ResourceType.SEMI_FINISHED)
    back_panel = Product('R_BACK_P', 'BackPanel', '백패널', resource_type=ResourceType.SEMI_FINISHED)
    top_cover = Product('R_TOP_P', 'TopCover', '탑커버', resource_type=ResourceType.SEMI_FINISHED)
    top_support = Product('R_SUPPORT_P', 'TopPanelSupport', '탑패널서포트', resource_type=ResourceType.SEMI_FINISHED)

    door_shell = Product('R_DOOR_SHELL', 'DoorShellAssembly', '도어쉘조립체', resource_type=ResourceType.SEMI_FINISHED)
    
    main_body = Product('R_MAIN_BODY', 'RefrigeratorMainBody', '냉장고본체', resource_type=ResourceType.SEMI_FINISHED)
    hinge = Product('R_HINGE', 'Hinge', '힌지', resource_type=ResourceType.SEMI_FINISHED)
    functional_part = Product('R_FUNC_PART', 'FunctionalPart', '기능부품', resource_type=ResourceType.SEMI_FINISHED)

    # 최종제품
    final_refrigerator = Product('R_FINAL', 'FinishedRefrigerator', '완성냉장고', resource_type=ResourceType.FINISHED_PRODUCT)

    return {
        'raw_materials': {
            'side_panel_sheet': side_panel_sheet,
            'back_sheet': back_sheet,
            'top_cover_sheet': top_cover_sheet,
            'top_support_sheet': top_support_sheet,
        },
        'semi_finished': {
            'side_panel': side_panel,
            'back_panel': back_panel,
            'top_cover': top_cover,
            'top_support': top_support,
            'door_shell': door_shell,
            'main_body': main_body,
            'hinge': hinge,
            'functional_part': functional_part,
        },
        'finished_product': {
            'final_refrigerator': final_refrigerator,
        }
    }


def create_buffers(env):
    """냉장고 제조에 필요한 모든 버퍼를 생성합니다."""
    
    # 자재창고 및 팰릿 스택 버퍼 정의 (Unit1 앞단에 설치할 4개의 팰릿 스택 버퍼)
    side_panel_pallet_buffer = Buffer(env, 'PALLET_SIDE', 'Side Panel Pallet Stack', 'raw_material', capacity=50)
    back_sheet_pallet_buffer = Buffer(env, 'PALLET_BACK', 'Back Sheet Pallet Stack', 'raw_material', capacity=50)
    top_cover_pallet_buffer = Buffer(env, 'PALLET_TOP', 'Top Cover Pallet Stack', 'raw_material', capacity=50)
    lower_cover_pallet_buffer = Buffer(env, 'PALLET_LOWER', 'Lower Cover Pallet Stack', 'raw_material', capacity=50)
    
    pallet_buffers = [side_panel_pallet_buffer, back_sheet_pallet_buffer, top_cover_pallet_buffer, lower_cover_pallet_buffer]

    # Unit1->Unit2 버퍼 (각 라인당 하나씩, 총 4개)
    buffer1_line1 = Buffer(env, 'BUFFER1_L1', 'Unit1->Unit2 Buffer Line1', 'intermediate', capacity=25)
    buffer1_line2 = Buffer(env, 'BUFFER1_L2', 'Unit1->Unit2 Buffer Line2', 'intermediate', capacity=25)
    buffer1_line3 = Buffer(env, 'BUFFER1_L3', 'Unit1->Unit2 Buffer Line3', 'intermediate', capacity=25)
    buffer1_line4 = Buffer(env, 'BUFFER1_L4', 'Unit1->Unit2 Buffer Line4', 'intermediate', capacity=25)
    buffers1 = [buffer1_line1, buffer1_line2, buffer1_line3, buffer1_line4]
    
    # Unit2에서의 중간 버퍼 (총 4개)
    buffer2_line1 = Buffer(env, 'BUFFER2_L1', 'Unit2 Buffer Line1', 'intermediate', capacity=25)
    buffer2_line2 = Buffer(env, 'BUFFER2_L2', 'Unit2 Buffer Line2', 'intermediate', capacity=25)
    buffer2_line3 = Buffer(env, 'BUFFER2_L3', 'Unit2 Buffer Line3', 'intermediate', capacity=25)
    buffer2_line4 = Buffer(env, 'BUFFER2_L4', 'Unit2 Buffer Line4', 'intermediate', capacity=25)
    buffers2 = [buffer2_line1, buffer2_line2, buffer2_line3, buffer2_line4]
    
    # Unit2->Unit3 버퍼 (각 라인당 하나씩, 총 4개)
    buffer3_line1 = Buffer(env, 'BUFFER3_L1', 'Unit2->Unit3 Buffer Line1', 'intermediate', capacity=25)
    buffer3_line2 = Buffer(env, 'BUFFER3_L2', 'Unit2->Unit3 Buffer Line2', 'intermediate', capacity=25)
    buffer3_line3 = Buffer(env, 'BUFFER3_L3', 'Unit2->Unit3 Buffer Line3', 'intermediate', capacity=25)
    buffer3_line4 = Buffer(env, 'BUFFER3_L4', 'Unit2->Unit3 Buffer Line4', 'intermediate', capacity=25)
    buffers3 = [buffer3_line1, buffer3_line2, buffer3_line3, buffer3_line4]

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
                'buffer1_line1': buffer1_line1, 'buffer1_line2': buffer1_line2, 
                'buffer1_line3': buffer1_line3, 'buffer1_line4': buffer1_line4,
                'buffer2_line1': buffer2_line1, 'buffer2_line2': buffer2_line2,
                'buffer2_line3': buffer2_line3, 'buffer2_line4': buffer2_line4,
                'buffer3_line1': buffer3_line1, 'buffer3_line2': buffer3_line2,
                'buffer3_line3': buffer3_line3, 'buffer3_line4': buffer3_line4,
            }
        }
    }


def create_machines(env):
    """냉장고 제조에 필요한 모든 기계를 생성합니다."""
    
    # 프레스 기계 (4개)
    press_machines = [Machine(env, f'PRESS_M{i}', f'프레스기계{i}', capacity=1, processing_time=1) for i in range(1, 5)]

    # 조립 로봇 (4개)
    assembly_robots = [Machine(env, f'ASSEMBLY_R{i}', f'도어조립로봇{i}', capacity=1, processing_time=25) for i in range(1, 5)]
    
    # 발포 충진기 (4개)
    filling_machines = [Machine(env, f'FILLING_M{i}', f'발포충진기{i}', capacity=1, processing_time=50) for i in range(1, 5)]

    # 최종 조립 로봇 (4개)
    final_assembly_robots = [Machine(env, f'FINAL_R{i}', f'최종조립로봇{i}', capacity=1, processing_time=20) for i in range(1, 5)]
    
    # 품질검사기 (4개)
    inspection_machines = [Machine(env, f'INSPECT_M{i}', f'품질검사기{i}', capacity=1, processing_time=15) for i in range(1, 5)]
    
    # 자재창고 설비 (자동화)
    warehouse_equipment = [Machine(env, 'WAREHOUSE_M1', '자재창고장비', capacity=1, processing_time=2.0)]
    
    return {
        'press_machines': press_machines,
        'assembly_robots': assembly_robots,
        'filling_machines': filling_machines,
        'final_assembly_robots': final_assembly_robots,
        'inspection_machines': inspection_machines,
        'warehouse_equipment': warehouse_equipment,
    }


def create_transports(env):
    """냉장고 제조에 필요한 모든 운송수단을 생성합니다."""
    
    # 자재창고 -> 팰릿버퍼 보충용 AGV (각 버퍼당 1대씩, 총 4대)
    agv_warehouse_side = Transport(env, 'AGV_WH_SIDE', '창고→사이드팰릿-AGV', capacity=5, transport_speed=2.0, transport_type="agv")
    agv_warehouse_back = Transport(env, 'AGV_WH_BACK', '창고→백시트팰릿-AGV', capacity=5, transport_speed=2.0, transport_type="agv")
    agv_warehouse_top = Transport(env, 'AGV_WH_TOP', '창고→탑커버팰릿-AGV', capacity=5, transport_speed=2.0, transport_type="agv")
    agv_warehouse_lower = Transport(env, 'AGV_WH_LOWER', '창고→로워커버팰릿-AGV', capacity=5, transport_speed=2.0, transport_type="agv")
    warehouse_agvs = [agv_warehouse_side, agv_warehouse_back, agv_warehouse_top, agv_warehouse_lower]
    
    # 팰릿버퍼 -> Unit1공정 연결용 컨베이어 (각 버퍼당 1대씩, 총 4대)
    conv_pallet_to_unit1_side = Transport(env, 'CONV_PALLET_SIDE', '사이드팰릿→Unit1-컨베이어', capacity=10, transport_speed=1.5, transport_type="conveyor")
    conv_pallet_to_unit1_back = Transport(env, 'CONV_PALLET_BACK', '백시트팰릿→Unit1-컨베이어', capacity=10, transport_speed=1.5, transport_type="conveyor")
    conv_pallet_to_unit1_top = Transport(env, 'CONV_PALLET_TOP', '탑커버팰릿→Unit1-컨베이어', capacity=10, transport_speed=1.5, transport_type="conveyor")
    conv_pallet_to_unit1_lower = Transport(env, 'CONV_PALLET_LOWER', '로워커버팰릿→Unit1-컨베이어', capacity=10, transport_speed=1.5, transport_type="conveyor")
    pallet_to_unit1_conveyors = [conv_pallet_to_unit1_side, conv_pallet_to_unit1_back, conv_pallet_to_unit1_top, conv_pallet_to_unit1_lower]
    
    # Unit1 -> Buffer1 AGV (각 라인당 1대씩, 총 4대)
    agv_u1_b1_l1 = Transport(env, 'AGV_U1_B1_L1', 'Unit1→Buffer1-라인1-AGV', capacity=3, transport_speed=2.0, transport_type="agv")
    agv_u1_b1_l2 = Transport(env, 'AGV_U1_B1_L2', 'Unit1→Buffer1-라인2-AGV', capacity=3, transport_speed=2.0, transport_type="agv")
    agv_u1_b1_l3 = Transport(env, 'AGV_U1_B1_L3', 'Unit1→Buffer1-라인3-AGV', capacity=3, transport_speed=2.0, transport_type="agv")
    agv_u1_b1_l4 = Transport(env, 'AGV_U1_B1_L4', 'Unit1→Buffer1-라인4-AGV', capacity=3, transport_speed=2.0, transport_type="agv")
    agvs_u1_b1 = [agv_u1_b1_l1, agv_u1_b1_l2, agv_u1_b1_l3, agv_u1_b1_l4]
    
    # Buffer1 -> Assembly AGV (각 라인당 1대씩, 총 4대)
    agv_b1_assy_l1 = Transport(env, 'AGV_B1_ASSY_L1', 'Buffer1→조립-라인1-AGV', capacity=3, transport_speed=2.0, transport_type="agv")
    agv_b1_assy_l2 = Transport(env, 'AGV_B1_ASSY_L2', 'Buffer1→조립-라인2-AGV', capacity=3, transport_speed=2.0, transport_type="agv")
    agv_b1_assy_l3 = Transport(env, 'AGV_B1_ASSY_L3', 'Buffer1→조립-라인3-AGV', capacity=3, transport_speed=2.0, transport_type="agv")
    agv_b1_assy_l4 = Transport(env, 'AGV_B1_ASSY_L4', 'Buffer1→조립-라인4-AGV', capacity=3, transport_speed=2.0, transport_type="agv")
    agvs_b1_assy = [agv_b1_assy_l1, agv_b1_assy_l2, agv_b1_assy_l3, agv_b1_assy_l4]
    
    # Assembly -> Buffer2 AGV (각 라인당 1대씩, 총 4대)
    agv_assy_b2_l1 = Transport(env, 'AGV_ASSY_B2_L1', '조립→Buffer2-라인1-AGV', capacity=3, transport_speed=2.0, transport_type="agv")
    agv_assy_b2_l2 = Transport(env, 'AGV_ASSY_B2_L2', '조립→Buffer2-라인2-AGV', capacity=3, transport_speed=2.0, transport_type="agv")
    agv_assy_b2_l3 = Transport(env, 'AGV_ASSY_B2_L3', '조립→Buffer2-라인3-AGV', capacity=3, transport_speed=2.0, transport_type="agv")
    agv_assy_b2_l4 = Transport(env, 'AGV_ASSY_B2_L4', '조립→Buffer2-라인4-AGV', capacity=3, transport_speed=2.0, transport_type="agv")
    agvs_assy_b2 = [agv_assy_b2_l1, agv_assy_b2_l2, agv_assy_b2_l3, agv_assy_b2_l4]
    
    # Buffer2 -> Filling AGV (각 라인당 1대씩, 총 4대)
    agv_b2_fill_l1 = Transport(env, 'AGV_B2_FILL_L1', 'Buffer2→충진-라인1-AGV', capacity=3, transport_speed=2.0, transport_type="agv")
    agv_b2_fill_l2 = Transport(env, 'AGV_B2_FILL_L2', 'Buffer2→충진-라인2-AGV', capacity=3, transport_speed=2.0, transport_type="agv")
    agv_b2_fill_l3 = Transport(env, 'AGV_B2_FILL_L3', 'Buffer2→충진-라인3-AGV', capacity=3, transport_speed=2.0, transport_type="agv")
    agv_b2_fill_l4 = Transport(env, 'AGV_B2_FILL_L4', 'Buffer2→충진-라인4-AGV', capacity=3, transport_speed=2.0, transport_type="agv")
    agvs_b2_fill = [agv_b2_fill_l1, agv_b2_fill_l2, agv_b2_fill_l3, agv_b2_fill_l4]
    
    # Filling -> Buffer3 AGV (각 라인당 1대씩, 총 4대)
    agv_fill_b3_l1 = Transport(env, 'AGV_FILL_B3_L1', '충진→Buffer3-라인1-AGV', capacity=3, transport_speed=2.0, transport_type="agv")
    agv_fill_b3_l2 = Transport(env, 'AGV_FILL_B3_L2', '충진→Buffer3-라인2-AGV', capacity=3, transport_speed=2.0, transport_type="agv")
    agv_fill_b3_l3 = Transport(env, 'AGV_FILL_B3_L3', '충진→Buffer3-라인3-AGV', capacity=3, transport_speed=2.0, transport_type="agv")
    agv_fill_b3_l4 = Transport(env, 'AGV_FILL_B3_L4', '충진→Buffer3-라인4-AGV', capacity=3, transport_speed=2.0, transport_type="agv")
    agvs_fill_b3 = [agv_fill_b3_l1, agv_fill_b3_l2, agv_fill_b3_l3, agv_fill_b3_l4]
    
    # Buffer3 -> Unit3 AGV (각 라인당 1대씩, 총 4대)
    agv_b3_u3_l1 = Transport(env, 'AGV_B3_U3_L1', 'Buffer3→Unit3-라인1-AGV', capacity=3, transport_speed=2.0, transport_type="agv")
    agv_b3_u3_l2 = Transport(env, 'AGV_B3_U3_L2', 'Buffer3→Unit3-라인2-AGV', capacity=3, transport_speed=2.0, transport_type="agv")
    agv_b3_u3_l3 = Transport(env, 'AGV_B3_U3_L3', 'Buffer3→Unit3-라인3-AGV', capacity=3, transport_speed=2.0, transport_type="agv")
    agv_b3_u3_l4 = Transport(env, 'AGV_B3_U3_L4', 'Buffer3→Unit3-라인4-AGV', capacity=3, transport_speed=2.0, transport_type="agv")
    agvs_b3_u3 = [agv_b3_u3_l1, agv_b3_u3_l2, agv_b3_u3_l3, agv_b3_u3_l4]
    
    # Unit1 공정간 컨베이어 (각 라인당 2개씩, 총 8개)
    unit1_conveyors = []
    for i in range(4):
        conv1 = Transport(env, f'CONV_U1_L{i}_1', f'Unit1-라인{i}-컨베이어1', capacity=10, transport_speed=1.5, transport_type="conveyor")
        conv2 = Transport(env, f'CONV_U1_L{i}_2', f'Unit1-라인{i}-컨베이어2', capacity=10, transport_speed=1.5, transport_type="conveyor")
        unit1_conveyors.extend([conv1, conv2])
    
    # Unit3 공정간 컨베이어 (각 라인당 5개씩, 총 20개)
    unit3_conveyors = []
    for i in range(4):
        for j in range(5):
            conv = Transport(env, f'CONV_U3_L{i}_{j+1}', f'Unit3-라인{i}-컨베이어{j+1}', capacity=8, transport_speed=1.2, transport_type="conveyor")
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
        }
    }


def create_all_resources(env):
    """모든 resource를 통합하여 생성합니다."""
    
    products = create_products()
    machines = create_machines(env)
    transports = create_transports(env)
    buffers = create_buffers(env)
    
    return {
        'products': products,
        'machines': machines,
        'transports': transports,
        'buffers': buffers
    }