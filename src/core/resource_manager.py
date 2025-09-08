"""
SimPy 기반 고급 자원 관리 모듈
자원 경합, 예약, 스케줄링, 우선순위 기반 할당 등을 지원하는 고급 자원 관리 시스템
"""

import simpy
from typing import Dict, List, Optional, Set, Tuple, Callable, Any, Generator
from enum import Enum
import uuid

from src.Resource.resource_base import Resource, ResourceType, ResourceRequirement


class ResourceStatus(Enum):
    """자원 상태 열거형"""
    AVAILABLE = "available"      # 사용 가능
    RESERVED = "reserved"        # 예약됨
    IN_USE = "in_use"           # 사용 중
    MAINTENANCE = "maintenance"  # 유지보수 중
    UNAVAILABLE = "unavailable" # 사용 불가


class ResourceManager:
    """SimPy 기반 자원 관리자 클래스"""
    
    def __init__(self, env: simpy.Environment):
        """
        자원 관리자 초기화
        
        Args:
            env: SimPy 환경 객체
        """
        self.env = env
        
        # 자원 관리 (자원 타입별로 분류하여 관리)
        self.products: Dict[str, Any] = {}              # Product 자원들
        self.product_template: Dict[str, str] = {}      # Product 템플릿
        self.buffers: Dict[str, simpy.Store] = {}       # Buffer 자원들 (SimPy Store)
        self.machines: Dict[str, simpy.Resource] = {}   # Machine 자원들 (SimPy Resource)
        self.transports: Dict[str, simpy.Resource] = {} # Transport 자원들 (SimPy Resource)
        self.workers: Dict[str, simpy.Resource] = {}    # Worker 자원들 (SimPy Resource)
        self.resource_metadata: Dict[str, Dict[str, Any]] = {}
        self.resource_status: Dict[str, ResourceStatus] = {}
        

        # Transport 완료 이벤트 관리 시스템
        self.transport_completion_events: Dict[str, simpy.Event] = {}  # allocation_id -> Event 매핑
        self.transport_requester_map: Dict[str, str] = {}  # allocation_id -> requester_id 매핑
        
        
        # TransportProcess 관리
        self.transport_processes: Dict[str, Any] = {}  # transport_id -> TransportProcess 매핑
        self.transport_queue: List[Dict[str, Any]] = []  # 운송 요청 대기열
        
        
    def register_resource(self, resource_id: str = None, capacity: int = 1, resource_type: ResourceType = None, product_instance=None, **metadata):
        """
        자원을 등록합니다. 자원 타입에 따라 적절한 컬렉션에 등록됩니다.
        
        Args:
            resource_id: 자원 ID (필수)
            capacity: 자원 용량
            resource_type: 자원 타입
            product_instance: Product 인스턴스 (Product 타입인 경우)
            **metadata: 추가 메타데이터
        """
        # resource_id가 없으면 에러 발생
        if resource_id is None:
            raise ValueError("register_resource: resource_id는 필수입니다.")
        # 자원 타입에 따라 적절한 컬렉션에 등록
        if resource_type == ResourceType.BUFFER:
            # Buffer: SimPy Store로 등록
            self.buffers[resource_id] = simpy.Store(self.env, capacity=capacity)
            print(f"[시간 {self.env.now:.1f}] Buffer 자원 등록: {resource_id} (용량: {capacity})")
        # Product 타입은 register_resource에서 처리하지 않음
        elif resource_type == ResourceType.TRANSPORT:
            # Transport: SimPy Resource로 등록
            self.transports[resource_id] = simpy.Resource(self.env, capacity=capacity)
            print(f"[시간 {self.env.now:.1f}] Transport 자원 등록: {resource_id} (용량: {capacity})")
        elif resource_type == ResourceType.MACHINE:
            # Machine: SimPy Resource로 등록
            self.machines[resource_id] = simpy.Resource(self.env, capacity=capacity)
            print(f"[시간 {self.env.now:.1f}] Machine 자원 등록: {resource_id} (용량: {capacity})")
        elif resource_type == ResourceType.WORKER:
            # Worker: SimPy Resource로 등록
            self.workers[resource_id] = simpy.Resource(self.env, capacity=capacity)
            print(f"[시간 {self.env.now:.1f}] Worker 자원 등록: {resource_id} (용량: {capacity})")
        else:
            print(f"[시간 {self.env.now:.1f}] 알 수 없는 자원 타입: {resource_type}")
            return
        
        self.resource_metadata[resource_id] = {
            'capacity': capacity,
            'type': resource_type,
            **metadata
        }
        
        # transport, machine, worker 타입에만 ResourceStatus.AVAILABLE 설정
        if resource_type in [ResourceType.TRANSPORT, ResourceType.MACHINE, ResourceType.WORKER]:
            self.resource_status[resource_id] = ResourceStatus.AVAILABLE
        
    def register_product_template(self, product_name: str, product_instance=None):
        """
        Product 이름을 등록하고 Product 인스턴스를 저장합니다.
        
        Args:
            product_id: Product ID
            product_name: Product 이름 
            product_instance: Product 인스턴스 (템플릿으로 사용, 필수)
        """
        # product_instance가 없으면 오류 발생
        if product_instance is None:
            raise ValueError(f"register_product_template: product_instance는 필수입니다. (product_name: {product_name})")
        
        # Product 이름 매핑 저장 (product_template에만 저장)
        self.product_template[product_name] = product_instance
        
        print(f"[시간 {self.env.now:.1f}] Product 템플릿 등록: {product_name}")
        
    def register_transport_process(self, transport_id: str, transport_process):
        """
        TransportProcess를 ResourceManager에 등록
        
        Args:
            transport_id: Transport 식별자
            transport_process: TransportProcess 인스턴스
        """
        self.transport_processes[transport_id] = transport_process
        print(f"[시간 {self.env.now:.1f}] TransportProcess 등록: {transport_id} (프로세스 ID: {transport_process.process_id})")
        
    def get_all_resource_status(self) -> Dict[str, Dict[str, Any]]:
        """
        모든 자원의 상태 반환 (모든 자원 타입 포함)
        
        Returns:
            Dict[str, Dict[str, Any]]: 자원별 상태 정보
        """
        status = {}
        
        
        # Buffer 자원들
        for resource_id in self.buffers:
            store = self.buffers[resource_id]
            metadata = self.resource_metadata[resource_id]
            
            status[resource_id] = {
                'resource_id': resource_id,
                'resource_type': 'Buffer',
                'capacity': metadata['capacity'],
                'current_items': len(store.items),
                'available_space': metadata['capacity'] - len(store.items),
                'metadata': metadata
            }
        
        # Transport 자원들
        for resource_id in self.transports:
            resource = self.transports[resource_id]
            metadata = self.resource_metadata[resource_id]
            
            status[resource_id] = {
                'resource_id': resource_id,
                'resource_type': 'Transport',
                'status': self.resource_status[resource_id].value,
                'capacity': metadata['capacity'],
                'current_users': len(resource.users),
                'queue_length': len(resource.queue),
                'metadata': metadata
            }
        
        # Machine 자원들
        for resource_id in self.machines:
            resource = self.machines[resource_id]
            metadata = self.resource_metadata[resource_id]
            
            status[resource_id] = {
                'resource_id': resource_id,
                'resource_type': 'Machine',
                'status': self.resource_status[resource_id].value,
                'capacity': metadata['capacity'],
                'current_users': len(resource.users),
                'queue_length': len(resource.queue),
                'metadata': metadata
            }
        
        # Worker 자원들
        for resource_id in self.workers:
            resource = self.workers[resource_id]
            metadata = self.resource_metadata[resource_id]
            
            status[resource_id] = {
                'resource_id': resource_id,
                'resource_type': 'Worker',
                'status': self.resource_status[resource_id].value,
                'capacity': metadata['capacity'],
                'current_users': len(resource.users),
                'queue_length': len(resource.queue),
                'metadata': metadata
            }
            
        return status
        
    def get_resource_status(self, resource_id: str = None):
        """
        자원 상태 조회 (모든 자원 타입 지원)
        
        Args:
            resource_id: 특정 자원 ID (None이면 모든 자원)
            
        Returns:
            Dict: 자원 상태 정보
        """
        if resource_id:
            # 자원 타입별로 확인
            if resource_id in self.transports:
                resource = self.transports[resource_id]
                return {
                    'resource_id': resource_id,
                    'resource_type': 'Transport',
                    'status': self.resource_status[resource_id],
                    'capacity': resource.capacity,
                    'in_use': resource.count,
                    'available': resource.capacity - resource.count,
                    'queue_length': len(resource.queue),
                    'metadata': self.resource_metadata.get(resource_id, {})
                }
            elif resource_id in self.machines:
                resource = self.machines[resource_id]
                return {
                    'resource_id': resource_id,
                    'resource_type': 'Machine',
                    'status': self.resource_status[resource_id],
                    'capacity': resource.capacity,
                    'in_use': resource.count,
                    'available': resource.capacity - resource.count,
                    'queue_length': len(resource.queue),
                    'metadata': self.resource_metadata.get(resource_id, {})
                }
            elif resource_id in self.workers:
                resource = self.workers[resource_id]
                return {
                    'resource_id': resource_id,
                    'resource_type': 'Worker',
                    'status': self.resource_status[resource_id],
                    'capacity': resource.capacity,
                    'in_use': resource.count,
                    'available': resource.capacity - resource.count,
                    'queue_length': len(resource.queue),
                    'metadata': self.resource_metadata.get(resource_id, {})
                }
            elif resource_id in self.buffers:
                store = self.buffers[resource_id]
                return {
                    'resource_id': resource_id,
                    'resource_type': 'Buffer',
                    'status': self.resource_status[resource_id],
                    'capacity': store.capacity,
                    'current_items': len(store.items),
                    'available_space': store.capacity - len(store.items),
                    'metadata': self.resource_metadata.get(resource_id, {})
                }
            else:
                return {'error': f'Resource {resource_id} not found'}
        else:
            # 모든 자원 상태 반환
            return self.get_all_resource_status()
    
    def get_transport_status(self) -> Dict[str, Any]:
        """
        Transport 관리 상태 조회
        
        Returns:
            Dict: Transport 관리 상태 정보
        """
        transport_info = {}
        for transport_id, transport_process in self.transport_processes.items():
            transport_info[transport_id] = {
                'process_id': transport_process.process_id,
                'process_name': transport_process.process_name,
                'status': getattr(transport_process, 'transport_status', 'unknown'),
                'route': getattr(transport_process, 'route', None)
            }
        
        return {
            'registered_transports': len(self.transport_processes),
            'transport_queue_length': len(self.transport_queue),
            'transport_processes': transport_info,
            'transport_resource_status': {tid: self.get_resource_status(tid) for tid in self.transports.keys()}
        }
    
    def request_transport(self, process_id: str, priority: int = 7) -> Optional[simpy.Event]:
        """
        process_id 기반 운송 요청 (단순화된 버전)
        
        Args:
            process_id: 요청하는 process의 ID (process_id.output_store → process_id.input_store)
            priority: 우선순위 (기본값: 7)
            
        Returns:
            Optional[simpy.Event]: 운송 완료 이벤트 (실패 시 None)
        """
        try:
            print(f"[시간 {self.env.now:.1f}] ResourceManager: {process_id}로부터 운송 요청 접수")
            
            # 고유한 allocation_id 생성
            allocation_id = f"transport_{process_id}_{self.env.now}_{uuid.uuid4().hex[:8]}"
            
            # 완료 이벤트 생성
            completion_event = self.env.event()
            self.transport_completion_events[allocation_id] = completion_event
            self.transport_requester_map[allocation_id] = process_id
            
            print(f"[시간 {self.env.now:.1f}] ResourceManager: 운송 완료 이벤트 생성 (할당 ID: {allocation_id})")
            
            # 운송 요청을 비동기적으로 처리하기 위해 프로세스 시작
            self.env.process(self._process_transport_request_by_process_id(process_id, priority, allocation_id))
            
            return completion_event
            
        except Exception as e:
            print(f"[시간 {self.env.now:.1f}] ResourceManager: 운송 요청 접수 실패 - {e}")
            return None
    
    def _process_transport_request_by_process_id(self, process_id: str, priority: int, allocation_id: str) -> Generator[simpy.Event, None, None]:
        """
        process_id 기반 운송 요청을 백그라운드에서 처리하는 내부 메서드
        
        Args:
            process_id: 요청하는 process의 ID
            priority: 우선순위
            allocation_id: 할당 ID
            
        Yields:
            simpy.Event: SimPy 이벤트들
        """
        try:
            print(f"[시간 {self.env.now:.1f}] ResourceManager: {process_id} 운송 요청 처리 시작 (할당 ID: {allocation_id})")
            
            # 1. process_id 기반으로 적절한 transport_process 찾기
            transport_process = self._find_transport_process_by_process_id(process_id)
            
            if not transport_process:
                print(f"[시간 {self.env.now:.1f}] ResourceManager: {process_id}에 대한 적절한 transport_process를 찾을 수 없음")
                self._notify_transport_completion(allocation_id, process_id, success=False)
                return
            
            # 2. transport_process를 이행할 수 있는 transport 할당
            transport_id = self._allocate_transport_for_process(transport_process)
            
            if not transport_id:
                print(f"[시간 {self.env.now:.1f}] ResourceManager: {process_id}에 대한 transport 할당 실패")
                self._notify_transport_completion(allocation_id, process_id, success=False)
                return
            
            print(f"[시간 {self.env.now:.1f}] ResourceManager: {process_id} 운송 할당 성공 (transport_id: {transport_id})")
            
            # 3. transport_process 실행
            print(f"[시간 {self.env.now:.1f}] ResourceManager: {process_id} transport_process 실행 시작")
            
            # ResourceManager 정보와 allocation_id를 transport_process에 전달
            transport_input_data = {
                'resource_manager': self,
                'original_allocation_id': allocation_id,
                'requester_id': process_id
            }
            
            # transport_process의 process_logic 실행
            try:
                yield from transport_process.process_logic(transport_input_data)
                print(f"[시간 {self.env.now:.1f}] ResourceManager: {process_id} transport_process 실행 완료")
            except Exception as transport_error:
                print(f"[시간 {self.env.now:.1f}] ResourceManager: {process_id} transport_process 실행 중 오류 - {transport_error}")
                self._notify_transport_completion(allocation_id, process_id, success=False)
                return
                
        except Exception as e:
            print(f"[시간 {self.env.now:.1f}] ResourceManager: {process_id} 운송 요청 처리 중 오류 - {e}")
            self._notify_transport_completion(allocation_id, process_id, success=False)
    
    def _find_transport_process_by_process_id(self, process_id: str) -> Optional[Any]:
        """
        process_id 기반으로 적절한 transport_process 찾기
        
        Args:
            process_id: 요청하는 process의 ID
            
        Returns:
            Optional[Any]: 적절한 transport_process 또는 None
        """
        print(f"[시간 {self.env.now:.1f}] ResourceManager: {process_id}에 대한 transport_process 검색 중...")
        
        # 등록된 transport_process들 중에서 매칭되는 것 찾기
        for transport_id, transport_process in self.transport_processes.items():
            print(f"[시간 {self.env.now:.1f}] ResourceManager: transport_process {transport_id} 검사 중...")
            
            # transport_process의 from_buffer와 to_destination 확인
            if (hasattr(transport_process, 'from_buffer') and 
                hasattr(transport_process, 'to_destination')):
                
                from_buffer = transport_process.from_buffer
                to_destination = transport_process.to_destination
                
                print(f"  - from_buffer: {from_buffer}")
                print(f"  - to_destination: {to_destination}")
                
                # from_buffer와 to_destination이 모두 설정되어 있는 경우
                if from_buffer and to_destination:
                    # Buffer 객체의 resource_name 또는 name 속성 확인
                    from_name = None
                    to_name = None
                    
                    if hasattr(from_buffer, 'resource_name'):
                        from_name = from_buffer.resource_name
                    elif hasattr(from_buffer, 'name'):
                        from_name = from_buffer.name
                    
                    if hasattr(to_destination, 'resource_name'):
                        to_name = to_destination.resource_name
                    elif hasattr(to_destination, 'name'):
                        to_name = to_destination.name
                    
                    print(f"  - from_name: {from_name}")
                    print(f"  - to_name: {to_name}")
                    
                    # process_id와 매칭되는지 확인 (간단한 매칭 로직)
                    if from_name and to_name:
                        # process_id가 포함된 이름인지 확인 (더 유연한 매칭)
                        from_matches = process_id in from_name or process_id in str(from_buffer)
                        to_matches = process_id in to_name or process_id in str(to_destination)
                        
                        if from_matches or to_matches:
                            print(f"[시간 {self.env.now:.1f}] ResourceManager: 버퍼 이름 매칭된 transport_process 발견: {transport_id}")
                            print(f"  - from_matches: {from_matches}, to_matches: {to_matches}")
                            return transport_process
        
        print(f"[시간 {self.env.now:.1f}] ResourceManager: {process_id}에 대한 적절한 transport_process를 찾을 수 없음")
        return None
    
    def _allocate_transport_for_process(self, transport_process: Any) -> Optional[str]:
        """
        transport_process를 이행할 수 있는 transport 할당
        
        Args:
            transport_process: 할당할 transport_process
            
        Returns:
            Optional[str]: 할당된 transport_id 또는 None
        """
        print(f"[시간 {self.env.now:.1f}] ResourceManager: transport_process에 대한 transport 할당 시도")
        
        # transport_process의 transportable_products 확인
        transportable_products = getattr(transport_process, 'transportable_products', None)
        if not transportable_products:
            # transport_process의 input_resources에서 추출
            if hasattr(transport_process, 'input_resources') and isinstance(transport_process.input_resources, dict):
                transportable_products = list(transport_process.input_resources.keys())
            else:
                # 기본값으로 빈 리스트 사용 (모든 transport가 모든 제품을 운송할 수 있다고 가정)
                transportable_products = []
                print(f"[시간 {self.env.now:.1f}] ResourceManager: transportable_products 정보를 찾을 수 없음, 기본값 사용")
        
        print(f"[시간 {self.env.now:.1f}] ResourceManager: transportable_products: {transportable_products}")
        
        # 사용 가능한 transport들 중에서 매칭되는 것 찾기
        for transport_id, transport_resource in self.transports.items():
            # transport의 metadata에서 transportable_products 확인
            transport_metadata = self.resource_metadata.get(transport_id, {})
            transport_capabilities = transport_metadata.get('transportable_products', [])
            
            print(f"[시간 {self.env.now:.1f}] ResourceManager: transport {transport_id} 검사 중...")
            print(f"  - transport_capabilities: {transport_capabilities}")
            
            # transportable_products가 비어있거나 겹치는지 확인
            if not transportable_products or not transport_capabilities:
                # 기본 매칭: transportable_products가 비어있으면 모든 transport 사용 가능
                print(f"[시간 {self.env.now:.1f}] ResourceManager: 기본 매칭으로 transport 발견: {transport_id}")
                return transport_id
            elif any(product in transport_capabilities for product in transportable_products):
                print(f"[시간 {self.env.now:.1f}] ResourceManager: 매칭된 transport 발견: {transport_id}")
                print(f"  - transport_capabilities: {transport_capabilities}")
                print(f"  - transportable_products: {transportable_products}")
                return transport_id
        
        print(f"[시간 {self.env.now:.1f}] ResourceManager: 적절한 transport를 찾을 수 없음")
        return None
    
    def _notify_transport_completion(self, allocation_id: str, requester_id: str, success: bool = True, stage: str = "complete"):
        """
        운송 완료 알림
        
        Args:
            allocation_id: 할당 ID
            requester_id: 요청자 ID
            success: 성공 여부
            stage: 완료 단계 ("loading_complete", "unloading_complete", "loading_and_unloading_complete", "complete")
        """
        if allocation_id in self.transport_completion_events:
            completion_event = self.transport_completion_events[allocation_id]
            
            # 적재 완료 시점에만 알림 전송 (공정 재개를 위해)
            if stage == "loading_complete":
                # SimPy Event는 succeed(value)로 값을 전달해야 함
                completion_event.succeed({
                    'allocation_id': allocation_id,
                    'requester_id': requester_id, 
                    'success': success,
                    'stage': stage,
                    'completion_time': self.env.now
                })
                
                print(f"[시간 {self.env.now:.1f}] ResourceManager: ✅ {requester_id} 적재 완료 알림 전송 - 공정 재개 가능!")
                
                # 적재 완료 알림 후 즉시 정리 (공정이 재개되므로)
                del self.transport_completion_events[allocation_id]
                if allocation_id in self.transport_requester_map:
                    del self.transport_requester_map[allocation_id]
                    
            elif stage == "unloading_complete":
                # 하역 완료는 로그만 출력 (이미 이벤트가 처리되었으므로)
                print(f"[시간 {self.env.now:.1f}] ResourceManager: ✅ {requester_id} 하역 완료 (백그라운드 완료)")
                
            else:
                # 기타 완료 단계
                if not completion_event.processed:  # 이벤트가 아직 처리되지 않은 경우만
                    completion_event.succeed({
                        'allocation_id': allocation_id,
                        'requester_id': requester_id, 
                        'success': success,
                        'stage': stage,
                        'completion_time': self.env.now
                    })
                    
                    print(f"[시간 {self.env.now:.1f}] ResourceManager: {requester_id} 운송 완료 알림 전송 (성공: {success}, 단계: {stage})")
                    
                    # 정리
                    del self.transport_completion_events[allocation_id]
                    if allocation_id in self.transport_requester_map:
                        del self.transport_requester_map[allocation_id]
                else:
                    print(f"[시간 {self.env.now:.1f}] ResourceManager: {requester_id} {stage} 완료 (이미 알림 처리됨)")
        else:
            print(f"[시간 {self.env.now:.1f}] ResourceManager: 완료 이벤트를 찾을 수 없음 (할당 ID: {allocation_id})")
    
    def get_buffer(self, buffer_id: str) -> Optional[simpy.Store]:
        """
        Buffer 자원을 조회합니다.
        
        Args:
            buffer_id: Buffer ID
            
        Returns:
            Optional[simpy.Store]: Buffer Store 객체 또는 None
        """
        return self.buffers.get(buffer_id)
    
    def get_transport(self, transport_id: str) -> Optional[simpy.Resource]:
        """
        Transport 자원을 조회합니다.
        
        Args:
            transport_id: Transport ID
            
        Returns:
            Optional[simpy.Resource]: Transport Resource 객체 또는 None
        """
        return self.transports.get(transport_id)
    
    def get_machine(self, machine_id: str) -> Optional[simpy.Resource]:
        """
        Machine 자원을 조회합니다.
        
        Args:
            machine_id: Machine ID
            
        Returns:
            Optional[simpy.Resource]: Machine Resource 객체 또는 None
        """
        return self.machines.get(machine_id)
    
    def get_worker(self, worker_id: str) -> Optional[simpy.Resource]:
        """
        Worker 자원을 조회합니다.
        
        Args:
            worker_id: Worker ID
            
        Returns:
            Optional[simpy.Resource]: Worker Resource 객체 또는 None
        """
        return self.workers.get(worker_id)
    
    def get_product_template(self, product_name: str) -> Optional[Any]:
        """
        Product 자원을 조회합니다.
        
        Args:
            product_name: Product 이름 (resource_name)
            
        Returns:
            Optional[Any]: Product 객체 또는 None
        """
        return self.product_template.get(product_name)
    
    def get_simpy_object(self, resource_id: str):
        """
        자원 ID에 해당하는 SimPy 객체를 반환합니다 (Resource 또는 Store).
        
        Args:
            resource_id: 자원 ID
            
        Returns:
            SimPy 객체 (Resource 또는 Store) 또는 None
        """
        if resource_id in self.transports:
            return self.transports[resource_id]
        elif resource_id in self.machines:
            return self.machines[resource_id]
        elif resource_id in self.workers:
            return self.workers[resource_id]
        elif resource_id in self.buffers:
            return self.buffers[resource_id]
        elif resource_id in self.products:
            return None  # Product는 SimPy 객체 없음
        else:
            return None