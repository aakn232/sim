# -*- coding: utf-8 -*-
"""
파이프라인 시나리오용 Process 정의 모듈

기존 Unit 기반 병렬 실행을 개별 공정 기반 순차 파이프라인으로 변환합니다.
4개 라인 각각에 대해 독립적인 파이프라인을 구성하여 연속적인 주문 처리를 지원합니다.
"""

import os
import sys

# 프로젝트 루트를 파이썬 모듈 검색 경로에 추가
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from src.Resource.product import Product

# 기존 scenario_processes의 함수들 재사용
from scenario.scenario_processes import (
    create_material_supply_system,
    create_unit1_processes,
    create_unit2_processes, 
    create_unit3_processes,
    create_transport_processes
)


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
    line_names = ['SidePanel', 'BackSheet', 'TopCover', 'TopSupport']
    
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
        order = Product(f'{line_name}_ORDER_{order_count}', f'{line_name}파이프라인주문{order_count}')
        
        print(f"[시간 {env.now:.1f}] [라인 {line_id}] {line_name} 주문{order_count} 파이프라인 진입")
        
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
    material_supply_components = create_material_supply_system(env, all_resources)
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