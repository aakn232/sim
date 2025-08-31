# -*- coding: utf-8 -*-
"""
냉장고 시나리오용 Process 정의 모듈

이 모듈은 냉장고 제조공정 시나리오에서 사용되는 모든 프로세스들을 
함수 형태로 분리하여 재사용성과 가독성을 향상시킵니다.
"""

import os
import sys

# 프로젝트 루트를 파이썬 모듈 검색 경로에 추가
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from src.Processes.supply import MaterialSupplyManager, SupplyRoute, SupplyStrategy
from src.Processes.manufacturing_process import ManufacturingProcess
from src.Processes.assembly_process import AssemblyProcess
from src.Processes.quality_control_process import QualityControlProcess
from src.Processes.transport_process import TransportProcess
from src.Flow.multi_group_flow import MultiProcessGroup
from src.Flow.process_chain import ProcessChain
from src.Resource.product import Product


def create_material_supply_system(env, all_resources):
    """MaterialSupplyManager 기반 자재 보충 시스템을 생성합니다.
    
    Args:
        env: SimPy 환경
        all_resources: 모든 자원이 포함된 딕셔너리
        
    Returns:
        dict: 자재공급 관련 컴포넌트들 (material_supply_manager, supply_routes, replenish_transports)
    """
    products = all_resources['products']
    transports = all_resources['transports']
    buffers = all_resources['buffers']
    
    # 원자재 추출
    side_panel_sheet = products['raw_materials']['side_panel_sheet']
    back_sheet = products['raw_materials']['back_sheet']
    top_cover_sheet = products['raw_materials']['top_cover_sheet']
    top_support_sheet = products['raw_materials']['top_support_sheet']
    
    # 팰릿 버퍼 추출
    side_panel_pallet_buffer = buffers['pallet_buffers']['side_panel_pallet_buffer']
    back_sheet_pallet_buffer = buffers['pallet_buffers']['back_sheet_pallet_buffer']
    top_cover_pallet_buffer = buffers['pallet_buffers']['top_cover_pallet_buffer']
    lower_cover_pallet_buffer = buffers['pallet_buffers']['lower_cover_pallet_buffer']
    
    # 창고 AGV 추출
    agv_warehouse_side = transports['warehouse_agvs']['agv_warehouse_side']
    agv_warehouse_back = transports['warehouse_agvs']['agv_warehouse_back']
    agv_warehouse_top = transports['warehouse_agvs']['agv_warehouse_top']
    agv_warehouse_lower = transports['warehouse_agvs']['agv_warehouse_lower']
    
    # MaterialSupplyManager 생성
    material_supply_manager = MaterialSupplyManager(
        env=env,
        process_id="supply_manager",
        process_name="자재보충관리자"
    )
    
    # Resource 객체에 자재 보충 설정 추가
    material_resources = [side_panel_sheet, back_sheet, top_cover_sheet, top_support_sheet]
    for resource in material_resources:
        material_supply_manager.configure_material_resource(resource, {
            'default_quantity': 30,
            'min_threshold': 10,
            'warning_threshold': 20,
            'supply_time': 2.0
        })
        material_supply_manager.register_material(resource)
    
    # 버퍼 보충 운송 프로세스들 정의
    replenish_transport_side = TransportProcess(env, 'T_REPLENISH_SIDE', '창고→사이드팰릿보충운송', 
                                              [agv_warehouse_side], [], 
                                              {}, {}, [], 1.0, 3.0, 1.0, 0.5)
    replenish_transport_back = TransportProcess(env, 'T_REPLENISH_BACK', '창고→백시트팰릿보충운송', 
                                              [agv_warehouse_back], [], 
                                              {}, {}, [], 1.0, 3.0, 1.0, 0.5)
    replenish_transport_top = TransportProcess(env, 'T_REPLENISH_TOP', '창고→탑커버팰릿보충운송', 
                                             [agv_warehouse_top], [], 
                                             {}, {}, [], 1.0, 3.0, 1.0, 0.5)
    replenish_transport_lower = TransportProcess(env, 'T_REPLENISH_LOWER', '창고→로워커버팰릿보충운송', 
                                               [agv_warehouse_lower], [], 
                                               {}, {}, [], 1.0, 3.0, 1.0, 0.5)
    
    replenish_transports = [replenish_transport_side, replenish_transport_back, 
                           replenish_transport_top, replenish_transport_lower]
    
    # 공급 경로 등록
    supply_routes = [
        SupplyRoute('route_side', side_panel_pallet_buffer, replenish_transport_side, side_panel_sheet),
        SupplyRoute('route_back', back_sheet_pallet_buffer, replenish_transport_back, back_sheet),
        SupplyRoute('route_top', top_cover_pallet_buffer, replenish_transport_top, top_cover_sheet),
        SupplyRoute('route_lower', lower_cover_pallet_buffer, replenish_transport_lower, top_support_sheet)
    ]
    
    for route in supply_routes:
        material_supply_manager.register_supply_route(route.source_id, route)
    
    # 자동 모니터링 시작 및 초기 재고 설정
    material_supply_manager.start_supply_monitoring(SupplyStrategy.THRESHOLD_BASED)
    material_supply_manager.setup_initial_inventory()
    
    return {
        'material_supply_manager': material_supply_manager,
        'supply_routes': supply_routes,
        'replenish_transports': replenish_transports
    }


