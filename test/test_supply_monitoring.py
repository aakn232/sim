"""
MaterialSupplyManager의 start_supply_monitoring 함수 테스트

이 테스트는 자재 보충 모니터링 시스템이 정상적으로 작동하는지 확인합니다.
"""

import sys
import os
import simpy
from unittest.mock import Mock, MagicMock

# 프로젝트 루트를 Python 경로에 추가
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from src.Processes.supply import MaterialSupplyManager
from src.Resource.product import Product
from src.core.resource_manager import ResourceManager


def test_start_supply_monitoring():
    """start_supply_monitoring 함수의 기본 동작을 테스트합니다."""
    
    print("=== MaterialSupplyManager start_supply_monitoring 테스트 시작 ===")
    
    # SimPy 환경 생성
    env = simpy.Environment()
    
    # Mock ResourceManager 생성
    mock_resource_manager = Mock(spec=ResourceManager)
    mock_resource_manager.transports = {}  # transports 딕셔너리 추가
    mock_resource_manager.products = {}    # products 딕셔너리 추가
    
    # Mock Product 템플릿 생성
    mock_product_template = Product(
        resource_name="test_product",
        resource_type="material"
    )
    mock_resource_manager.get_product_template.return_value = mock_product_template
    
    # Mock target buffer 생성 (SimPy Store)
    target_buffer = simpy.Store(env, capacity=100)
    
    # MaterialSupplyManager 인스턴스 생성
    supply_manager = MaterialSupplyManager(
        env=env,
        resource_name="test_supply_manager",
        target_buffer=target_buffer,
        supply_time=1.0,
        transport_time=2.0,
        initial_inventory_count=10,
        resource_manager=mock_resource_manager
    )
    
    # 설정 구성
    supply_manager.configure(
        min_threshold=5,
        warn_quantity=3,
        supply_quantity=20
    )
    
    print(f"초기 설정 완료:")
    print(f"  - 최소 임계값: {supply_manager.config.min_threshold}")
    print(f"  - 경고 수량: {supply_manager.config.warn_quantity}")
    print(f"  - 공급 수량: {supply_manager.config.supply_quantity}")
    
    # 초기 재고 설정
    print("\n초기 재고 설정 중...")
    env.process(supply_manager.initial_inventory("test_product", 10))
    env.run(until=2.0)  # 초기 재고 설정 완료까지 대기
    
    print(f"초기 재고 설정 완료 - 내부 버퍼 상태: {supply_manager.get_internal_buffer_status()}")
    
    # 자재 보충 모니터링 시작
    print("\n자재 보충 모니터링 시작...")
    supply_manager.start_supply_monitoring(
        product_name="test_product",
        supply_quantity=15
    )
    
    # 모니터링 상태 확인
    monitoring_status = supply_manager.get_monitoring_status()
    print(f"모니터링 상태: {monitoring_status}")
    
    # target buffer에 자재 소비 시뮬레이션 (임계값 이하로 만들기)
    print("\ntarget buffer에서 자재 소비 시뮬레이션...")
    
    def consume_materials():
        """자재를 소비하여 임계값 이하로 만드는 프로세스"""
        yield env.timeout(1.0)  # 1초 대기
        
        # target buffer에 자재 추가 (소비를 시뮬레이션하기 위해)
        for i in range(3):  # 3개 자재 소비
            if len(target_buffer.items) > 0:
                yield target_buffer.get()
                print(f"자재 소비: {i+1}개 (현재 수량: {len(target_buffer.items)})")
        
        # 임계값 이하로 만들기 위해 더 소비
        while len(target_buffer.items) > supply_manager.config.min_threshold:
            if len(target_buffer.items) > 0:
                yield target_buffer.get()
                print(f"자재 추가 소비: 현재 수량 {len(target_buffer.items)}")
        
        print(f"임계값 도달! 현재 수량: {len(target_buffer.items)}, 임계값: {supply_manager.config.min_threshold}")
        
        # 임계값 이벤트 트리거
        if supply_manager._threshold_event:
            supply_manager._threshold_event.succeed()
            print("임계값 이벤트 트리거됨")
    
    # 자재 소비 프로세스 시작
    env.process(consume_materials())
    
    # 시뮬레이션 실행
    print("\n시뮬레이션 실행 중...")
    try:
        env.run(until=20.0)  # 20초 동안 실행
        print("시뮬레이션 완료")
    except Exception as e:
        print(f"시뮬레이션 중 오류 발생: {e}")
    
    # 최종 상태 확인
    print("\n=== 최종 상태 확인 ===")
    print(f"내부 버퍼 상태: {supply_manager.get_internal_buffer_status()}")
    print(f"target buffer 상태: {len(target_buffer.items)}개")
    print(f"모니터링 상태: {supply_manager.get_monitoring_status()}")
    print(f"총 공급 횟수: {supply_manager.supply_count}")
    print(f"총 공급 수량: {supply_manager.total_supplies}")
    
    # 모니터링 중지
    supply_manager.stop_supply_monitoring()
    print("모니터링 중지 완료")
    
    print("=== 테스트 완료 ===")


