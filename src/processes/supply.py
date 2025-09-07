"""
MaterialSupplyManager: 자재 보충 시스템을 위한 프레임워크 컴포넌트

이 모듈은 제조 시뮬레이션에서 자재 보충을 자동화하고 관리하는 기능을 제공합니다.
resource_manager와 통합하여 product 기반 자재 생성 및 transport 할당을 처리합니다.
simpy.store 기반으로 내부 버퍼를 구현하고 event 기반 자재 보충을 지원합니다.
"""

import simpy
from typing import Dict, List, Optional, Callable, Any, Generator
from dataclasses import dataclass
from enum import Enum

from src.Resource.product import Product
from src.core.resource_manager import AdvancedResourceManager


class SupplyStrategy(Enum):
    """자재 보충 전략"""
    IMMEDIATE = "immediate"      # 즉시 보충
    SCHEDULED = "scheduled"      # 스케줄 기반 보충
    THRESHOLD_BASED = "threshold"  # 임계값 기반 보충


@dataclass
class SupplyConfig:
    """자재 공급 설정"""
    min_threshold: int
    warn_quantity: int
    supply_time: float  # transport의 적재시간 + 하역시간 + 이송시간 + 쿨다운시간


class MaterialSupply:
    """
    자재 보충을 관리하는 프레임워크 컴포넌트
    
    resource_manager와 통합하여 product 기반 자재 생성 및 transport 할당을 처리합니다.
    simpy.store 기반으로 내부 버퍼를 구현하고 event 기반 자재 보충을 지원합니다.
    """
    
    def __init__(self, env: simpy.Environment, resource_name: str, 
                 target_buffer_id: str, supply_time: float, 
                 initial_inventory_count: int,
                 resource_manager: AdvancedResourceManager):
        """
        MaterialSupplyManager 초기화
        
        Args:
            env: SimPy 환경
            resource_name: 자원 이름
            target_buffer_id: 관리대상 buffer ID
            supply_time: 보충시간 (transport의 모든 시간 포함)
            initial_inventory_count: 초기 재고 갯수
            resource_manager: ResourceManager 인스턴스
        """
        self.env = env
        self.resource_name = resource_name
        self.target_buffer_id = target_buffer_id
        self.supply_time = supply_time
        self.resource_manager = resource_manager
        self.initial_inventory_count = initial_inventory_count
        
        # 내부 버퍼 (SimPy Store) - 자재 보충용 (충분한 용량으로 설정)
        self.internal_buffer = simpy.Store(env, capacity=1000)
        
        # 공급 설정
        self.config: Optional[SupplyConfig] = None
        
        # 모니터링 이벤트
        self.supply_trigger_event = simpy.Event(env)
        
        # 공급 통계
        self.supply_count = 0
        self.total_supplies = 0
        
        # 모니터링 프로세스
        self._monitoring_process = None
        
        print(f"[MaterialSupplyManager] {resource_name} 초기화 완료 - 대상버퍼: {target_buffer_id}, 초기재고수: {initial_inventory_count}")
        
    def create_materials(self, product_name: str, quantity: int) -> Generator[simpy.Event, None, List[Product]]:
        """
        자재를 생성하고 내부 버퍼에 저장합니다
        resource_manager에 등록된 product_name에서 name기반 검색후 사용
        
        Args:
            product_name: 생성할 제품 이름
            quantity: 생성할 수량
            
        Yields:
            List[Product]: 생성된 자재 리스트
        """
        # resource_manager에서 product 템플릿 검색
        product_template = self.resource_manager.get_product_template(product_name)
        if product_template is None:
            raise ValueError(f"Product 템플릿을 찾을 수 없습니다: {product_name}")
        
        print(f"[{self.resource_name}] {product_name} {quantity}개 생성 시작")
        
        # 자재 생성 시간 대기
        yield self.env.timeout(self.supply_time)
        
        # 자재 생성 (템플릿 기반)
        materials = []
        for i in range(quantity):
            # 템플릿을 복사하여 새로운 인스턴스 생성
            new_product = Product(
                resource_name=f'{product_name}',
                # resource_id=f'{product_name}_{self.supply_count}_{i}',
                resource_type=product_template.resource_type
            )
            materials.append(new_product)
            
            # 내부 버퍼에 저장
            yield self.internal_buffer.put(new_product)
        
        # 통계 업데이트
        self.supply_count += 1
        self.total_supplies += quantity
        
        print(f"[{self.resource_name}] {product_name} {quantity}개 생성 완료 (내부버퍼에 저장, 총 공급: {self.total_supplies}개)")
        return materials
        
    def configure(self, min_threshold: int, warn_quantity: int, supply_time: float):
        """
        관리대상 buffer의 설정값 구성
        
        Args:
            min_threshold: 최소 임계값
            warn_quantity: 경고 수량
            supply_time: 공급시간 (transport의 적재시간 + 하역시간 + 이송시간 + 쿨다운시간)
        """
        self.config = SupplyConfig(
            min_threshold=min_threshold,
            warn_quantity=warn_quantity,
            supply_time=supply_time
        )
        
        # 공급시간 업데이트
        self.supply_time = supply_time
        
        print(f"[{self.resource_name}] 설정 완료 - 최소임계값: {min_threshold}, 경고수량: {warn_quantity}, 공급시간: {supply_time}")
        
    def initial_inventory(self, resource_name: str, initial_count: int = None) -> Generator[simpy.Event, None, None]:
        """
        초기 재고를 설정합니다 (simpy.store.put 방식 사용)
        resource_manager에 등록된 product_template에서 resource_name 기반 검색후 사용
        
        Args:
            resource_name: 자재 이름
            initial_count: 초기 수량 (None인 경우 생성자의 initial_inventory_count 사용)
        """
        print(f"[{self.resource_name}] 초기 재고 설정 시작")
        
        # 초기 수량 결정
        quantity = initial_count if initial_count is not None else self.initial_inventory_count
        
        # resource_manager에서 product 템플릿 검색
        product_template = self.resource_manager.get_product_template(resource_name)
        if product_template is None:
            print(f"[{self.resource_name}] 경고: Product 템플릿을 찾을 수 없습니다: {resource_name}")
            return
        
        # 자재를 반복문으로 생성하고 simpy.store.put() 사용
        for i in range(quantity):
            initial_product = Product(
                resource_name=f'{resource_name}',
                # resource_id=f'{resource_name}_INIT_{i}',
                resource_type=product_template.resource_type
            )
            # simpy.store.put() 사용
            yield self.internal_buffer.put(initial_product)
        
        print(f"[{self.resource_name}] {resource_name} 초기 재고 {quantity}개 설정 완료")
        
    def transport_materials(self, materials: List[Product]) -> Generator[simpy.Event, None, None]:
        """
        자재를 transport를 통해 목적지 버퍼로 이송
        resource_manager에 transport 할당요청
        
        Args:
            materials: 이송할 자재 리스트
        """
        print(f"[{self.resource_name}] transport 할당 요청 - {len(materials)}개 자재 이송")
        
        # resource_manager를 통해 transport 할당 요청
        transport_completion_event = self.resource_manager.request_transport(
            requester_id=f"{self.resource_name}_supply_manager",
            output_products=materials,
            priority=5
        )
        
        if transport_completion_event:
            print(f"[{self.resource_name}] transport 요청 성공 - 완료 대기 중")
            
            # 내부 버퍼에서 자재 제거
            for material in materials:
                if material in self.internal_buffer.items:
                    self.internal_buffer.items.remove(material)
            
            # transport 완료까지 대기
            yield transport_completion_event
            
            print(f"[{self.resource_name}] 자재 이송 완료")
        else:
            print(f"[{self.resource_name}] transport 할당 요청 실패")
        
    def start_supply_monitoring(self, strategy: SupplyStrategy = SupplyStrategy.THRESHOLD_BASED,
                               product_name: str = None, supply_quantity: int = 30):
        """
        자재 보충 모니터링을 시작합니다 (simpy.event 기반)
        
        Args:
            strategy: 보충 전략
            product_name: 보충할 제품 이름
            supply_quantity: 보충 수량
        """
        if self._monitoring_process is not None:
            print(f"[{self.resource_name}] 이미 자재 보충 모니터링이 실행 중입니다")
            return
            
        if self.config is None:
            print(f"[{self.resource_name}] 경고: 설정이 구성되지 않았습니다. configure() 메서드를 먼저 호출하세요")
            return
            
        if product_name is None:
            print(f"[{self.resource_name}] 경고: product_name이 지정되지 않았습니다")
            return
        
        # 모니터링 프로세스 시작
        self._monitoring_process = self.env.process(
            self._monitoring_loop(strategy, product_name, supply_quantity)
        )
        
        print(f"[{self.resource_name}] 자재 보충 모니터링 시작 (전략: {strategy.value}, 제품: {product_name})")
        
    def _monitoring_loop(self, strategy: SupplyStrategy, product_name: str, supply_quantity: int):
        """
        모니터링 루프 (내부 메서드)
        """
        while True:
            try:
                if strategy == SupplyStrategy.THRESHOLD_BASED:
                    # 임계값 기반 모니터링
                    target_buffer = self.resource_manager.get_simpy_object(self.target_buffer_id)
                    if target_buffer and hasattr(target_buffer, 'items'):
                        current_level = len(target_buffer.items)
                        
                        if current_level <= self.config.min_threshold:
                            print(f"[{self.resource_name}] 임계값 도달 - 자동 보충 시작 (현재: {current_level}, 임계값: {self.config.min_threshold})")
                            
                            # 자재 생성
                            materials = yield from self.create_materials(product_name, supply_quantity)
                            
                            # transport 실행
                            yield from self.transport_materials(materials)
                            
                elif strategy == SupplyStrategy.SCHEDULED:
                    # 스케줄 기반 보충 (주기적)
                    print(f"[{self.resource_name}] 스케줄 기반 보충 실행")
                    
                    # 자재 생성
                    materials = yield from self.create_materials(product_name, supply_quantity)
                    
                    # transport 실행
                    yield from self.transport_materials(materials)
                    
                elif strategy == SupplyStrategy.IMMEDIATE:
                    # 즉시 보충 (이벤트 기반)
                    yield self.supply_trigger_event
                    self.supply_trigger_event = simpy.Event(self.env)  # 새 이벤트 생성
                    
                    print(f"[{self.resource_name}] 즉시 보충 실행")
                    
                    # 자재 생성
                    materials = yield from self.create_materials(product_name, supply_quantity)
                    
                    # transport 실행
                    yield from self.transport_materials(materials)
                
                # 다음 모니터링까지 대기
                yield self.env.timeout(5.0)  # 5초마다 모니터링
                
            except Exception as e:
                print(f"[{self.resource_name}] 모니터링 오류: {e}")
                yield self.env.timeout(10.0)
                
    def trigger_immediate_supply(self):
        """
        즉시 보충 트리거 (IMMEDIATE 전략용)
        """
        if self.supply_trigger_event and not self.supply_trigger_event.triggered:
            self.supply_trigger_event.succeed()
            print(f"[{self.resource_name}] 즉시 보충 트리거 발동")
        
    def stop_supply_monitoring(self):
        """자재 보충 모니터링을 중지합니다"""
        if self._monitoring_process:
            self._monitoring_process.interrupt()
            self._monitoring_process = None
            
        print(f"[{self.resource_name}] 자재 보충 모니터링 중지")
        
    def get_supply_statistics(self) -> Dict[str, Any]:
        """
        공급 통계를 반환합니다
        
        Returns:
            Dict[str, Any]: 공급 통계 정보
        """
        return {
            'resource_name': self.resource_name,
            'target_buffer_id': self.target_buffer_id,
            'total_supply_operations': self.supply_count,
            'total_supplies': self.total_supplies,
            'initial_inventory_count': self.initial_inventory_count,
            'internal_buffer_current': len(self.internal_buffer.items),
            'is_monitoring': self._monitoring_process is not None,
            'config': self.config.__dict__ if self.config else None,
            'current_time': self.env.now
        }
        
    def get_internal_buffer_status(self) -> Dict[str, Any]:
        """
        내부 버퍼 상태 조회
        
        Returns:
            Dict: 내부 버퍼 상태 정보
        """
        current_items = len(self.internal_buffer.items)
        return {
            'capacity': self.internal_buffer.capacity,
            'current_items': current_items,
            'available_capacity': self.internal_buffer.capacity - current_items,
            'is_full': current_items >= self.internal_buffer.capacity,
            'is_empty': current_items == 0,
            'utilization_rate': current_items / self.internal_buffer.capacity * 100 if self.internal_buffer.capacity > 0 else 0
        }