def create_unit1_processes(env, all_resources, resource_manager):
    """Unit1 프레스 공정들을 생성합니다.
    
    Args:
        env: SimPy 환경
        all_resources: 모든 자원이 포함된 딕셔너리
        resource_manager: 자원 관리자
        
    Returns:
        list: Unit1의 4개 프레스 라인 프로세스들
    """
    products = all_resources['products']
    machines = all_resources['machines']
    transports = all_resources['transports']
    buffers = all_resources['buffers']
    
    # 필요한 자원들 추출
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
    
    # Unit1 프레스 라인들 생성
    press_lines = []
    part_info = [
        ("SidePanel", side_panel_sheet, side_panel), 
        ("BackSheet", back_sheet, back_panel),
        ("TopCover", top_cover_sheet, top_cover), 
        ("TopSupport", top_support_sheet, top_support)
    ]
    
    for i in range(4):
        p_name, p_in, p_out = part_info[i]
        
        # 팰릿버퍼에서 Unit1 공정으로의 운송 프로세스 생성 (자동화된 컨베이어)
        transport_pallet_to_blank = TransportProcess(env, f'T_PALLET_BLANK_{i}', f'{p_name}-팰릿→Blanking운송', 
                                                   [pallet_to_unit1_conveyors[i]], [], 
                                                   {}, {}, [], 0, 1.5, 0, 0,
                                                   from_location=f"PALLET_{i}", to_location=f"BLANK_{i}")
        
        # 공정들 생성 - blanking은 팰릿버퍼에서 운송으로 자재를 받음 (완전 자동화)
        blanking = ManufacturingProcess(env, f'P_BLANK_{i}', f'{p_name}-Blanking', [press_machines[i]], [], 
                                      {p_in.name:1}, {p_out.name:1}, [], 10, resource_manager=resource_manager)
        blanking.enable_physical_resource_checking(True)
        
        drawing = ManufacturingProcess(env, f'P_DRAW_{i}', f'{p_name}-Drawing', [press_machines[i]], [], 
                                     {p_out.name:1}, {p_out.name:1}, [], 15, resource_manager=resource_manager)
        drawing.enable_physical_resource_checking(True)
        
        piercing = ManufacturingProcess(env, f'P_PIERCE_{i}', f'{p_name}-Piercing', [press_machines[i]], [], 
                                      {p_out.name:1}, {p_out.name:1}, [], 5, resource_manager=resource_manager)
        piercing.enable_physical_resource_checking(True)
        
        # piercing 프로세스의 출력을 해당 라인의 buffer1로 연결
        piercing.add_output_buffer_mapping(
            resource_id=p_out.name,
            buffer=buffers1[i],  # 해당 라인의 buffer1
            output_quantity=1,
            resource_name=f"{p_out.name}_to_buffer1_line{i+1}"
        )
        
        # Unit1 공정간 운송 프로세스들 생성 (자동화된 컨베이어)
        transport_blank_draw = TransportProcess(env, f'T_U1_L{i}_BD', f'Unit1-라인{i}-Blanking→Drawing운송', 
                                              [unit1_conveyors[i*2]], [], 
                                              {}, {}, [], 0, 2.0, 0, 0,
                                              from_location=f"BLANK_{i}", to_location=f"DRAW_{i}")
        transport_draw_pierce = TransportProcess(env, f'T_U1_L{i}_DP', f'Unit1-라인{i}-Drawing→Piercing운송', 
                                               [unit1_conveyors[i*2+1]], [], 
                                               {}, {}, [], 0, 2.0, 0, 0,
                                               from_location=f"DRAW_{i}", to_location=f"PIERCE_{i}")
        
        # 제조공정들만 연결된 공정 체인 생성 (운송은 자동 요청)
        press_lines.append(blanking >> drawing >> piercing)
    
    return press_lines