def test_supply_monitoring_with_auto_transport():
    """자동 생성된 TransportProcess를 사용한 자재 보충 모니터링 테스트"""
    
    print("\n=== 자동 TransportProcess를 사용한 자재 보충 모니터링 테스트 ===")
    
    # SimPy 환경 생성
    env = simpy.Environment()
    
    # Mock ResourceManager 생성
    mock_resource_manager = Mock(spec=ResourceManager)
    mock_resource_manager.transports = {}  # transports 딕셔너리 추가
    mock_resource_manager.products = {}    # products 딕셔너리 추가
    
    # Mock Product 템플릿 생성
    mock_product_template = Product(
        resource_name="test_product",
        resource_type="material"
    )
    mock_resource_manager.get_product_template.return_value = mock_product_template
    
    # Mock target buffer 생성
    target_buffer = simpy.Store(env, capacity=100)
    
    # MaterialSupplyManager 인스턴스 생성
    supply_manager = MaterialSupplyManager(
        env=env,
        resource_name="test_supply_manager_auto",
        target_buffer=target_buffer,
        supply_time=1.0,
        transport_time=3.0,
        initial_inventory_count=5,
        resource_manager=mock_resource_manager
    )
    
    # 설정 구성
    supply_manager.configure(
        min_threshold=3,
        warn_quantity=2,
        supply_quantity=10
    )
    
    # 자동 TransportProcess 생성
    print("자동 TransportProcess 생성 중...")
    transport_process = supply_manager.create_auto_transport_process(
        transport_type="agv",
        supply_quantity=10,
        transport_speed=1.5
    )
    
    print(f"자동 TransportProcess 생성 완료: {transport_process.process_name}")
    
    # 초기 재고 설정
    print("초기 재고 설정 중...")
    env.process(supply_manager.initial_inventory("test_product", 5))
    env.run(until=2.0)
    
    # 자재 보충 모니터링 시작
    print("자재 보충 모니터링 시작...")
    supply_manager.start_supply_monitoring(
        product_name="test_product",
        supply_quantity=10
    )
    
    # 자재 소비 시뮬레이션
    def consume_materials():
        yield env.timeout(1.0)
        
        # target buffer에 자재 추가
        for i in range(5):
            if len(target_buffer.items) > 0:
                yield target_buffer.get()
                print(f"자재 소비: {i+1}개 (현재 수량: {len(target_buffer.items)})")
        
        # 임계값 이하로 만들기
        while len(target_buffer.items) > supply_manager.config.min_threshold:
            if len(target_buffer.items) > 0:
                yield target_buffer.get()
                print(f"자재 추가 소비: 현재 수량 {len(target_buffer.items)}")
        
        print(f"임계값 도달! 현재 수량: {len(target_buffer.items)}")
        
        # 임계값 이벤트 트리거
        if supply_manager._threshold_event:
            supply_manager._threshold_event.succeed()
            print("임계값 이벤트 트리거됨")
    
    env.process(consume_materials())
    
    # 시뮬레이션 실행
    print("시뮬레이션 실행 중...")
    try:
        env.run(until=30.0)
        print("시뮬레이션 완료")
    except Exception as e:
        print(f"시뮬레이션 중 오류 발생: {e}")
    
    # 최종 상태 확인
    print("\n=== 최종 상태 확인 ===")
    print(f"내부 버퍼 상태: {supply_manager.get_internal_buffer_status()}")
    print(f"target buffer 상태: {len(target_buffer.items)}개")
    print(f"총 공급 횟수: {supply_manager.supply_count}")
    print(f"총 공급 수량: {supply_manager.total_supplies}")
    
    supply_manager.stop_supply_monitoring()
    print("=== 자동 TransportProcess 테스트 완료 ===")


if __name__ == "__main__":
    # 기본 테스트 실행
    test_start_supply_monitoring()
    
    # 자동 TransportProcess 테스트 실행
    test_supply_monitoring_with_auto_transport()
