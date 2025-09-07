"""
운송 공정을 정의하는 클래스입니다.
출발지에서 도착지로 자원을 운송하는 프로세스를 모델링합니다.
"""

from src.Processes.base_process import BaseProcess
from typing import Any, List, Generator, Dict, Union
import simpy
from src.Resource.resource_base import Resource, ResourceRequirement, ResourceType


class TransportProcess(BaseProcess):
    """
    운송 공정을 정의하는 클래스입니다 (SimPy 기반).
    
    운송 공정은 다음 4단계로 구성됩니다:
    1. 적재 (loading_time): 출발지에서 운송 수단에 제품 적재
    2. 운송 (transport_time): 출발지에서 도착지까지 실제 운송
    3. 하역 (unloading_time): 도착지에서 운송 수단에서 제품 하역
    4. 대기 (cooldown_time): 다음 운송 준비를 위한 대기
    
    시간 단위: 시뮬레이션 시간 단위 (1.0 = 1시간)
    """

    def __init__(self, env: simpy.Environment, process_id: str, process_name: str,
                 machines, workers, 
                 input_resources: Union[Dict[str, float], None], 
                 output_resources: Union[Dict[str, float], None],
                 resource_requirements: List[ResourceRequirement],
                 loading_time: float,
                 transport_time: float,
                 unloading_time: float,
                 cooldown_time: float = 0.0,
                 from_location=None,
                 to_location=None,
                 capacity: int = 1,
                 failure_weight_machine: float = 1.0, 
                 failure_weight_worker: float = 1.0):
        """
        초기화 메서드입니다 (SimPy 환경 필수).
        
        :param env: SimPy 환경 객체 (필수)
        :param machines: 운송에 사용될 기계 목록 (machine 또는 worker 중 하나는 필수)
        :param workers: 운송 작업을 수행할 작업자 목록 (machine 또는 worker 중 하나는 필수)
        :param input_resources: 입력 자원 (Dict[str, float]로 자원량 지정, 예: {"화물": 10})
        :param output_resources: 출력 자원 (Dict[str, float]로 자원량 지정, 예: {"배송완료": 10})
        :param resource_requirements: 자원 요구사항 목록 (필수)
        :param process_id: 공정 고유 ID (필수)
        :param process_name: 공정 이름 (필수)
        :param loading_time: 적재 시간 (시뮬레이션 시간 단위, 필수)
            - 출발지에서 운송 수단에 제품을 적재하는데 소요되는 시간
            - 실제 시간과의 변환: 1.0 = 1시간
            - 예시: 0.5 = 30분, 1.0 = 1시간
        :param transport_time: 운송 시간 (시뮬레이션 시간 단위, 필수)
            - 출발지에서 도착지까지 실제 운송에 소요되는 시간
            - 거리, 운송 수단 속도, 경로에 따라 조정 가능
            - 예시: 2.0 = 2시간, 0.5 = 30분
        :param unloading_time: 하역 시간 (시뮬레이션 시간 단위, 필수)
            - 도착지에서 운송 수단에서 제품을 하역하는데 소요되는 시간
            - 하역 장비, 작업자 수에 따라 조정 가능
            - 예시: 0.5 = 30분, 1.0 = 1시간
        :param cooldown_time: 대기 시간 (시뮬레이션 시간 단위)
        :param from_location: 출발지 (버퍼 또는 공정) (적재 시 재고 감소)
        :param to_location: 도착지 (버퍼 또는 공정) (하역 시 아이템 추가)
        :param capacity: 운송 용량 (기본값: 1)
        :param failure_weight_machine: 기계 고장률 가중치 (기본값: 1.0)
        :param failure_weight_worker: 작업자 실수율 가중치 (기본값: 1.0)
        """
        # 필수 시간 매개변수 유효성 검사
        if loading_time < 0:
            raise ValueError(f"loading_time은 0 이상이어야 합니다. 입력값: {loading_time}")
        if transport_time <= 0:
            raise ValueError(f"transport_time은 0보다 큰 양수여야 합니다. 입력값: {transport_time}")
        if unloading_time < 0:
            raise ValueError(f"unloading_time은 0 이상이어야 합니다. 입력값: {unloading_time}")
        
        # BaseProcess 초기화 (자원 정보 포함)
        super().__init__(
            env=env, 
            process_id=process_id, 
            process_name=process_name,
            machines=machines, 
            workers=workers, 
            processing_time=loading_time + transport_time + unloading_time,
            failure_weight_machine=failure_weight_machine,
            failure_weight_worker=failure_weight_worker,
            input_resources=input_resources,
            output_resources=output_resources,
            resource_requirements=resource_requirements
        )
        
        # BaseProcess의 배치 처리 기능 활용 (transport_queue 대신)
        # self.transport_queue는 BaseProcess.current_batch로 대체됨
        
        # TransportProcess는 자동 출력 스토어가 필요하지 않음 - 비활성화
        if hasattr(self, 'output_store'):
            # 자동 출력 스토어를 None으로 설정하여 사용하지 않음
            self.output_store = None
            print(f"[{self.process_name}] 자동 출력 스토어 비활성화 (TransportProcess는 불필요)")
        
        # 운송 시간 구성 요소 (시뮬레이션 시간 단위)
        self.loading_time = loading_time      # 적재 시간: 출발지에서 운송 수단에 제품 적재
        self.transport_time = transport_time  # 운송 시간: 출발지에서 도착지까지 실제 운송
        self.unloading_time = unloading_time  # 하역 시간: 도착지에서 운송 수단에서 제품 하역
        self.cooldown_time = cooldown_time    # 대기 시간: 다음 운송 준비를 위한 대기
        
        # 목적지 매핑 (현실적인 재고 관리용)
        self.from_buffer = from_location      # 출발지 (버퍼 또는 공정) (적재 시 재고 감소)
        self.to_destination = to_location     # 도착지 (버퍼 또는 공정)
        self.transport_quantity = max(1, capacity)  # 운송할 수량 (최소 1)
        
        # 내부버퍼 (운송 중 제품을 임시 저장)
        self.internal_buffer = simpy.Store(env, capacity=capacity)
        self.internal_buffer_name = f"{process_name}_내부버퍼"
        
        # 운송 경로 정보 (디버깅 및 로깅용)
        from_name = getattr(from_location, 'name', str(from_location)) if from_location else "None"
        to_name = getattr(to_location, 'name', str(to_location)) if to_location else "None"
        self.route = f"{from_name} → {to_name}"  # 운송 경로 문자열
        self.transport_status = "대기"  # 운송 상태: 대기, 적재중, 운송중, 하역중
        
        # 생성자에서 운송 경로가 설정된 경우 로그 출력
        if from_location and to_location:
            destination_type = "버퍼" if hasattr(to_location, 'put') else "공정"
            print(f"[{self.process_name}] 생성자에서 운송 경로 설정:")
            print(f"  - 출발지: {from_name}")
            print(f"  - 도착지: {to_name} ({destination_type})")
            print(f"  - 운송 수량: {self.transport_quantity}개")
        
        # 운송 공정 특화 자원 설정 (인라인 처리)
        # 기본 자원 설정 (BaseProcess에서 처리됨)
        self._setup_default_resources()
        
        # 운송 대상 요구사항 추가 (운송할 제품)
        transport_target_req = ResourceRequirement(
            resource_type=ResourceType.FINISHED_PRODUCT,
            resource_name="운송대상",
            required_quantity=1.0,
            unit="개",
            is_mandatory=True
        )
        self.add_resource_requirement(transport_target_req)
        
        # 운송 수단 요구사항 추가
        transport_vehicle_req = ResourceRequirement(
            resource_type=ResourceType.TRANSPORT,
            resource_name="운송수단",
            required_quantity=1.0,
            unit="대",
            is_mandatory=True
        )
        self.add_resource_requirement(transport_vehicle_req)
        
        # BaseProcess의 고급 기능들 활용 (주석 처리된 메서드들은 제거)
        # self.apply_failure_weight_to_machines()
        # self.apply_failure_weight_to_workers()
        
        # 운송 수단 타입 확인 및 최적화
        self._optimize_for_transport_type()
        
    def _optimize_for_transport_type(self):
        """운송 수단 타입에 따른 최적화 설정"""
        # 첫 번째 운송 수단의 타입 확인
        if self.machines and hasattr(self.machines[0], 'transport_type'):
            if self.machines[0].transport_type == "conveyor":
                print(f"[{self.process_name}] 컨베이어 타입 감지 - 최적화된 운송 프로세스 적용")
                # conveyor의 경우 loading과 unloading 시간을 0으로 설정
                original_loading = self.loading_time
                original_unloading = self.unloading_time
                self.loading_time = 0.0
                self.unloading_time = 0.0
                # 총 처리 시간 재계산
                self.processing_time = self.loading_time + self.transport_time + self.unloading_time
                print(f"[{self.process_name}] 컨베이어 최적화: 적재시간 {original_loading}→0, 하역시간 {original_unloading}→0")
                print(f"[{self.process_name}] 운송시간만 사용: {self.transport_time}, 총 사이클 시간: {self.processing_time}")
    
    def is_using_conveyor(self) -> bool:
        """현재 사용 중인 운송 수단이 컨베이어인지 확인"""
        if self.machines and hasattr(self.machines[0], 'transport_type'):
            return self.machines[0].transport_type == "conveyor"
        return False
        
    def add_to_transport_queue(self, item):
        """
        운송 대기열에 아이템 추가 (BaseProcess의 배치 기능 활용)
        
        Args:
            item: 추가할 아이템
            
        Returns:
            bool: 배치에 추가 성공 여부
        """
        success = self.add_to_batch(item)
        if success:
            # input_resources 딕셔너리 기반으로 배치 크기 계산
            if isinstance(self.input_resources, dict):
                batch_size = sum(self.input_resources.values())
            else:
                batch_size = 1
            print(f"[{self.process_name}] 운송 대기열에 아이템 추가: {item} (배치: {len(self.current_batch)}/{batch_size})")
        else:
            print(f"[{self.process_name}] 배치가 가득 참. 현재 배치를 먼저 운송하세요.")
        return success
    
    def get_transport_queue_status(self):
        """
        운송 대기열 상태 조회 (BaseProcess의 배치 상태 활용)
        
        Returns:
            Dict: 운송 대기열 상태 정보
        """
        return {
            'items_in_queue': self.get_current_batch(),
            'batch_status': self.get_batch_status(),
            'is_batch_ready': self.is_batch_ready(),
            'transport_status': self.transport_status,
            'route': self.route,
            'process_info': self.get_process_info()
        }
    

    

    

    
    def set_transport_route(self, from_location, to_location, quantity: int = 1) -> 'TransportProcess':
        """
        운송 경로 설정 (현실적인 재고 관리용)
        
        생성자에서 이미 설정된 경우에도 이 메서드로 경로를 변경할 수 있습니다.
        
        Args:
            from_location: 출발지 (버퍼 또는 공정) (적재 시 재고 감소)
            to_location: 도착지 (버퍼 또는 공정) (하역 시 아이템 추가)
            quantity: 운송 용량 (기본값: 1)
            
        Returns:
            TransportProcess: 자기 자신 (메서드 체이닝용)
        """
        self.from_buffer = from_location
        self.to_destination = to_location
        self.transport_quantity = max(1, quantity)
        
        # 운송 경로 정보 업데이트
        from_name = getattr(from_location, 'name', str(from_location)) if from_location else "None"
        to_name = getattr(to_location, 'name', str(to_location)) if to_location else "None"
        self.route = f"{from_name} → {to_name}"
        
        # 도착지 타입 확인
        destination_type = "버퍼" if hasattr(to_location, 'put') else "공정"
        destination_name = getattr(to_location, 'name', str(to_location))
        
        print(f"[{self.process_name}] 운송 경로 설정 완료:")
        print(f"  - 출발지: {from_name}")
        print(f"  - 도착지: {destination_name} ({destination_type})")
        print(f"  - 운송 수량: {self.transport_quantity}개")
        
        return self
    
    def set_transport_buffers(self, from_location, to_location, quantity: int = 1) -> 'TransportProcess':
        """
        운송 버퍼 설정 (하위 호환성용 - 버퍼 간 운송)
        
        Args:
            from_location: 출발지 (버퍼 또는 공정) (적재 시 재고 감소)
            to_location: 도착지 (버퍼 또는 공정) (하역 시 아이템 추가)
            quantity: 운송 용량 (기본값: 1)
            
        Returns:
            TransportProcess: 자기 자신 (메서드 체이닝용)
        """
        return self.set_transport_route(from_location, to_location, quantity)
    
    
    # ========== 운송 특화 출하품 Transport 관리 ==========
    
    def set_transport_batch_capacity(self, capacity: int) -> 'TransportProcess':
        """
        운송 배치 용량 설정 (BaseProcess 기능 활용)
        
        Args:
            capacity: 운송 배치 용량
            
        Returns:
            TransportProcess: 자기 자신 (메서드 체이닝용)
        """
        # set_batch_size 메서드가 제거되었으므로 직접 처리
        # input_resources 딕셔너리 기반으로 배치 크기 설정
        if isinstance(self.input_resources, dict):
            # 기존 딕셔너리 값들을 capacity로 조정
            for key in self.input_resources:
                self.input_resources[key] = capacity
        else:
            # 딕셔너리가 아닌 경우 기본 딕셔너리 생성
            self.input_resources = {"운송물품": capacity}
        
        # 출력 스토어 용량도 동기화
        if self.output_store:
            self.output_store = simpy.Store(self.env, capacity=capacity)
        
        print(f"[{self.process_name}] 운송 배치 용량 설정: {capacity}")
        return self
    
    def execute_transport_delivery(self, count: int = None) -> int:
        """
        운송 배치의 제품들을 목적지로 배송 (BaseProcess 기능 활용)
        
        Args:
            count: 배송할 제품 수 (None이면 모든 제품)
            
        Returns:
            int: 실제로 배송된 제품 수
        """
        delivered = self.transport_output_items(count)
        print(f"[{self.process_name}] 운송 배송 완료: {delivered}개")
        return delivered
    
        
    def set_route(self, route: str):
        """운송 경로 설정"""
        self.route = route
        print(f"[{self.process_name}] 운송 경로 설정: {route}")
        
    def start_transport(self):
        """운송 시작"""
        print(f"[{self.process_name}] 운송 시작")
        
        
        
    def process_logic(self, input_data: Any = None) -> Generator[simpy.Event, None, Any]:
        """
        운송 공정의 핵심 로직 (SimPy generator 방식) - 현실적인 재고 관리
        
        Args:
            input_data: 입력 데이터 (운송할 제품 정보 + ResourceManager 정보)
            
        Yields:
            simpy.Event: SimPy 이벤트들
            
        Returns:
            Any: 운송된 제품
        """
        print(f"[시간 {self.env.now:.1f}] {self.process_name} 운송 로직 시작")
        
        # input_data에서 ResourceManager와 allocation_id 정보 추출
        resource_manager = None
        original_allocation_id = None
        requester_id = None
        
        if input_data and isinstance(input_data, dict):
            resource_manager = input_data.get('resource_manager')
            original_allocation_id = input_data.get('original_allocation_id')
            requester_id = input_data.get('requester_id')
        
        # 운송할 아이템들 (적재 시점에 버퍼에서 가져옴)
        transported_items = []
        
        # 컨베이어 타입인지 확인
        if self.is_using_conveyor():
            print(f"[시간 {self.env.now:.1f}] {self.process_name} 컨베이어 운송 모드 - 두 단계로 분리")
            
            # 1. 컨베이어 적재 단계 (transport_time의 절반)
            loading_time = self.transport_time / 2
            print(f"[시간 {self.env.now:.1f}] {self.process_name} 컨베이어 적재 중... (소요시간: {loading_time:.1f})")
            yield self.env.timeout(loading_time)
            
            # 🚛 컨베이어 적재 완료 시점에 ResourceManager에게 알림 전송
            print(f"[시간 {self.env.now:.1f}] {self.process_name} ✅ 컨베이어 적재 완료! ResourceManager에게 적재 완료 알림 전송")
            if resource_manager and original_allocation_id and requester_id:
                print(f"[시간 {self.env.now:.1f}] {self.process_name} → ResourceManager: 컨베이어 적재 완료 알림 (요청자: {requester_id})")
                resource_manager._notify_transport_completion(original_allocation_id, requester_id, success=True, stage="loading_complete")
            else:
                print(f"[시간 {self.env.now:.1f}] {self.process_name} ⚠️ 컨베이어 적재 완료 알림 생략 (필요한 정보 부족)")
            
            # 2. 컨베이어 운송 단계 (transport_time의 절반)
            transport_time = self.transport_time / 2
            print(f"[시간 {self.env.now:.1f}] {self.process_name} 컨베이어 운송 중... (소요시간: {transport_time:.1f})")
            yield self.env.timeout(transport_time)
            
            # 🚛 컨베이어 운송 완료 시점에 ResourceManager에게 알림 전송
            print(f"[시간 {self.env.now:.1f}] {self.process_name} ✅ 컨베이어 운송 완료! ResourceManager에게 운송 완료 알림 전송")
            if resource_manager and original_allocation_id and requester_id:
                print(f"[시간 {self.env.now:.1f}] {self.process_name} → ResourceManager: 컨베이어 운송 완료 알림 (요청자: {requester_id})")
                resource_manager._notify_transport_completion(original_allocation_id, requester_id, success=True, stage="unloading_complete")
            else:
                print(f"[시간 {self.env.now:.1f}] {self.process_name} ⚠️ 컨베이어 운송 완료 알림 생략 (필요한 정보 부족)")
                
        else:
            print(f"[시간 {self.env.now:.1f}] {self.process_name} 일반 운송 모드 - 전체 프로세스 사용")
            
            # 1. 적재 단계 (loading_time) - 🎯 from_buffer → 내부버퍼로 제품 이동
            if self.loading_time > 0:
                print(f"[시간 {self.env.now:.1f}] {self.process_name} 적재 시작...")
                
                # 버퍼가 설정된 경우 실제로 재고를 가져와서 내부버퍼에 저장
                if self.from_buffer is not None:
                    print(f"[시간 {self.env.now:.1f}] {self.process_name} {self.from_buffer.resource_name}에서 {self.transport_quantity}개 적재 중...")
                    
                    # from_buffer에서 아이템들을 가져와서 내부버퍼에 저장
                    for i in range(self.transport_quantity):
                        item = yield from self.from_buffer.get()  # 🎯 출발지 버퍼에서 재고 감소!
                        yield from self.internal_buffer.put(item)  # 🎯 내부버퍼에 저장!
                        transported_items.append(item)
                        print(f"[시간 {self.env.now:.1f}] {self.process_name} {self.from_buffer.resource_name} → {self.internal_buffer_name}: 아이템 {i+1}개 이동 완료")
                    
                    print(f"[시간 {self.env.now:.1f}] {self.process_name} 적재 완료: {len(transported_items)}개 (내부버퍼에 저장됨)")
                else:
                    print(f"[시간 {self.env.now:.1f}] {self.process_name} 출발지 버퍼가 설정되지 않음 - 가상 적재")
                
                # 적재 시간 소요
                yield self.env.timeout(self.loading_time)
            
            # 🚛 적재 완료 시점에 ResourceManager에게 알림 전송
            print(f"[시간 {self.env.now:.1f}] {self.process_name} ✅ 적재 완료! ResourceManager에게 적재 완료 알림 전송")
            if resource_manager and original_allocation_id and requester_id:
                print(f"[시간 {self.env.now:.1f}] {self.process_name} → ResourceManager: 적재 완료 알림 (요청자: {requester_id})")
                resource_manager._notify_transport_completion(original_allocation_id, requester_id, success=True, stage="loading_complete")
            else:
                print(f"[시간 {self.env.now:.1f}] {self.process_name} ⚠️ 적재 완료 알림 생략 (필요한 정보 부족)")
            
            # 2. 운송 단계 (transport_time) - 백그라운드에서 계속 진행
            print(f"[시간 {self.env.now:.1f}] {self.process_name} 운송 중... (소요시간: {self.transport_time:.1f})")
            yield self.env.timeout(self.transport_time)
            
            # 3. 하역 단계 (unloading_time) - 🎯 내부버퍼 → to_destination으로 제품 이동
            if self.unloading_time > 0:
                print(f"[시간 {self.env.now:.1f}] {self.process_name} 하역 시작...")
                
                # 목적지가 설정된 경우 실제로 하역 처리
                if self.to_destination is not None and transported_items:
                    destination_name = getattr(self.to_destination, 'name', str(self.to_destination))
                    
                    print(f"[시간 {self.env.now:.1f}] {self.process_name} {self.internal_buffer_name}에서 {destination_name}으로 {len(transported_items)}개 하역 중...")
                    
                    # 내부버퍼에서 아이템들을 가져와서 목적지에 추가
                    for i in range(len(transported_items)):
                        try:
                            item = yield from self.internal_buffer.get()  # 🎯 내부버퍼에서 제거!
                            yield from self.to_destination.put(item)  # 🎯 목적지에 추가!
                            print(f"[시간 {self.env.now:.1f}] {self.process_name} {self.internal_buffer_name} → {destination_name}: 아이템 {i+1}개 하역 완료")
                        except Exception as e:
                            print(f"[시간 {self.env.now:.1f}] {self.process_name} {self.internal_buffer_name} → {destination_name}: 아이템 {i+1}개 하역 실패: {e}")
                    
                    print(f"[시간 {self.env.now:.1f}] {self.process_name} 하역 완료: {len(transported_items)}개 (내부버퍼에서 목적지로 이동)")
                else:
                    print(f"[시간 {self.env.now:.1f}] {self.process_name} 목적지가 설정되지 않거나 운송 아이템 없음 - 가상 하역")
                
                # 하역 시간 소요
                yield self.env.timeout(self.unloading_time)
            
            # 🚛 하역 완료 시점에 ResourceManager에게 알림 전송
            print(f"[시간 {self.env.now:.1f}] {self.process_name} ✅ 하역 완료! ResourceManager에게 하역 완료 알림 전송")
            if resource_manager and original_allocation_id and requester_id:
                print(f"[시간 {self.env.now:.1f}] {self.process_name} → ResourceManager: 하역 완료 알림 (요청자: {requester_id})")
                resource_manager._notify_transport_completion(original_allocation_id, requester_id, success=True, stage="unloading_complete")
            else:
                print(f"[시간 {self.env.now:.1f}] {self.process_name} ⚠️ 하역 완료 알림 생략 (필요한 정보 부족)")
            
            # 4. 대기 단계 (cooldown_time) - 다음 운송 준비
            if self.cooldown_time > 0:
                print(f"[시간 {self.env.now:.1f}] {self.process_name} 대기 중... (소요시간: {self.cooldown_time:.1f})")
                yield self.env.timeout(self.cooldown_time)
        
        print(f"[시간 {self.env.now:.1f}] {self.process_name} 운송 로직 완료")
        
        return transported_items if transported_items else input_data  # 운송된 자원 반환
    
    def enable_auto_transport(self, enable: bool = True):
        """
        자동 Transport 기능 활성화/비활성화
        
        Args:
            enable: 활성화 여부
        """
        # TransportProcess 레벨에서 자동 운송 설정 관리
        if not hasattr(self, 'auto_transport_enabled'):
            self.auto_transport_enabled = True  # 기본값
        
        self.auto_transport_enabled = enable
        print(f"[{self.process_name}] 자동 Transport: {'활성화' if enable else '비활성화'}")
        return True
    
    def get_internal_buffer_status(self) -> Dict[str, Any]:
        """
        내부버퍼 상태 조회
        
        Returns:
            Dict: 내부버퍼 상태 정보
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
    
    def get_transport_status(self) -> Dict[str, Any]:
        """
        Transport 관련 상태 조회
        
        Returns:
            Dict: Transport 상태 정보
        """
        # 현재 운송 대기열 상태
        queue_status = self.get_transport_queue_status()
        
        # 내부버퍼 상태
        internal_buffer_status = self.get_internal_buffer_status()
        
        # 자동 운송 활성화 상태
        auto_enabled = getattr(self, 'auto_transport_enabled', True)
        
        # 컨베이어 사용 여부
        is_conveyor = self.is_using_conveyor()
        
        return {
            'process_id': self.process_id,
            'process_name': self.process_name,
            'auto_transport_enabled': auto_enabled,
            'transport_status': self.transport_status,
            'route': self.route,
            'is_conveyor': is_conveyor,
            'timing': {
                'loading_time': self.loading_time,
                'transport_time': self.transport_time,
                'unloading_time': self.unloading_time,
                'cooldown_time': self.cooldown_time,
                'total_cycle_time': self.processing_time
            },
            'queue_info': {
                'items_in_queue': len(queue_status['items_in_queue']),
                'batch_ready': queue_status['is_batch_ready'],
                'batch_status': queue_status['batch_status']
            },
            'internal_buffer': internal_buffer_status,
            'transport_mode': 'conveyor_optimized' if is_conveyor else 'full_process'
        }
    
    def set_transport_settings(self, loading_time: float = None, transport_time: float = None, 
                              unloading_time: float = None, cooldown_time: float = None, 
                              route: str = None):
        """
        운송 설정 변경
        
        Args:
            loading_time: 적재 시간 (선택적)
            transport_time: 운송 시간 (선택적)
            unloading_time: 하역 시간 (선택적)
            cooldown_time: 대기 시간 (선택적)
            route: 운송 경로 (선택적)
        """
        if loading_time is not None:
            if loading_time <= 0:
                raise ValueError("loading_time은 0보다 큰 양수여야 합니다.")
            self.loading_time = loading_time
            
        if transport_time is not None:
            if transport_time <= 0:
                raise ValueError("transport_time은 0보다 큰 양수여야 합니다.")
            self.transport_time = transport_time
            
        if unloading_time is not None:
            if unloading_time <= 0:
                raise ValueError("unloading_time은 0보다 큰 양수여야 합니다.")
            self.unloading_time = unloading_time
            
        if cooldown_time is not None:
            if cooldown_time >= 0:  # cooldown_time은 0 이상이면 됨
                self.cooldown_time = cooldown_time
        
        if route is not None:
            self.route = route
        
        # 총 처리 시간 재계산
        self.processing_time = self.loading_time + self.transport_time + self.unloading_time
        
        print(f"[{self.process_name}] Transport 설정 업데이트 완료")
        print(f"  - 적재: {self.loading_time}시간, 운송: {self.transport_time}시간")
        print(f"  - 하역: {self.unloading_time}시간, 대기: {self.cooldown_time}시간")
        print(f"  - 총 사이클 시간: {self.processing_time}시간")
        if route:
            print(f"  - 경로: {self.route}")
    
    def get_transport_performance_metrics(self) -> Dict[str, Any]:
        """
        운송 성능 메트릭 조회
        
        Returns:
            Dict: 운송 성능 정보
        """
        # BaseProcess의 통계 기능 활용
        process_info = self.get_process_info()
        
        return {
            'transport_process_id': self.process_id,
            'efficiency_metrics': {
                'loading_efficiency': self.loading_time / self.processing_time * 100,
                'transport_efficiency': self.transport_time / self.processing_time * 100,
                'unloading_efficiency': self.unloading_time / self.processing_time * 100,
                'cooldown_ratio': self.cooldown_time / self.processing_time * 100
            },
            'cycle_info': {
                'total_cycle_time': self.processing_time,
                'active_transport_time': self.loading_time + self.transport_time + self.unloading_time,
                'idle_time': self.cooldown_time
            },
            'internal_buffer_metrics': self.get_internal_buffer_status(),
            'process_statistics': process_info
        }
    
    def clear_internal_buffer(self) -> int:
        """
        내부버퍼의 모든 아이템 제거
        
        Returns:
            int: 제거된 아이템 수
        """
        removed_count = len(self.internal_buffer.items)
        self.internal_buffer.items.clear()
        print(f"[{self.process_name}] 내부버퍼 비우기 완료: {removed_count}개 제거")
        return removed_count
    
    def get_internal_buffer_items(self) -> List[Any]:
        """
        내부버퍼의 현재 아이템 목록 조회
        
        Returns:
            List[Any]: 내부버퍼에 있는 아이템들
        """
        return list(self.internal_buffer.items)