def create_unit2_processes(env, all_resources, resource_manager):
    """Unit2 도어쉘 조립 및 발포충진 공정들을 생성합니다.
    
    Args:
        env: SimPy 환경
        all_resources: 모든 자원이 포함된 딕셔너리
        resource_manager: 자원 관리자
        
    Returns:
        list: Unit2의 4개 라인 프로세스들
    """
    products = all_resources['products']
    machines = all_resources['machines']
    transports = all_resources['transports']
    buffers = all_resources['buffers']
    
    # 필요한 자원들 추출
    side_panel = products['semi_finished']['side_panel']
    back_panel = products['semi_finished']['back_panel']
    top_cover = products['semi_finished']['top_cover']
    top_support = products['semi_finished']['top_support']
    door_shell = products['semi_finished']['door_shell']
    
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
    
    # Unit2 라인들 생성 - 4개 부품을 모두 사용하여 1개 도어 조립
    unit2_lines = []
    
    for i in range(4):
        # Unit1 -> Buffer1 운송 프로세스
        transport_u1_b1 = TransportProcess(env, f'T_U1_B1_L{i}', f'Unit1→Buffer1-라인{i}-운송', 
                                          [agvs_u1_b1[i]], [], 
                                          {}, {}, [], 1.0, 3.0, 1.0, 0.5,
                                          from_location=f"PIERCE_{i}", to_location=f"BUFFER1_L{i}")
        
        # Buffer1 -> Assembly 운송 프로세스  
        transport_b1_assy = TransportProcess(env, f'T_B1_ASSY_L{i}', f'Buffer1→조립-라인{i}-운송', 
                                           [agvs_b1_assy[i]], [], 
                                           {}, {}, [], 1.0, 3.0, 1.0, 0.5,
                                           from_location=f"BUFFER1_L{i}", to_location=f"DOOR_ASSY_{i}")
        
        # 도어쉘 조립 공정 - 4개 부품(side_panel, back_panel, top_cover, top_support)을 모두 사용
        door_assembly = AssemblyProcess(env, f'P_DOOR_ASSY_{i}', f'도어쉘조립{i}', [assembly_robots[i]], [], 
                                      {side_panel.name:1, back_panel.name:1, top_cover.name:1, top_support.name:1}, 
                                      {door_shell.name:1}, [], 25, resource_manager=resource_manager)
        
        # 각 부품을 해당 Buffer1에서 가져오도록 매핑 설정
        door_assembly.add_input_buffer_mapping(side_panel.name, buffers1[0], 1)  # Buffer1-0에서 side_panel
        door_assembly.add_input_buffer_mapping(back_panel.name, buffers1[1], 1)   # Buffer1-1에서 back_panel  
        door_assembly.add_input_buffer_mapping(top_cover.name, buffers1[2], 1)    # Buffer1-2에서 top_cover
        door_assembly.add_input_buffer_mapping(top_support.name, buffers1[3], 1)  # Buffer1-3에서 top_support
        door_assembly.enable_physical_resource_checking(True)
        
        # door_assembly의 출력을 buffer2로 연결
        door_assembly.add_output_buffer_mapping(
            resource_id=door_shell.name,
            buffer=buffers2[i],  # 해당 라인의 buffer2
            output_quantity=1,
            resource_name=f"{door_shell.name}_to_buffer2_line{i+1}"
        )
        
        # Assembly -> Buffer2 운송 프로세스
        transport_assy_b2 = TransportProcess(env, f'T_ASSY_B2_L{i}', f'조립→Buffer2-라인{i}-운송', 
                                           [agvs_assy_b2[i]], [], 
                                           {}, {}, [], 1.0, 3.0, 1.0, 0.5,
                                           from_location=f"DOOR_ASSY_{i}", to_location=f"BUFFER2_L{i}")
        
        # Buffer2 -> Filling 운송 프로세스
        transport_b2_fill = TransportProcess(env, f'T_B2_FILL_L{i}', f'Buffer2→충진-라인{i}-운송', 
                                           [agvs_b2_fill[i]], [], 
                                           {}, {}, [], 1.0, 3.0, 1.0, 0.5,
                                           from_location=f"BUFFER2_L{i}", to_location=f"FOAM_{i}")
        
        foam_filling = ManufacturingProcess(env, f'P_FOAM_{i}', f'발포충진{i}', [filling_machines[i]], [], 
                                          {door_shell.name:1}, {door_shell.name:1}, [], 50, resource_manager=resource_manager)
        
        # 발포충진도 물리적 자원 체크 활성화 및 버퍼 매핑 설정
        foam_filling.add_input_buffer_mapping(door_shell.name, buffers2[i], 1).enable_physical_resource_checking(True)
        
        # foam_filling의 출력을 buffer3로 연결
        foam_filling.add_output_buffer_mapping(
            resource_id=door_shell.name,
            buffer=buffers3[i],  # 해당 라인의 buffer3
            output_quantity=1,
            resource_name=f"{door_shell.name}_to_buffer3_line{i+1}"
        )
        
        # Filling -> Buffer3 운송 프로세스
        transport_fill_b3 = TransportProcess(env, f'T_FILL_B3_L{i}', f'충진→Buffer3-라인{i}-운송', 
                                           [agvs_fill_b3[i]], [], 
                                           {}, {}, [], 1.0, 3.0, 1.0, 0.5,
                                           from_location=f"FOAM_{i}", to_location=f"BUFFER3_L{i}")
        
        # 제조공정들만 연결된 공정 체인 생성 (운송은 자동 요청)
        unit2_lines.append(door_assembly >> foam_filling)
    
    return unit2_lines


