"""
MaterialSupplyManager: 자재 보충 시스템을 위한 프레임워크 컴포넌트

이 모듈은 제조 시뮬레이션에서 자재 보충을 자동화하고 관리하는 기능을 제공합니다.
ReportManager와 통합하여 임계값 기반 자동 보충 시스템을 구현합니다.
BaseProcess를 상속받아 표준 공정 인터페이스를 따릅니다.
"""

import simpy
from typing import Dict, List, Optional, Callable, Any, Generator
from dataclasses import dataclass
from enum import Enum

from src.Resource.worker import Worker
from src.Resource.resource_base import ResourceType
from src.Resource.product import Product
from src.core.report_manager import ReportManager
from .transport_process import TransportProcess
from .base_process import BaseProcess


class SupplyStrategy(Enum):
    """자재 보충 전략"""
    IMMEDIATE = "immediate"      # 즉시 보충
    SCHEDULED = "scheduled"      # 스케줄 기반 보충
    THRESHOLD_BASED = "threshold"  # 임계값 기반 보충


@dataclass
class SupplyRoute:
    """자재 공급 경로 설정 (Resource 클래스 활용)"""
    source_id: str
    target_buffer: Any
    transport_process: TransportProcess
    material_resource: Any  # Resource 객체 직접 사용
    

