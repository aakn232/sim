# -*- coding: utf-8 -*-
"""
물리적 자원 도착 조건 테스트 시나리오

이 시나리오는 새로 구현된 물리적 자원 도착 조건 기능을 테스트합니다:
1. 프로세스가 input 자원을 버퍼에서 실제로 가져와야 실행됨
2. 자원이 부족하면 대기
3. 자원이 공급되면 자동으로 재개
"""

import os
import sys
from datetime import datetime

# 프로젝트 루트를 파이썬 모듈 검색 경로에 추가
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

import simpy
from src.core.simulation_engine import SimulationEngine
from src.Resource.machine import Machine
from src.Resource.worker import Worker
from src.Resource.buffer import Buffer
from src.Resource.product import Product
from src.Resource.resource_base import Resource, ResourceType, ResourceRequirement
from src.Processes.manufacturing_process import ManufacturingProcess
from src.utils.log_util import LogContext, log_execution

def create_test_scenario():
    """물리적 자원 도착 조건 테스트 시나리오를 생성합니다."""
    
    print("=== 물리적 자원 도착 조건 테스트 시나리오 시작 ===")
    
    env = simpy.Environment()
    engine = SimulationEngine(env)
    
    # --- 1. 기본 자원 생성 ---
    machine1 = Machine(env, 'TEST_MACHINE', '테스트기계', capacity=1, processing_time=2.0)
    worker1 = Worker(env, 'TEST_WORKER', '테스트작업자', work_speed=1.0)
    
    # --- 2. 버퍼 생성 (자재창고 역할) ---
    steel_buffer = Buffer(env, 'STEEL_BUFFER', '철강버퍼', 'raw_material', capacity=50)
    plastic_buffer = Buffer(env, 'PLASTIC_BUFFER', '플라스틱버퍼', 'raw_material', capacity=50)
    
    # --- 3. 제조 공정 생성 (물리적 자원 체크 활성화) ---
    resource_requirements = [
        ResourceRequirement(ResourceType.MACHINE, "테스트기계", 1.0, "대", True),
        ResourceRequirement(ResourceType.WORKER, "테스트작업자", 1.0, "명", True),
        ResourceRequirement(ResourceType.RAW_MATERIAL, "원자재", 1.0, "kg", True)
    ]
    
    manufacturing_process = ManufacturingProcess(
        env=env,
        process_id='TEST_MANUFACTURING',
        process_name='테스트제조공정',
        machines=[machine1],
        workers=[worker1],
        input_resources={"철강": 2.0, "플라스틱": 1.0},  # 딕셔너리 방식으로 입력 자원 정의
        output_resources={"제품": 1.0},
        resource_requirements=resource_requirements,
        processing_time=3.0,
        products_per_cycle=1
    )
    
    # --- 4. 물리적 자원 매핑 설정 (핵심 기능) ---
    manufacturing_process.add_input_buffer_mapping("input_철강", steel_buffer, 2, "철강자재")
    manufacturing_process.add_input_buffer_mapping("input_플라스틱", plastic_buffer, 1, "플라스틱자재")
    manufacturing_process.enable_physical_resource_checking(True)
    
    # --- 5. 시뮬레이션 프로세스 정의 ---
    
    def supply_materials_delayed():
        """자재를 지연 공급하는 프로세스"""
        print(f"\\n[시간 {env.now:.1f}] === 자재 공급 시작 ===")
        
        # 첫 번째 공급: 철강만 2개 공급 (플라스틱은 아직 없음)
        steel_items = [Product(f'STEEL_{i}', 'Steel', '철강') for i in range(2)]
        for item in steel_items:
            yield from steel_buffer.put(item)
        print(f"[시간 {env.now:.1f}] 철강 2개 공급 완료")
        
        # 5초 후 플라스틱 1개 공급 (이때 제조 공정이 시작될 수 있음)
        yield env.timeout(5.0)
        plastic_items = [Product('PLASTIC_1', 'Plastic', '플라스틱')]
        for item in plastic_items:
            yield from plastic_buffer.put(item)
        print(f"[시간 {env.now:.1f}] 플라스틱 1개 공급 완료 - 이제 제조 공정 시작 가능!")
        
        # 추가 공급: 10초 후 더 많은 자재 공급
        yield env.timeout(10.0)
        additional_steel = [Product(f'STEEL_EXTRA_{i}', 'Steel', '철강') for i in range(3)]
        additional_plastic = [Product(f'PLASTIC_EXTRA_{i}', 'Plastic', '플라스틱') for i in range(2)]
        
        for item in additional_steel:
            yield from steel_buffer.put(item)
        for item in additional_plastic:
            yield from plastic_buffer.put(item)
        print(f"[시간 {env.now:.1f}] 추가 자재 공급 완료 (철강 3개, 플라스틱 2개)")
    
    def run_manufacturing():
        """제조 공정을 실행하는 프로세스"""
        print(f"\\n[시간 {env.now:.1f}] === 제조 공정 실행 시도 ===")
        
        # 첫 번째 제조 시도 (자재 부족으로 대기할 것임)
        print(f"[시간 {env.now:.1f}] 첫 번째 제조 시도...")
        result1 = yield from manufacturing_process.execute("테스트제품1")
        print(f"[시간 {env.now:.1f}] 첫 번째 제조 완료: {result1}")
        
        # 잠시 대기 후 두 번째 제조 시도
        yield env.timeout(2.0)
        print(f"[시간 {env.now:.1f}] 두 번째 제조 시도...")
        result2 = yield from manufacturing_process.execute("테스트제품2")
        print(f"[시간 {env.now:.1f}] 두 번째 제조 완료: {result2}")
    
    def monitor_buffers():
        """버퍼 상태를 주기적으로 모니터링하는 프로세스"""
        while True:
            steel_count = len(steel_buffer.store.items)
            plastic_count = len(plastic_buffer.store.items)
            print(f"[시간 {env.now:.1f}] 버퍼 상태 - 철강: {steel_count}개, 플라스틱: {plastic_count}개")
            
            # 물리적 자원 가용성 체크
            availability = manufacturing_process.check_physical_resources_availability()
            for info in availability:
                status = "✓" if info['is_available'] else "✗"
                print(f"  {status} {info['resource_name']}: {info['current_quantity']}/{info['required_quantity']} "
                      f"(부족: {info['shortage']}개)")
            
            yield env.timeout(2.0)  # 2초마다 모니터링
    
    # --- 6. 프로세스 등록 및 실행 ---
    env.process(supply_materials_delayed())
    env.process(run_manufacturing())
    env.process(monitor_buffers())
    
    return env, engine

def run_test():
    """테스트 실행"""
    
    # 로그 컨텍스트 설정
    with LogContext("물리적자원테스트") as log_ctx:
        print("물리적 자원 도착 조건 테스트 시작")
        
        # 시나리오 생성 및 실행
        env, engine = create_test_scenario()
        
        # 시뮬레이션 실행 (30초간)
        print("\\n=== 시뮬레이션 실행 (30초간) ===")
        env.run(until=30)
        
        print("\\n=== 테스트 완료 ===")
        print("예상 결과:")
        print("1. 처음에는 플라스틱이 없어서 제조 공정이 대기")
        print("2. 5초 후 플라스틱이 공급되면 첫 번째 제조 시작")
        print("3. 15초 후 추가 자재로 두 번째 제조 가능")
        
        # 로그는 자동으로 저장됨
        print(f"\\n로그가 자동으로 저장되었습니다.")

if __name__ == "__main__":
    run_test()