def create_unit3_processes(env, all_resources, resource_manager):
    """Unit3 최종 조립 라인들을 생성합니다.
    
    Args:
        env: SimPy 환경
        all_resources: 모든 자원이 포함된 딕셔너리
        resource_manager: 자원 관리자
        
    Returns:
        list: Unit3의 4개 최종 조립 라인 프로세스들
    """
    products = all_resources['products']
    machines = all_resources['machines']
    transports = all_resources['transports']
    buffers = all_resources['buffers']
    
    # 필요한 자원들 추출
    door_shell = products['semi_finished']['door_shell']
    main_body = products['semi_finished']['main_body']
    hinge = products['semi_finished']['hinge']
    functional_part = products['semi_finished']['functional_part']
    complete_refrigerator = products['finished_product']['complete_refrigerator']
    
    final_assembly_robots = machines['final_assembly_robots']
    inspection_machines = machines['inspection_machines']
    
    buffers3 = buffers['intermediate_buffers']['buffers3']
    agvs_b3_u3 = transports['inter_unit_agvs']['agvs_b3_u3']
    unit3_conveyors = transports['process_conveyors']['unit3_conveyors']
    
    # Unit3 최종 라인들 생성
    final_lines = []
    for i in range(4):
        # Buffer3 -> Unit3 운송 프로세스
        transport_b3_u3 = TransportProcess(env, f'T_B3_U3_L{i}', f'Buffer3→Unit3-라인{i}-운송', 
                                         [agvs_b3_u3[i]], [], 
                                         {}, {}, [], 1.0, 3.0, 1.0, 0.5,
                                         from_location=f"BUFFER3_L{i}", to_location=f"MAIN_ASSY_{i}")
        
        # 공정들 생성 (완전 자동화)
        main_assy = AssemblyProcess(env, f'P_MAIN_ASSY_{i}', f'본체조립{i}', [final_assembly_robots[i]], [], 
                                  {door_shell.name:1, main_body.name:1}, {complete_refrigerator.name:1}, [], 20, resource_manager=resource_manager)
        
        # main_assy의 물리적 자원 체크 활성화 - door_shell은 buffer3에서, main_body는 무한 공급으로 가정
        main_assy.add_input_buffer_mapping(door_shell.name, buffers3[i], 1).enable_physical_resource_checking(True)
        
        hinge_inst = ManufacturingProcess(env, f'P_HINGE_{i}', f'힌지결합{i}', [final_assembly_robots[i]], [], 
                                        {complete_refrigerator.name:1, hinge.name:1}, {complete_refrigerator.name:1}, [], 15, resource_manager=resource_manager)
        door_inst = ManufacturingProcess(env, f'P_DOOR_INST_{i}', f'도어결합{i}', [final_assembly_robots[i]], [], 
                                       {complete_refrigerator.name:1}, {complete_refrigerator.name:1}, [], 15, resource_manager=resource_manager)
        func_inst = ManufacturingProcess(env, f'P_FUNC_{i}', f'기능부품결합{i}', [final_assembly_robots[i]], [], 
                                       {complete_refrigerator.name:1, functional_part.name:1}, {complete_refrigerator.name:1}, [], 20, resource_manager=resource_manager)
        finishing = ManufacturingProcess(env, f'P_FINISH_{i}', f'최종마감{i}', [final_assembly_robots[i]], [], 
                                       {complete_refrigerator.name:1}, {complete_refrigerator.name:1}, [], 10, resource_manager=resource_manager)
        inspection = QualityControlProcess(env, f'P_INSPECT_{i}', f'품질검사{i}', [inspection_machines[i]], [], 
                                         {complete_refrigerator.name:1}, {complete_refrigerator.name:1}, [], 20)
        
        # Unit3 공정간 운송 프로세스들 생성 (자동화된 컨베이어)
        transport_main_hinge = TransportProcess(env, f'T_U3_L{i}_MH', f'Unit3-라인{i}-본체조립→힌지결합운송', 
                                              [unit3_conveyors[i*5]], [], 
                                              {}, {}, [], 0, 1.5, 0, 0,
                                              from_location=f"MAIN_ASSY_{i}", to_location=f"HINGE_{i}")
        transport_hinge_door = TransportProcess(env, f'T_U3_L{i}_HD', f'Unit3-라인{i}-힌지결합→도어결합운송', 
                                              [unit3_conveyors[i*5+1]], [], 
                                              {}, {}, [], 0, 1.5, 0, 0,
                                              from_location=f"HINGE_{i}", to_location=f"DOOR_INST_{i}")
        transport_door_func = TransportProcess(env, f'T_U3_L{i}_DF', f'Unit3-라인{i}-도어결합→기능부품결합운송', 
                                             [unit3_conveyors[i*5+2]], [], 
                                             {}, {}, [], 0, 1.5, 0, 0,
                                             from_location=f"DOOR_INST_{i}", to_location=f"FUNC_{i}")
        transport_func_finish = TransportProcess(env, f'T_U3_L{i}_FF', f'Unit3-라인{i}-기능부품결합→최종마감운송', 
                                               [unit3_conveyors[i*5+3]], [], 
                                               {}, {}, [], 0, 1.5, 0, 0,
                                               from_location=f"FUNC_{i}", to_location=f"FINISH_{i}")
        transport_finish_inspect = TransportProcess(env, f'T_U3_L{i}_FI', f'Unit3-라인{i}-최종마감→품질검사운송', 
                                                  [unit3_conveyors[i*5+4]], [], 
                                                  {}, {}, [], 0, 1.5, 0, 0,
                                                  from_location=f"FINISH_{i}", to_location=f"INSPECT_{i}")
        
        # 제조공정들만 연결된 공정 체인 생성 (운송은 자동 요청)
        final_lines.append(main_assy >> hinge_inst >> door_inst >> func_inst >> finishing >> inspection)
    
    return final_lines