class MaterialSupplyManager(BaseProcess):
    """
    자재 보충을 관리하는 프레임워크 컴포넌트
    
    ReportManager와 통합하여 버퍼 상태를 모니터링하고
    임계값에 따라 자동으로 자재를 보충하는 시스템을 제공합니다.
    BaseProcess를 상속받아 표준 공정 인터페이스를 따릅니다.
    """
    
    def __init__(self, env: simpy.Environment, process_id: str = None, 
                 process_name: str = "supply_manager", report_manager: Optional[ReportManager] = None,
                 machines=None, workers=None, processing_time: float = 1.0):
        """
        MaterialSupplyManager 초기화 (BaseProcess 상속)
        
        Args:
            env: SimPy 환경
            process_id: 공정 고유 ID
            process_name: 공정 이름
            report_manager: ReportManager 인스턴스 (None인 경우 새로 생성)
            machines: 사용할 기계 리스트
            workers: 사용할 작업자 리스트
            processing_time: 처리 시간
        """
        # BaseProcess 초기화 전에 더미 worker 생성 (관리자 프로세스이므로 실제 worker 불필요)
        dummy_worker = Worker(
            env=env,
            resource_id=f"{process_id}_worker",
            resource_name=f"{process_name} 작업자",
            skills=["supply_management"],
            processing_time=1.0
        )
        
        # BaseProcess 초기화
        super().__init__(
            env=env,
            process_id=process_id,
            process_name=process_name,
            machines=None,
            workers=[dummy_worker],  # 더미 worker 전달
            processing_time=processing_time,
            input_resources={"DummyInput": 1},  # 자재보충관리자는 입력 자원이 없지만 더미 값 필요
            output_resources={"SidePanelSheet": 1, "BackSheet": 1, "TopCoverSheet": 1, "TopPanelSupportSheet": 1}  # 4가지 원자재 공급
        )
        
        # MaterialSupplyManager는 자동 출력 스토어가 필요하지 않음 - 비활성화
        if hasattr(self, 'output_store'):
            # 자동 출력 스토어를 None으로 설정하여 사용하지 않음
            self.output_store = None
            print(f"[{self.process_name}] 자동 출력 스토어 비활성화 (MaterialSupplyManager는 불필요)")
        
        # MaterialSupplyManager 고유 속성들
        self.report_manager = report_manager or ReportManager(env)
        
        # 내부 버퍼 (SimPy Store) - 자재 보충용
        self.internal_buffer = simpy.Store(env, capacity=1000)  # 충분한 용량으로 설정
        self.internal_buffer_name = f"{process_name}_내부버퍼"
        
        # 공급 경로 관리 (Resource 클래스 활용)
        self.supply_routes: Dict[str, SupplyRoute] = {}
        
        # 공급 통계
        self.supply_count = 0
        self.total_supplies = {}
        
        # 모니터링 프로세스 관리 (resource_manager 패턴 따름)
        self._monitoring_process = None
        
    def register_material(self, material_resource: Any):
        """
        자재를 등록합니다 (Resource 클래스 활용)
        
        Args:
            material_resource: Resource 객체 (자재 보충 속성이 포함된)
        """
        material_name = material_resource.resource_name
        self.total_supplies[material_name] = 0
        
    def register_supply_route(self, route_id: str, supply_route: SupplyRoute):
        """
        자재 공급 경로를 등록합니다
        
        Args:
            route_id: 공급 경로 ID
            supply_route: 공급 경로 설정
        """
        self.supply_routes[route_id] = supply_route
        
        
        # ReportManager에 버퍼 등록 및 임계값 설정 (Resource 클래스 활용)
        buffer = supply_route.target_buffer
        material_resource = supply_route.material_resource
        
        # ReportManager를 통한 리소스 모니터링 등록
        self.report_manager.register_monitor(buffer.resource_id, buffer)
        
        # Resource의 properties에서 임계값 가져오기
        warning_threshold = material_resource.get_property('warning_threshold', 20)
        min_threshold = material_resource.get_property('min_threshold', 10)
        
        # AlertSystem을 통한 임계값 설정
        self.report_manager.alert_system.set_threshold_rule(
            f"{buffer.resource_id}_current_level",
            warning=warning_threshold,
            critical=min_threshold
        )
        
    def create_materials(self, material_resource: Any, quantity: Optional[int] = None) -> Generator[Any, Any, List[Product]]:
        """
        자재를 생성하고 내부 버퍼에 저장합니다 (SimPy 제너레이터, Resource 클래스 활용)
        
        Args:
            material_resource: Resource 객체
            quantity: 생성할 수량 (None인 경우 Resource의 default_quantity 사용)
            
        Yields:
            List[Product]: 생성된 자재 리스트
        """
        material_name = material_resource.resource_name
        material_type = material_resource.resource_type.value
        
        # Resource의 properties에서 설정 가져오기
        default_quantity = material_resource.get_property('default_quantity', 30)
        supply_time = material_resource.get_property('supply_time', 2.0)
        
        actual_quantity = quantity or default_quantity
        
        # 자재 생성 시간 대기
        yield self.env.timeout(supply_time)
        
        # 공급 통계 업데이트
        self.supply_count += 1
        self.total_supplies[material_name] += actual_quantity
        
        # 자재 생성
        materials = [
            Product(f'{material_name}_{self.supply_count}_{i}', material_type)
            for i in range(actual_quantity)
        ]
        
        # 내부 버퍼에 자재 저장
        for material in materials:
            yield from self.internal_buffer.put(material)
        
        print(f"[MaterialSupplyManager] {material_name} {actual_quantity}개 생성 완료 (내부버퍼에 저장, 총 공급: {self.total_supplies[material_name]}개)")
        return materials
        
    def process_logic(self, input_data: Any = None) -> Generator[simpy.Event, None, Any]:
        """
        자재 공급 프로세스 로직 (BaseProcess 추상 메서드 구현)
        
        공급 경로를 확인하고 필요한 자재를 생성하여 공급합니다.
        
        Args:
            input_data: 입력 데이터 (공급할 경로 ID 또는 None)
            
        Yields:
            simpy.Event: SimPy 이벤트들
            
        Returns:
            Any: 처리 결과
        """
        print(f"[{self.process_name}] 자재 공급 프로세스 시작")
        
        # 입력 데이터가 공급 경로 ID인 경우 해당 경로만 처리
        if input_data and isinstance(input_data, str):
            target_routes = [input_data] if input_data in self.supply_routes else []
        else:
            # 입력 데이터가 없거나 유효하지 않은 경우 모든 경로 처리
            target_routes = list(self.supply_routes.keys())
        
        if not target_routes:
            print(f"[{self.process_name}] 처리할 공급 경로가 없습니다")
            return {"status": "no_routes", "processed_routes": 0}
        
        processed_routes = 0
        total_supplied = 0
        
        for route_id in target_routes:
            try:
                route = self.supply_routes[route_id]
                buffer = route.target_buffer
                material_resource = route.material_resource
                
                # 버퍼의 현재 레벨 확인
                current_level = buffer.get_current_level()
                warning_threshold = material_resource.get_property('warning_threshold', 20)
                
                # 보충이 필요한 경우에만 처리
                if current_level <= warning_threshold:
                    print(f"[{self.process_name}] {route.target_buffer.resource_name} 재고 부족 감지 - 보충 시작")
                    
                    # 자재 생성 (내부 버퍼에 저장됨)
                    materials = yield from self.create_materials(material_resource)
                    
                    # 운송 프로세스 실행 (내부 버퍼에서 자재를 가져와서 목적지로 운송)
                    for material in materials:
                        # 운송 프로세스 실행 (from_buffer가 이미 supply 내부 버퍼로 설정됨)
                        yield from route.transport_process.execute(material)
                        total_supplied += 1
                    
                    processed_routes += 1
                    print(f"[{self.process_name}] {route.target_buffer.resource_name} 보충 완료")
                else:
                    print(f"[{self.process_name}] {route.target_buffer.resource_name} 재고 충분 ({current_level}개)")
                    
            except Exception as e:
                print(f"[{self.process_name}] 공급 경로 {route_id} 처리 중 오류: {e}")
                continue
        
        result = {
            "status": "completed",
            "processed_routes": processed_routes,
            "total_supplied": total_supplied,
            "current_time": self.env.now
        }
        
        print(f"[{self.process_name}] 자재 공급 프로세스 완료 - {processed_routes}개 경로 처리, {total_supplied}개 공급")
        return result
        
    def auto_replenish(self, route_id: str, quantity: Optional[int] = None):
        """
        자동 보충 프로세스 (SimPy 제너레이터)
        
        Args:
            route_id: 공급 경로 ID
            quantity: 보충할 수량 (None인 경우 기본값 사용)
        """
        if route_id not in self.supply_routes:
            print(f"[{self.process_name}] 경고: 등록되지 않은 공급 경로 {route_id}")
            return
            
        route = self.supply_routes[route_id]
        material_resource = route.material_resource
        material_name = material_resource.resource_name
        
        try:
            # 자재 생성 (내부 버퍼에 저장됨)
            materials = yield from self.create_materials(material_resource, quantity)
            
            # 운송 프로세스 실행 (내부 버퍼에서 자재를 가져와서 목적지로 운송)
            for material in materials:
                # 운송 프로세스 실행 (from_buffer가 이미 supply 내부 버퍼로 설정됨)
                yield from route.transport_process.execute(material)
                
            print(f"[MaterialSupplyManager] {route.target_buffer.resource_name} 자동 보충 완료")
            
        except Exception as e:
            print(f"[{self.process_name}] 자동 보충 실패 ({route_id}): {e}")
            
    def handle_buffer_alert(self, alert: Dict[str, Any]):
        """
        버퍼 알림 처리 핸들러
        
        Args:
            alert: ReportManager에서 발생한 알림 정보
        """
        if 'current_level' not in alert['metric_name']:
            return
            
        buffer_id = alert['component_id']
        
        # 해당 버퍼와 연결된 공급 경로 찾기
        matching_route = None
        route_id = None
        
        for rid, route in self.supply_routes.items():
            if route.target_buffer.resource_id == buffer_id:
                matching_route = route
                route_id = rid
                break
                
        if matching_route:
            print(f"[{self.process_name}] {matching_route.target_buffer.resource_name} 재고부족 알림 - 자동보충 시작")
            self.env.process(self.auto_replenish(route_id))
        else:
            print(f"[{self.process_name}] 경고: 버퍼 {buffer_id}에 대한 공급 경로를 찾을 수 없음")
            
    def start_supply_monitoring(self, strategy: SupplyStrategy = SupplyStrategy.THRESHOLD_BASED):
        """
        자재 보충 모니터링을 시작합니다 (기존 프레임워크 활용)
        
        Args:
            strategy: 보충 전략
        """
        if self._monitoring_process is not None:
            print(f"[{self.process_name}] 이미 자재 보충 모니터링이 실행 중입니다")
            return
            
        # ReportManager의 AlertSystem을 통한 알림 콜백 등록
        self.report_manager.alert_system.register_alert_callback(self.handle_buffer_alert)
        
        # 스케줄 기반 모니터링만 별도 프로세스로 실행
        if strategy == SupplyStrategy.SCHEDULED:
            self._monitoring_process = self.env.process(self._scheduled_monitoring_loop())
        else:
            # 임계값 기반 모니터링은 ReportManager의 AlertSystem이 처리
            print(f"[{self.process_name}] 임계값 기반 모니터링 - ReportManager AlertSystem 활용")
            
        print(f"[{self.process_name}] 자재 보충 모니터링 시작 (전략: {strategy.value})")
        
    def _scheduled_monitoring_loop(self):
        """
        스케줄 기반 모니터링 루프 (내부 메서드)
        ReportManager의 실시간 상태 수집 기능 활용
        """
        while True:
            try:
                # ReportManager를 통한 실시간 상태 수집 (기존 프레임워크 활용)
                status_data = self.report_manager.collect_real_time_status()
                
                # 스케줄 기반 보충 로직 실행
                yield from self._scheduled_replenishment()
                    
                yield self.env.timeout(5.0)  # 5초마다 모니터링
                
            except Exception as e:
                print(f"[{self.process_name}] 스케줄 모니터링 오류: {e}")
                yield self.env.timeout(10.0)
                
    def _scheduled_replenishment(self):
        """스케줄 기반 보충 로직 (ReportManager의 실시간 상태 활용)"""
        current_time = self.env.now
        
        # ReportManager를 통한 실시간 상태 수집 (기존 프레임워크 활용)
        status_data = self.report_manager.collect_real_time_status()
        
        # 정해진 시간 간격으로 모든 버퍼 체크 및 보충
        for route_id, route in self.supply_routes.items():
            buffer = route.target_buffer
            material_resource = route.material_resource
            
            # ReportManager의 실시간 상태에서 버퍼 레벨 확인
            buffer_status = status_data.get('resources', {}).get(buffer.resource_id, {})
            current_level = buffer_status.get('current_level', buffer.get_current_level())
            
            # Resource의 properties에서 경고 임계값 가져오기
            warning_threshold = material_resource.get_property('warning_threshold', 20)
            
            # 경고 임계값 이하인 경우 보충
            if current_level <= warning_threshold:
                yield from self.auto_replenish(route_id)
                
    def stop_supply_monitoring(self):
        """자재 보충 모니터링을 중지합니다"""
        if self._monitoring_process:
            self._monitoring_process.interrupt()
            self._monitoring_process = None
            
        print(f"[{self.process_name}] 자재 보충 모니터링 중지")
        
    def get_supply_statistics(self) -> Dict[str, Any]:
        """
        공급 통계를 반환합니다
        
        Returns:
            Dict[str, Any]: 공급 통계 정보
        """
        return {
            'total_supply_operations': self.supply_count,
            'material_supplies': self.total_supplies.copy(),
            'registered_routes': len(self.supply_routes),
            'is_monitoring': self._monitoring_process is not None,
            'current_time': self.env.now
        }
        
    def force_replenish_all(self):
        """
        모든 등록된 경로에 대해 강제 보충을 실행합니다
        """
        print(f"[{self.process_name}] 모든 버퍼에 대한 강제 보충 시작")
        
        for route_id in self.supply_routes.keys():
            self.env.process(self.auto_replenish(route_id))
            
    def configure_material_resource(self, resource: Any, config_dict: Dict[str, Any]) -> Any:
        """
        Resource 객체에 자재 보충 설정을 추가합니다
        
        Args:
            resource: Resource 객체
            config_dict: 자재 보충 설정 딕셔너리
            
        Returns:
            Any: 설정이 추가된 Resource 객체
        """
        # Resource의 properties에 자재 보충 설정 추가
        resource.set_property('default_quantity', config_dict.get('default_quantity', 30))
        resource.set_property('min_threshold', config_dict.get('min_threshold', 10))
        resource.set_property('warning_threshold', config_dict.get('warning_threshold', 20))
        resource.set_property('max_capacity', config_dict.get('max_capacity'))
        resource.set_property('supply_time', config_dict.get('supply_time', 2.0))
        
        return resource
        
    def setup_initial_inventory(self, material_quantities: Optional[Dict[str, int]] = None):
        """
        초기 재고를 설정합니다 (시뮬레이션 시간 소모 없음)
        
        Args:
            material_quantities: 자재별 초기 수량 딕셔너리 
                               (None인 경우 각 자재의 default_quantity 사용)
        """
        print(f"[{self.process_name}] 초기 재고 설정 시작")
        
        for route_id, route in self.supply_routes.items():
            material_resource = route.material_resource
            material_name = material_resource.resource_name
            material_type = material_resource.resource_type.value
            
            # Resource의 properties에서 기본 수량 가져오기
            default_quantity = material_resource.get_property('default_quantity', 30)
            
            # 초기 수량 결정
            if material_quantities and material_name in material_quantities:
                initial_quantity = material_quantities[material_name]
            else:
                initial_quantity = default_quantity
            
            # 자재를 직접 생성 (시뮬레이션 시간 소모 없이)
            materials = [
                Product(f'{material_name}_INIT_{i}', material_type)
                for i in range(initial_quantity)
            ]
            
            # 버퍼에 직접 추가 (시뮬레이션 시간 소모 없이)
            for material in materials:
                route.target_buffer.store.put(material)
            
            print(f"[초기화] {route.target_buffer.resource_name} 재고 {initial_quantity}개 설정 완료")
        
        print(f"[{self.process_name}] 초기 재고 설정 완료")
        
    def get_internal_buffer_status(self) -> Dict[str, Any]:
        """
        내부 버퍼 상태 조회
        
        Returns:
            Dict: 내부 버퍼 상태 정보
        """
        return {
            'buffer_name': self.internal_buffer_name,
            'capacity': self.internal_buffer.capacity,
            'current_items': len(self.internal_buffer.items),
            'available_capacity': self.internal_buffer.capacity - len(self.internal_buffer.items),
            'is_full': len(self.internal_buffer.items) >= self.internal_buffer.capacity,
            'is_empty': len(self.internal_buffer.items) == 0,
            'utilization_rate': len(self.internal_buffer.items) / self.internal_buffer.capacity * 100 if self.internal_buffer.capacity > 0 else 0
        }
        
    def get_internal_buffer_items(self) -> List[Any]:
        """
        내부 버퍼의 현재 아이템 목록 조회
        
        Returns:
            List[Any]: 내부 버퍼에 있는 아이템들
        """
        return list(self.internal_buffer.items)
        
    def clear_internal_buffer(self) -> int:
        """
        내부 버퍼의 모든 아이템 제거
        
        Returns:
            int: 제거된 아이템 수
        """
        removed_count = len(self.internal_buffer.items)
        self.internal_buffer.items.clear()
        print(f"[{self.process_name}] 내부 버퍼 비우기 완료: {removed_count}개 제거")
        return removed_count
