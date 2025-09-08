"""
MaterialSupplyManager: 자재 보충 시스템을 위한 프레임워크 컴포넌트

이 모듈은 제조 시뮬레이션에서 자재 보충을 자동화하고 관리하는 기능을 제공합니다.
resource_manager와 통합하여 product 기반 자재 생성 및 transport 할당을 처리합니다.
simpy.store 기반으로 내부 버퍼를 구현하고 event 기반 자재 보충을 지원합니다.

이벤트 기반 모니터링:
- 5초마다 폴링하는 대신, target_buffer의 변화를 감지하여 즉시 이벤트 발생
- check_threshold_and_trigger_event() 메서드를 target_buffer 변경 시마다 호출 필요
- 임계값 도달 시 즉시 자재 보충 프로세스 시작
- 리소스 효율적이고 반응성이 뛰어난 모니터링 시스템
"""

import simpy
from typing import Dict, List, Optional, Callable, Any, Generator
from dataclasses import dataclass
from enum import Enum

from src.Resource.product import Product
from src.Resource.transport import Transport
from src.Processes.transport_process import TransportProcess
from src.core.resource_manager import ResourceManager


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
    supply_quantity: int


class MaterialSupplyManager:
    """
    자재 보충을 관리하는 프레임워크 컴포넌트
    
    resource_manager와 통합하여 product 기반 자재 생성 및 transport 할당을 처리합니다.
    simpy.store 기반으로 내부 버퍼를 구현하고 event 기반 자재 보충을 지원합니다.
    """
    
    def __init__(self, env: simpy.Environment, resource_name: str, 
                 target_buffer, supply_time: float, transport_time: float,
                 initial_inventory_count: int,
                 resource_manager: ResourceManager):
        """
        MaterialSupplyManager 초기화
        
        Args:
            env: SimPy 환경
            resource_name: 자원 이름
            target_buffer: 관리대상 buffer 객체
            supply_time: 보충시간 (transport의 모든 시간 포함)
            transport_time: transport의 적재시간 + 하역시간 + 이송시간 + 쿨다운시간
            initial_inventory_count: 초기 재고 갯수
            resource_manager: ResourceManager 인스턴스
        """
        self.env = env
        self.resource_name = resource_name
        self.target_buffer = target_buffer
        self.supply_time = supply_time
        self.transport_time = transport_time
        self.resource_manager = resource_manager
        self.initial_inventory_count = initial_inventory_count
        
        # 내부 버퍼 (SimPy Store) - 자재 보충용 (충분한 용량으로 설정)
        self.internal_buffer = simpy.Store(env, capacity=1000)
        
        # 공급 설정
        self.config: Optional[SupplyConfig] = None
        
        # 공급 통계
        self.supply_count = 0
        self.total_supplies = 0
        
        # 이벤트 기반 모니터링
        self._monitoring_process = None
        self._threshold_event = None  # 임계값 도달 이벤트
        
        # 자동 생성된 운송수단과 TransportProcess
        self.auto_created_transport = None
        self.auto_created_transport_process = None
        
        print(f"[MaterialSupplyManager] {resource_name} 초기화 완료 - 대상버퍼: {target_buffer.resource_name if hasattr(target_buffer, 'resource_name') else str(target_buffer)}, 초기재고수: {initial_inventory_count}")
        
    def create_materials(self, product_name: str, quantity: int) -> Generator[simpy.Event, None, None]:
        """
        자재를 생성하고 내부 버퍼에 개별적으로 저장합니다
        resource_manager에 등록된 product_name에서 name기반 검색후 사용
        
        Args:
            product_name: 생성할 제품 이름
            quantity: 생성할 수량
        """
        # resource_manager에서 product 템플릿 검색
        product_template = self.resource_manager.get_product_template(product_name)
        if product_template is None:
            raise ValueError(f"Product 템플릿을 찾을 수 없습니다: {product_name}")
        
        print(f"[{self.resource_name}] {product_name} {quantity}개 생성 시작")
        
        # 자재 생성 시간 대기
        yield self.env.timeout(self.supply_time)
        
        # 자재 생성 및 개별 저장 (리스트로 묶지 않고 개별 처리)
        for i in range(quantity):
            # 템플릿을 복사하여 새로운 인스턴스 생성
            new_product = Product(
                resource_name=f'{product_name}',
                # resource_id=f'{product_name}_{self.supply_count}_{i}',
                resource_type=product_template.resource_type
            )
            
            # 내부 버퍼에 개별적으로 저장
            yield self.internal_buffer.put(new_product)
        
        # 통계 업데이트
        self.supply_count += 1
        self.total_supplies += quantity
        
        print(f"[{self.resource_name}] {product_name} {quantity}개 생성 완료 (내부버퍼에 개별 저장, 총 공급: {self.total_supplies}개)")
        
    def configure(self, min_threshold: int, warn_quantity: int, supply_quantity: int):
        """
        관리대상 buffer의 설정값 구성
        
        Args:
            min_threshold: 최소 임계값
            warn_quantity: 경고 수량
            supply_time: 공급시간
            transport_time: transport의 적재시간 + 하역시간 + 이송시간 + 쿨다운시간
        """
        self.config = SupplyConfig(
            min_threshold=min_threshold,
            warn_quantity=warn_quantity,
            supply_quantity=supply_quantity
        )
        
        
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
        
    def transport_materials(self, quantity: int) -> Generator[simpy.Event, None, None]:
        """
        내부 버퍼에서 자재를 가져와 transport를 통해 목적지 버퍼로 이송
        자동 생성된 TransportProcess가 있으면 사용하고, 없으면 resource_manager에 할당 요청
        
        Args:
            quantity: 이송할 자재 수량
        """
        print(f"[{self.resource_name}] transport 할당 요청 - {quantity}개 자재 이송")
        
        # 내부 버퍼에서 자재를 개별적으로 가져오기
        materials = []
        for _ in range(quantity):
            if len(self.internal_buffer.items) > 0:
                material = yield self.internal_buffer.get()
                materials.append(material)
            else:
                print(f"[{self.resource_name}] 경고: 내부 버퍼에 자재가 부족합니다")
                break
        
        if not materials:
            print(f"[{self.resource_name}] 이송할 자재가 없습니다")
            return
        
        # resource_manager를 통해 transport 할당 요청
        transport_completion_event = self.resource_manager.request_transport(
            requester_id=f"{self.resource_name}_supply_manager",
            output_products=materials,
            priority=5
        )
        
        if transport_completion_event:
            print(f"[{self.resource_name}] transport 요청 성공 - 완료 대기 중")
            
            # transport 완료까지 대기
            yield transport_completion_event
            
            print(f"[{self.resource_name}] 자재 이송 완료")
        else:
            print(f"[{self.resource_name}] transport 할당 요청 실패")
    
    def _execute_auto_transport(self, quantity: int) -> Generator[simpy.Event, None, None]:
        """
        자동 생성된 TransportProcess를 사용하여 자재를 이송합니다.
        
        Args:
            quantity: 이송할 자재 수량
        """
        if self.auto_created_transport_process is None:
            raise ValueError("자동 생성된 TransportProcess가 없습니다")
        
        print(f"[{self.resource_name}] 자동 TransportProcess로 {quantity}개 자재 이송 시작")
        
        # TransportProcess의 process_logic을 직접 호출
        # input_data에 ResourceManager 정보 포함
        input_data = {
            'resource_manager': self.resource_manager,
            'original_allocation_id': f"{self.resource_name}_auto_transport",
            'requester_id': f"{self.resource_name}_supply_manager"
        }
        
        # TransportProcess 실행
        yield from self.auto_created_transport_process.process_logic(input_data)
        
        print(f"[{self.resource_name}] 자동 TransportProcess로 자재 이송 완료")
        
    def start_supply_monitoring(self, product_name: str = None, supply_quantity: int = 30):
        """
        자재 보충 모니터링을 시작합니다 (이벤트 기반)
        
        Args:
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
        
        # 임계값 이벤트 생성
        self._threshold_event = simpy.Event(self.env)
        
        # 이벤트 기반 모니터링 프로세스 시작
        self._monitoring_process = self.env.process(
            self._event_based_monitoring_loop(product_name, supply_quantity)
        )
        
        print(f"[{self.resource_name}] 이벤트 기반 자재 보충 모니터링 시작 (제품: {product_name})")
        
    def _event_based_monitoring_loop(self, product_name: str, supply_quantity: int):
        """
        이벤트 기반 모니터링 루프 (내부 메서드)
        """
        while True:
            try:
                # 임계값 이벤트 대기
                yield self._threshold_event
                
                # 이벤트가 발생했으므로 임계값 확인
                target_buffer = self.target_buffer
                if target_buffer and hasattr(target_buffer, 'items'):
                    current_level = len(target_buffer.items)
                    
                    if current_level <= self.config.min_threshold:
                        print(f"[{self.resource_name}] 임계값 도달 이벤트 발생 - 자동 보충 시작 (현재: {current_level}, 임계값: {self.config.min_threshold})")
                        
                        # 자재 생성
                        yield from self.create_materials(product_name, supply_quantity)
                        
                        # transport 실행
                        yield from self.transport_materials(supply_quantity)
                        
                        # 이벤트 리셋 (다음 임계값 도달을 위해)
                        self._threshold_event = simpy.Event(self.env)
                
            except Exception as e:
                print(f"[{self.resource_name}] 이벤트 기반 모니터링 오류: {e}")
                # 오류 발생 시 새로운 이벤트 생성
                self._threshold_event = simpy.Event(self.env)
                yield self.env.timeout(1.0)  # 1초 대기 후 재시도
                
    def stop_supply_monitoring(self):
        """자재 보충 모니터링을 중지합니다"""
        if self._monitoring_process:
            self._monitoring_process.interrupt()
            self._monitoring_process = None
            
        # 이벤트 리셋
        self._threshold_event = None
            
        print(f"[{self.resource_name}] 자재 보충 모니터링 중지")
        
        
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
    
    def create_auto_transport_vehicle(self, transport_type: str = "agv", 
                                    capacity: int = 10, 
                                    transport_speed: float = 1.0,) -> Transport:
        """
        MaterialSupplyManager의 정보를 활용하여 운송수단을 자동 생성합니다.
        
        Args:
            transport_type: 운송수단 타입 ("agv", "conveyor", "truck", "general")
            capacity: 운송 용량
            transport_speed: 운송 속도
            transportable_products: 운송 가능한 제품 목록
            
        Returns:
            생성된 Transport 객체
        """
        transport_id = f"T_{self.resource_name}_AUTO"
        transport_name = f"{self.resource_name}자동운송수단"
        
        # 운송 가능한 제품 목록 설정 (None인 경우 빈 리스트로 초기화)
        transportable_products = []
        
        # Transport 객체 생성
        transport = Transport(
            env=self.env,
            resource_id=transport_id,
            resource_name=transport_name,
            capacity=capacity,
            transport_speed=transport_speed,
            transport_type=transport_type,
            transportable_products=transportable_products,
            resource_manager=self.resource_manager
        )
        
        # 자동 생성된 운송수단 저장
        self.auto_created_transport = transport
        
        print(f"[{self.resource_name}] 자동 운송수단 생성 완료: {transport_name} (타입: {transport_type}, 용량: {capacity})")
        
        return transport
    
    def create_auto_transport_process(self, transport_type: str = "agv",
                                    supply_quantity: int = 30,
                                    transport_speed: float = 1.0,
                                    loading_ratio: float = 0.2,
                                    transport_ratio: float = 0.6,
                                    unloading_ratio: float = 0.2) -> TransportProcess:
        """
        MaterialSupplyManager의 정보를 활용하여 TransportProcess를 자동 생성합니다.
        운송수단은 무조건 자동 생성됩니다.
        
        Args:
            transport_type: 운송수단 타입
            supply_quantity: 공급 수량 (운송 용량으로 사용)
            transport_speed: 운송 속도
            transportable_products: 운송 가능한 제품 목록
            loading_ratio: 적재 시간 비율 (기본값: 0.2)
            transport_ratio: 운송 시간 비율 (기본값: 0.6)
            unloading_ratio: 하역 시간 비율 (기본값: 0.2)
            
        Returns:
            생성된 TransportProcess 객체
        """
        # 1. 운송수단 자동 생성 (무조건)
        transport_vehicle = self.create_auto_transport_vehicle(
            transport_type=transport_type,
            capacity=supply_quantity,
            transport_speed=transport_speed,
        )

        # 2. 목적지 버퍼 사용 (이미 생성자에서 받음)
        target_buffer = self.target_buffer
        
        # 3. 시간 분할 (transport_time을 적재/운송/하역으로 분할)
        loading_time = self.transport_time * loading_ratio
        transport_time = self.transport_time * transport_ratio
        unloading_time = self.transport_time * unloading_ratio
        
        # 4. TransportProcess 생성
        process_id = f"TP_{self.resource_name}_AUTO"
        process_name = f"{self.resource_name}자동운송공정"
        
        transport_process = TransportProcess(
            env=self.env,
            process_id=process_id,
            process_name=process_name,
            machines=[transport_vehicle],
            workers=[],
            resource_requirements=[],
            input_resources={"운송대상": 1.0},  # 딕셔너리 형태로 input_resources 전달
            output_resources={"운송완료": 1.0},  # 딕셔너리 형태로 output_resources 전달
            loading_time=loading_time,
            transport_time=transport_time,
            unloading_time=unloading_time,
            from_location=self.internal_buffer,
            to_location=target_buffer,
            cooldown_time=0.0,
            capacity=supply_quantity,
            resource_manager=self.resource_manager
        )
        
        # 자동 생성된 TransportProcess 저장
        self.auto_created_transport_process = transport_process
        
        print(f"[{self.resource_name}] 자동 TransportProcess 생성 완료: {process_name}")
        print(f"  - 적재시간: {loading_time:.1f}, 운송시간: {transport_time:.1f}, 하역시간: {unloading_time:.1f}")
        print(f"  - 출발지: {self.internal_buffer}, 도착지: {target_buffer}")
        
        return transport_process
    
    def get_monitoring_status(self) -> Dict[str, Any]:
        """
        모니터링 상태 조회
        
        Returns:
            Dict: 모니터링 상태 정보
        """
        return {
            'is_monitoring': self._monitoring_process is not None,
            'threshold_event_exists': self._threshold_event is not None,
            'current_buffer_level': len(self.target_buffer.items) if hasattr(self.target_buffer, 'items') else 0,
            'min_threshold': self.config.min_threshold if self.config else None,
            'is_threshold_reached': (len(self.target_buffer.items) <= self.config.min_threshold) if (self.config and hasattr(self.target_buffer, 'items')) else False
        }
    