def create_transport_processes(env, all_resources, resource_manager):
    """ResourceManager에 등록할 운송 프로세스들을 생성합니다.
    
    Args:
        env: SimPy 환경
        all_resources: 모든 자원이 포함된 딕셔너리
        resource_manager: 자원 관리자
        
    Returns:
        dict: 등록된 운송 프로세스 정보
    """
    transports = all_resources['transports']
    
    # 필요한 운송수단들 추출
    unit1_conveyors = transports['process_conveyors']['unit1_conveyors']
    unit3_conveyors = transports['process_conveyors']['unit3_conveyors']
    
    agvs_u1_b1 = transports['inter_unit_agvs']['agvs_u1_b1']
    agvs_b1_assy = transports['inter_unit_agvs']['agvs_b1_assy']
    agvs_assy_b2 = transports['inter_unit_agvs']['agvs_assy_b2']
    agvs_b2_fill = transports['inter_unit_agvs']['agvs_b2_fill']
    agvs_fill_b3 = transports['inter_unit_agvs']['agvs_fill_b3']
    agvs_b3_u3 = transports['inter_unit_agvs']['agvs_b3_u3']
    
    print(f"\n=== TransportProcess 등록 시작 ===")
    transport_count = 0
    
    # Unit1에서 Unit3까지 모든 운송 프로세스들 등록
    for i in range(4):
        # Unit1 내부 컨베이어 운송들
        transport_blank_draw = TransportProcess(env, f'T_U1_L{i}_BD_RM', f'Unit1-라인{i}-Blanking→Drawing-RM운송', 
                                              [unit1_conveyors[i*2]], [], 
                                              {}, {}, [], 0, 2.0, 0, 0,
                                              from_location=f"BLANK_{i}", to_location=f"DRAW_{i}")
        resource_manager.register_transport_process(f"transport_blank_draw_l{i}", transport_blank_draw)
        transport_count += 1
        
        transport_draw_pierce = TransportProcess(env, f'T_U1_L{i}_DP_RM', f'Unit1-라인{i}-Drawing→Piercing-RM운송', 
                                               [unit1_conveyors[i*2+1]], [], 
                                               {}, {}, [], 0, 2.0, 0, 0,
                                               from_location=f"DRAW_{i}", to_location=f"PIERCE_{i}")
        resource_manager.register_transport_process(f"transport_draw_pierce_l{i}", transport_draw_pierce)
        transport_count += 1
        
        # Unit1→Buffer1 AGV 운송
        transport_u1_b1 = TransportProcess(env, f'T_U1_B1_L{i}_RM', f'Unit1→Buffer1-라인{i}-RM운송', 
                                          [agvs_u1_b1[i]], [], {}, {}, [], 1.0, 3.0, 1.0, 0.5,
                                          from_location=f"PIERCE_{i}", to_location=f"BUFFER1_L{i}")
        resource_manager.register_transport_process(f"transport_u1_b1_l{i}", transport_u1_b1)
        transport_count += 1
        
        # Buffer1→Assembly AGV 운송
        transport_b1_assy = TransportProcess(env, f'T_B1_ASSY_L{i}_RM', f'Buffer1→조립-라인{i}-RM운송', 
                                           [agvs_b1_assy[i]], [], {}, {}, [], 1.0, 3.0, 1.0, 0.5,
                                           from_location=f"BUFFER1_L{i}", to_location=f"DOOR_ASSY_{i}")
        resource_manager.register_transport_process(f"transport_b1_assy_l{i}", transport_b1_assy)
        transport_count += 1
        
        # Assembly→Buffer2 AGV 운송
        transport_assy_b2 = TransportProcess(env, f'T_ASSY_B2_L{i}_RM', f'조립→Buffer2-라인{i}-RM운송', 
                                           [agvs_assy_b2[i]], [], {}, {}, [], 1.0, 3.0, 1.0, 0.5,
                                           from_location=f"DOOR_ASSY_{i}", to_location=f"BUFFER2_L{i}")
        resource_manager.register_transport_process(f"transport_assy_b2_l{i}", transport_assy_b2)
        transport_count += 1
        
        # Buffer2→Filling AGV 운송
        transport_b2_fill = TransportProcess(env, f'T_B2_FILL_L{i}_RM', f'Buffer2→충진-라인{i}-RM운송', 
                                           [agvs_b2_fill[i]], [], {}, {}, [], 1.0, 3.0, 1.0, 0.5,
                                           from_location=f"BUFFER2_L{i}", to_location=f"FOAM_{i}")
        resource_manager.register_transport_process(f"transport_b2_fill_l{i}", transport_b2_fill)
        transport_count += 1
        
        # Filling→Buffer3 AGV 운송
        transport_fill_b3 = TransportProcess(env, f'T_FILL_B3_L{i}_RM', f'충진→Buffer3-라인{i}-RM운송', 
                                           [agvs_fill_b3[i]], [], {}, {}, [], 1.0, 3.0, 1.0, 0.5,
                                           from_location=f"FOAM_{i}", to_location=f"BUFFER3_L{i}")
        resource_manager.register_transport_process(f"transport_fill_b3_l{i}", transport_fill_b3)
        transport_count += 1
        
        # Buffer3→Unit3 AGV 운송
        transport_b3_u3 = TransportProcess(env, f'T_B3_U3_L{i}_RM', f'Buffer3→Unit3-라인{i}-RM운송', 
                                         [agvs_b3_u3[i]], [], {}, {}, [], 1.0, 3.0, 1.0, 0.5,
                                         from_location=f"BUFFER3_L{i}", to_location=f"MAIN_ASSY_{i}")
        resource_manager.register_transport_process(f"transport_b3_u3_l{i}", transport_b3_u3)
        transport_count += 1
        
        # Unit3 내부 컨베이어 운송들
        transport_main_hinge = TransportProcess(env, f'T_U3_L{i}_MH_RM', f'Unit3-라인{i}-본체조립→힌지결합-RM운송', 
                                              [unit3_conveyors[i*5]], [], 
                                              {}, {}, [], 0, 1.5, 0, 0,
                                              from_location=f"MAIN_ASSY_{i}", to_location=f"HINGE_{i}")
        resource_manager.register_transport_process(f"transport_main_hinge_l{i}", transport_main_hinge)
        transport_count += 1
        
        transport_hinge_door = TransportProcess(env, f'T_U3_L{i}_HD_RM', f'Unit3-라인{i}-힌지결합→도어결합-RM운송', 
                                              [unit3_conveyors[i*5+1]], [], 
                                              {}, {}, [], 0, 1.5, 0, 0,
                                              from_location=f"HINGE_{i}", to_location=f"DOOR_INST_{i}")
        resource_manager.register_transport_process(f"transport_hinge_door_l{i}", transport_hinge_door)
        transport_count += 1
        
        transport_door_func = TransportProcess(env, f'T_U3_L{i}_DF_RM', f'Unit3-라인{i}-도어결합→기능부품결합-RM운송', 
                                             [unit3_conveyors[i*5+2]], [], 
                                             {}, {}, [], 0, 1.5, 0, 0,
                                             from_location=f"DOOR_INST_{i}", to_location=f"FUNC_{i}")
        resource_manager.register_transport_process(f"transport_door_func_l{i}", transport_door_func)
        transport_count += 1
        
        transport_func_finish = TransportProcess(env, f'T_U3_L{i}_FF_RM', f'Unit3-라인{i}-기능부품결합→최종마감-RM운송', 
                                               [unit3_conveyors[i*5+3]], [], 
                                               {}, {}, [], 0, 1.5, 0, 0,
                                               from_location=f"FUNC_{i}", to_location=f"FINISH_{i}")
        resource_manager.register_transport_process(f"transport_func_finish_l{i}", transport_func_finish)
        transport_count += 1
        
        transport_finish_inspect = TransportProcess(env, f'T_U3_L{i}_FI_RM', f'Unit3-라인{i}-최종마감→품질검사-RM운송', 
                                                  [unit3_conveyors[i*5+4]], [], 
                                                  {}, {}, [], 0, 1.5, 0, 0,
                                                  from_location=f"FINISH_{i}", to_location=f"INSPECT_{i}")
        resource_manager.register_transport_process(f"transport_finish_inspect_l{i}", transport_finish_inspect)
        transport_count += 1
    
    print(f"운송 시스템 구성 완료:")
    print(f"   - ResourceManager 등록된 TransportProcess: {transport_count}개")
    
    return {
        'transport_count': transport_count,
        'status': 'completed'
    }


def create_complete_workflow(press_lines, unit2_lines, final_lines):
    """Unit1, Unit2, Unit3의 프로세스 라인들로 완전한 워크플로우를 생성합니다.
    
    Args:
        press_lines: Unit1 프레스 라인들
        unit2_lines: Unit2 도어쉘 조립/충진 라인들  
        final_lines: Unit3 최종 조립 라인들
        
    Returns:
        MultiProcessGroup: 완전한 제조 워크플로우
    """
    # 각 Unit별 워크플로우 구성
    unit1_workflow = MultiProcessGroup(press_lines)
    unit2_workflow = MultiProcessGroup(unit2_lines)
    unit3_workflow = MultiProcessGroup(final_lines)

    # Unit1, Unit2, Unit3을 동시에 작동하도록 병렬 워크플로우 구성
    complete_workflow = MultiProcessGroup([unit1_workflow, unit2_workflow, unit3_workflow])
    
    return complete_workflow