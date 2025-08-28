# -*- coding: utf-8 -*-
"""
냉장고 제조공정 시뮬레이션 시나리오 (Full-featured)

이 시나리오는 제공된 PPT를 기반으로 냉장고 제조공정의 완전한 시뮬레이션을 구현합니다:
1. Unit 1, 2, 3에 따른 공정 단계 정의
2. 다양한 리소스(기계, 작업자, 운송수단, 버퍼) 정의
3. 병렬 공정 (4개의 프레스 라인, 4개의 최종 조립 라인)
4. ResourceManager를 통한 자동화된 운송 시스템
5. src 폴더의 시뮬레이션 프레임워크 전체 기능 활용
"""

import os
import sys
from datetime import datetime

# 프로젝트 루트를 파이썬 모듈 검색 경로에 추가
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

# 간단한 로깅 프레임워크 가져오기
from src.utils.log_util import LogContext, log_execution, quick_log

import simpy
from src.core.simulation_engine import SimulationEngine
from src.core.resource_manager import AdvancedResourceManager
from src.core.report_manager import ReportManager
from src.Processes.material_supply_manager import MaterialSupplyManager, SupplyRoute, SupplyStrategy
from src.Resource.machine import Machine
from src.Resource.transport import Transport
from src.Resource.buffer import Buffer
from src.Resource.product import Product
from src.Resource.resource_base import Resource, ResourceType
from src.Processes.manufacturing_process import ManufacturingProcess
from src.Processes.assembly_process import AssemblyProcess
from src.Processes.quality_control_process import QualityControlProcess
from src.Processes.transport_process import TransportProcess
from src.Flow.multi_group_flow import MultiProcessGroup
from src.Flow.process_chain import ProcessChain

from scenario_resources_old import create_all_resources
from scenario_processes_old import (
    create_material_supply_system,
    create_unit1_processes,
    create_unit2_processes, 
    create_unit3_processes,
    create_transport_processes,
    create_complete_workflow
)

def create_refrigerator_scenario():
    """냉장고 제조공정 시나리오의 모든 자원과 프로세스를 생성합니다."""
    
    env = simpy.Environment()
    engine = SimulationEngine(env)
    resource_manager = AdvancedResourceManager(env)
    
    # --- 1. 자원(Resource) 등록 ---
    resource_manager.register_resource("transport", capacity=10, resource_type=ResourceType.TRANSPORT)

    # --- 2. 모든 Resource 생성 (scenario_resources 모듈에서 import) ---
    all_resources = create_all_resources(env)
    
    # Resource 추출 (출력 표시용으로만 유지)
    transports = all_resources['transports']
    buffers = all_resources['buffers']
    
    # 출력 표시용 변수들
    pallet_buffers = buffers['pallet_buffers']['list']
    warehouse_agvs = transports['warehouse_agvs']['list']
    pallet_to_unit1_conveyors = transports['pallet_conveyors']['list']
    agvs_u1_b1 = transports['inter_unit_agvs']['agvs_u1_b1']
    agvs_b1_assy = transports['inter_unit_agvs']['agvs_b1_assy']
    agvs_assy_b2 = transports['inter_unit_agvs']['agvs_assy_b2']
    agvs_b2_fill = transports['inter_unit_agvs']['agvs_b2_fill']
    agvs_fill_b3 = transports['inter_unit_agvs']['agvs_fill_b3']
    agvs_b3_u3 = transports['inter_unit_agvs']['agvs_b3_u3']
    unit1_conveyors = transports['process_conveyors']['unit1_conveyors']
    unit3_conveyors = transports['process_conveyors']['unit3_conveyors']

    # --- 4. 프로세스(Process) 정의 ---
    
    # === MaterialSupplyManager 기반 자재 보충 시스템 생성 ===
    material_supply_components = create_material_supply_system(env, all_resources)
    material_supply_manager = material_supply_components['material_supply_manager']
    
    # === Unit 1: Pressing Processes 생성 ===
    press_lines = create_unit1_processes(env, all_resources, resource_manager)

    # === Unit 2: Door Shell Assembly and Filling 생성 ===
    unit2_lines = create_unit2_processes(env, all_resources, resource_manager)

    # === Unit 3: Final Assembly Lines 생성 ===
    final_lines = create_unit3_processes(env, all_resources, resource_manager)
        
    # === TransportProcess들을 ResourceManager에 등록 ===
    transport_result = create_transport_processes(env, all_resources, resource_manager)
    transport_count = transport_result['transport_count']
    
    print(f"운송 시스템 구성 완료:")
    print(f"   - Unit1 컨베이어: {len(unit1_conveyors)}대 (자동화)")
    print(f"   - Unit1→Buffer1 AGV: {len(agvs_u1_b1)}대") 
    print(f"   - Buffer1→조립 AGV: {len(agvs_b1_assy)}대")
    print(f"   - 조립→Buffer2 AGV: {len(agvs_assy_b2)}대")
    print(f"   - Buffer2→충진 AGV: {len(agvs_b2_fill)}대")
    print(f"   - 충진→Buffer3 AGV: {len(agvs_fill_b3)}대")
    print(f"   - Buffer3→Unit3 AGV: {len(agvs_b3_u3)}대")
    print(f"   - Unit3 컨베이어: {len(unit3_conveyors)}대 (자동화)")
    print(f"   - 자재창고→팰릿버퍼 보충 AGV: {len(warehouse_agvs)}대")
    print(f"   - 팰릿버퍼→Unit1 컨베이어: {len(pallet_to_unit1_conveyors)}대 (자동화)")
    print(f"   - 완전 자동화 공정: 모든 제조 및 운송 작업이 기계에 의해 수행됨")
    print(f"   - from/to 기반 자동 운송 시스템 활성화")
    print(f"   - ResourceManager 등록된 TransportProcess: {transport_count}개")
    
    # --- 5. 워크플로우(Workflow) 구성 ---
    complete_workflow = create_complete_workflow(press_lines, unit2_lines, final_lines)
    
    # --- 6. 자동 생산 시작 설정 ---
    # 단순히 워크플로우를 프로세스에 등록 (제품 1개로 시작)
    initial_product = Product('AUTO_ORDER_1', '자동생산주문')
    # TODO(human): SimulationEngine의 add_process를 사용하여 프로세스 등록 개선
    env.process(complete_workflow.execute(initial_product))

    return {
        'env': env,
        'engine': engine,
        'workflow': complete_workflow,
        'pallet_buffers': pallet_buffers,
        'material_supply_manager': material_supply_manager,
        'report_manager': material_supply_manager.report_manager,
        'supply_statistics': material_supply_manager.get_supply_statistics()
    }

@log_execution("scenario")
def main():
    """메인 실행 함수 - 간단한 로깅 적용"""
    print("### 냉장고 제조공정 시뮬레이션 초기화 ###")
    scenario_data = create_refrigerator_scenario()
    env = scenario_data['env']
    engine = scenario_data['engine']
    workflow = scenario_data['workflow']
    pallet_buffers = scenario_data['pallet_buffers']
 
    print("\n### 시뮬레이션 자동 실행 ###")
    print("시뮬레이션이 자동으로 시작됩니다...")
    
    # 자동 생산이 설정되어 있으므로 바로 시뮬레이션 실행
    engine.run(until=1000)
    
    print("\n### 시뮬레이션 완료 ###")
    print("모든 로그가 자동으로 MD 파일로 저장되었습니다.")

if __name__ == "__main__":
    main()
