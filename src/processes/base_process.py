"""
기본 공정 클래스를 관리하는 모듈입니다.
모든 제조 공정의 기본이 되는 클래스와 공통 기능을 제공합니다.
Flow 관련 기능은 별도의 Flow 모듈로 분리되었습니다.
"""

from typing import List, Optional, Any, Union, Dict, Callable, Tuple, Generator, TYPE_CHECKING
from abc import ABC, abstractmethod
import uuid
import simpy
from src.Resource.resource_base import Resource, ResourceRequirement, ResourceType

# Buffer 클래스 import 제거 - SimPy Store 객체로 대체


class BaseProcess(ABC):
    """모든 제조 공정의 기본이 되는 추상 클래스 (SimPy 기반, 배치 처리 지원)"""
    
    def __init__(self, env: simpy.Environment, process_id: str, process_name: str, 
                 machines=None, workers=None, processing_time: float = 1.0,
                 failure_weight_machine: float = 1.0, failure_weight_worker: float = 1.0,
                 input_resources: Union[Dict[str, float], None] = None, 
                 output_resources: Union[Dict[str, float], None] = None,
                 resource_requirements: List[ResourceRequirement] = None):
        """
        기본 공정 초기화 (SimPy 환경 필수, machine 또는 worker 중 하나는 필수)
        
        Args:
            env: SimPy 환경 객체 (필수)
            process_id: 공정 고유 ID (필수)
            process_name: 공정 이름 (필수)
            machines: 사용할 기계 리스트 (machine 또는 worker 중 하나는 필수)
            workers: 사용할 작업자 리스트 (machine 또는 worker 중 하나는 필수)
            processing_time: 처리 시간 (시뮬레이션 시간 단위, 기본값: 1.0)

            failure_weight_machine: 기계 고장률 가중치 (기본값: 1.0, 1.5 = 1.5배 고장률)
            failure_weight_worker: 작업자 실수율 가중치 (기본값: 1.0, 1.5 = 1.5배 실수율)
            input_resources: 입력 자원 (Dict[str, float]로 자원량 지정, 예: {"철강": 2, "플라스틱": 3})
            output_resources: 출력 자원 (Dict[str, float]로 자원량 지정, 예: {"완제품": 2, "부품": 1})
            resource_requirements: 자원 요구사항 목록 (필수)
            
        Raises:
            ValueError: machine과 worker가 모두 None인 경우
            ValueError: process_id 또는 process_name이 None인 경우
        """
        # 필수 파라미터 검증
        if process_id is None:
            raise ValueError("process_id는 필수 파라미터입니다.")
        if process_name is None:
            raise ValueError("process_name은 필수 파라미터입니다.")
        
        # machine 또는 worker 중 하나는 필수로 있어야 함
        if machines is None and workers is None:
            raise ValueError(f"공정 '{process_name}'에는 machine 또는 worker 중 하나 이상이 필요합니다.")
        
        self.env = env  # SimPy 환경 객체 (필수)
        self.process_id = process_id  # 고유 ID (필수)
        self.process_name = process_name  # 공정 이름 (필수)
        
        # 기계와 작업자 설정 (필수 요소)
        self.machines = machines or []  # 기계 리스트
        self.workers = workers or []   # 작업자 리스트
        
        # 초기화 검증 메시지 출력 (name 기반)
        resource_info = []
        if self.machines:
            machine_names = [getattr(m, 'name', getattr(m, 'resource_id', str(m))) for m in self.machines]
            resource_info.append(f"기계: {', '.join(machine_names)}")
        if self.workers:
            worker_names = [getattr(w, 'name', getattr(w, 'resource_id', str(w))) for w in self.workers]
            resource_info.append(f"작업자: {', '.join(worker_names)}")
        
        print(f"[{self.process_name}] 공정 초기화 완료 - {' / '.join(resource_info)}")
        
        # 고장률 가중치 설정
        self.failure_weight_machine = failure_weight_machine  # 기계 고장률 가중치
        self.failure_weight_worker = failure_weight_worker    # 작업자 실수율 가중치
        
        # 배치 처리 설정 (input_resource/output_resource 딕셔너리 기반)
        self.current_batch = []  # 현재 배치에 축적된 아이템들
        
        # 자원 관리 관련 속성들
        self.input_resources: List[Resource] = []  # 입력 자원 리스트
        self.output_resources: List[Resource] = []  # 출력 자원 리스트
        self.resource_requirements: List[ResourceRequirement] = []  # 자원 요구사항
        
        # 원본 딕셔너리 저장 (배치 크기 계산용)
        self._input_resources_dict = input_resources  # 원본 입력 자원 딕셔너리
        self._output_resources_dict = output_resources  # 원본 출력 자원 딕셔너리
        
        # SimPy Store 기반 자원 관리 (input_resources/output_resources 딕셔너리 기반으로 동적 생성)
        

        
        # 출하품 관리 및 blocking 기능 (SimPy Store 기반)
        self.enable_output_blocking: bool = True  # 출력 blocking 활성화 여부
        self.transport_ready_event: Optional[simpy.Event] = None  # 운송 준비 완료 이벤트
        self.waiting_for_transport: bool = False  # 운송 대기 상태
        
        # 고급 워크플로우 지원을 위한 새로운 속성들
        self.conditions: List[Callable[[Any], bool]] = []  # 실행 조건들
        self.parallel_safe: bool = True  # 병렬 실행 안전 여부
        self.resource_manager = None  # 고급 자원 관리자 (필요시 설정)
        self.transport_process = None  # 할당된 TransportProcess
        self.auto_transfer_enabled = True  # 자동 전송 활성화 여부
        
        # SimPy 관련 속성들
        self.processing_time: float = processing_time  # 처리 시간 (시뮬레이션 시간 단위)
        
        # 자원 설정 (인라인 처리)
        # 입력 자원 설정
        if input_resources is not None:
            if isinstance(input_resources, dict):
                # 딕셔너리가 입력된 경우 자원별로 생성
                for resource_name, quantity in input_resources.items():
                    input_resource = Resource(
                        resource_id=f"input_{resource_name}",
                        resource_name=resource_name,
                        resource_type=ResourceType.RAW_MATERIAL,
                        properties={"quantity": float(quantity), "unit": "단위"}
                    )
                    self.add_input_resource(input_resource)
                print(f"[{self.process_name}] 입력자원 생성: {input_resources}")
            else:
                raise ValueError(f"[{self.process_name}] input_resources는 딕셔너리 형태로 정의되어야 합니다. input_resources: {input_resources}")
        
        # 출력 자원 설정  
        if output_resources is not None:
            if isinstance(output_resources, dict):
                # 딕셔너리가 입력된 경우 자원별로 생성
                for resource_name, quantity in output_resources.items():
                    output_resource = Resource(
                        resource_id=f"output_{resource_name}",
                        resource_name=resource_name,
                        resource_type=ResourceType.SEMI_FINISHED,
                        properties={"quantity": float(quantity), "unit": "개"}
                    )
                    self.add_output_resource(output_resource)
                print(f"[{self.process_name}] 출력자원 생성: {output_resources}")
            else:
                raise ValueError(f"[{self.process_name}] output_resources는 딕셔너리 형태로 정의되어야 합니다. output_resources: {output_resources}")
                
        # 자원 요구사항 설정
        if resource_requirements is not None:
            for requirement in resource_requirements:
                self.add_resource_requirement(requirement)
        
        # 자동 입력 스토어 capacity 설정 (input_resources 딕셔너리 기반)
        # input_resources가 딕셔너리인 경우 총 소비량을 계산하여 스토어 용량 설정
        if isinstance(input_resources, dict):
            if len(input_resources) == 0:
                # 빈 딕셔너리인 경우 오류 발생
                raise ValueError(f"[{self.process_name}] input_resources가 빈 딕셔너리입니다. "
                               f"유효한 입력 자원을 정의해야 합니다. input_resources: {input_resources}")
            total_input_capacity = sum(input_resources.values()) * 10  # 입력은 여유분을 위해 10배로 설정
        else:
            # input_resources가 None이거나 딕셔너리가 아닌 경우 오류 발생
            raise ValueError(f"[{self.process_name}] input_resources가 유효하지 않습니다. "
                           f"딕셔너리 형태로 정의되어야 합니다. input_resources: {input_resources}")
        
        # 입력 용량이 0이거나 음수면 오류 발생
        if total_input_capacity <= 0:
            raise ValueError(f"[{self.process_name}] input_resources에서 유효한 용량을 계산할 수 없습니다. "
                           f"input_resources: {input_resources}, 계산된 용량: {total_input_capacity}")
        
        # 자동 출력 스토어 설정 (output_resources 딕셔너리 기반)
        # output_resources가 딕셔너리인 경우 총 생산량을 계산하여 스토어 용량 설정
        if isinstance(output_resources, dict):
            if len(output_resources) == 0:
                # 빈 딕셔너리인 경우 오류 발생
                raise ValueError(f"[{self.process_name}] output_resources가 빈 딕셔너리입니다. "
                               f"유효한 출력 자원을 정의해야 합니다. output_resources: {output_resources}")
            total_output_capacity = sum(output_resources.values())
        else:
            # output_resources가 None이거나 딕셔너리가 아닌 경우 오류 발생
            raise ValueError(f"[{self.process_name}] output_resources가 유효하지 않습니다. "
                           f"딕셔너리 형태로 정의되어야 합니다. output_resources: {output_resources}")
        
        # 출력 용량이 0이거나 음수면 오류 발생
        if total_output_capacity <= 0:
            raise ValueError(f"[{self.process_name}] output_resources에서 유효한 용량을 계산할 수 없습니다. "
                           f"output_resources: {output_resources}, 계산된 용량: {total_output_capacity}")
        
        self.input_store = simpy.Store(env, capacity=total_input_capacity)
        self.output_store = simpy.Store(env, capacity=total_output_capacity)
        print(f"[{self.process_name}] 입력 스토어 생성: {process_name}_input_store (용량: {total_input_capacity})")
        print(f"[{self.process_name}] 출력 스토어 생성: {process_name}_output_store (용량: {total_output_capacity})")
        

        
    def _setup_default_resources(self):
        """
        기본 자원 요구사항을 설정하는 메서드 (각 프로세스별로 오버라이드 가능)
        """
        # 기계 자원 추가 (resource_name 기반)
        for i, machine in enumerate(self.machines):
            machine_name = getattr(machine, 'resource_name', f"기계_{i+1}")
            machine_resource = Resource(
                resource_id=f"machine_{i}",
                resource_name=machine_name,
                resource_type=ResourceType.MACHINE,
                properties={"unit": "대"}
            )
            self.add_input_resource(machine_resource)
            
        # 작업자 자원 추가 (resource_name 기반)
        for i, worker in enumerate(self.workers):
            worker_name = getattr(worker, 'resource_name', f"작업자_{i+1}")
            worker_resource = Resource(
                resource_id=f"worker_{i}",
                resource_name=worker_name,
                resource_type=ResourceType.WORKER,
                properties={"unit": "명"}
            )
            self.add_input_resource(worker_resource)
        
    def validate_resources(self) -> bool:
        """
        공정에 필요한 자원(machine/worker)이 올바르게 설정되었는지 검증
        
        Returns:
            bool: 자원 설정이 유효한 경우 True
            
        Raises:
            ValueError: 필수 자원이 누락된 경우
        """
        if not self.machines and not self.workers:
            raise ValueError(f"공정 '{self.process_name}'에는 machine 또는 worker 중 하나 이상이 필요합니다.")
        
        # 기계 검증
        for i, machine in enumerate(self.machines):
            if not hasattr(machine, 'resource_id'):
                print(f"[경고] 기계 {i+1}에 resource_id 속성이 없습니다.")
            # Transport 타입인 경우 operate 메서드가 없어도 정상
            if not hasattr(machine, 'operate') and not (hasattr(machine, 'resource_type') and 
                machine.resource_type and 'TRANSPORT' in str(machine.resource_type)):
                print(f"[경고] 기계 {i+1}에 operate 메서드가 없습니다.")
        
        # 작업자 검증        
        for i, worker in enumerate(self.workers):
            if not hasattr(worker, 'resource_id'):
                print(f"[경고] 작업자 {i+1}에 resource_id 속성이 없습니다.")
            if not hasattr(worker, 'work'):
                print(f"[경고] 작업자 {i+1}에 work 메서드가 없습니다.")
        
        return True
    
    def add_machine(self, machine: Any) -> 'BaseProcess':
        """
        공정에 기계를 추가
        
        Args:
            machine: 추가할 기계 객체
            
        Returns:
            BaseProcess: 자기 자신 (메서드 체이닝용)
        """
        if machine not in self.machines:
            self.machines.append(machine)
            machine_name = getattr(machine, 'name', getattr(machine, 'resource_id', f'Machine-{len(self.machines)}'))
            print(f"[{self.process_name}] 기계 추가: {machine_name}")
        return self
    
    def add_worker(self, worker: Any) -> 'BaseProcess':
        """
        공정에 작업자를 추가
        
        Args:
            worker: 추가할 작업자 객체
            
        Returns:
            BaseProcess: 자기 자신 (메서드 체이닝용)
        """
        if worker not in self.workers:
            self.workers.append(worker)
            worker_name = getattr(worker, 'name', getattr(worker, 'resource_id', f'Worker-{len(self.workers)}'))
            print(f"[{self.process_name}] 작업자 추가: {worker_name}")
        return self
    
    def get_available_machines(self) -> List[Any]:
        """
        사용 가능한 기계들을 반환합니다.
        
        Returns:
            List[Any]: 현재 사용 가능한 기계들의 리스트
        """
        available_machines = []
        for machine in self.machines:
            if hasattr(machine, 'is_available') and machine.is_available():
                available_machines.append(machine)
        return available_machines
    
    def get_available_workers(self) -> List[Any]:
        """
        사용 가능한 작업자들을 반환합니다.
        
        Returns:
            List[Any]: 현재 사용 가능한 작업자들의 리스트
        """
        available_workers = []
        for worker in self.workers:
            if hasattr(worker, 'is_available') and worker.is_available():
                available_workers.append(worker)
        return available_workers
    
    
    def set_parallel_safe(self, safe: bool) -> 'BaseProcess':
        """
        병렬 실행 안전 여부를 설정
        
        Args:
            safe: 병렬 실행 안전 여부
            
        Returns:
            BaseProcess: 자기 자신 (메서드 체이닝용)
        """
        self.parallel_safe = safe
        status = "안전" if safe else "위험"
        print(f"[{self.process_name}] 병렬 실행: {status}")
        return self
    
    def can_execute(self, input_data: Any = None) -> bool:
        """
        현재 공정을 실행할 수 있는지 확인
        
        Args:
            input_data: 입력 데이터
            
        Returns:
            bool: 실행 가능 여부
        """
        # 모든 실행 조건을 확인
        for condition in self.conditions:
            if not condition(input_data):
                print(f"[{self.process_name}] 실행 조건 불만족")
                return False
        
        # 자원 검증
        if not self.validate_resources():
            print(f"[{self.process_name}] 자원 검증 실패")
            return False
        
        return True
    
    def execute(self, input_data: Any = None) -> Generator[simpy.Event, None, Any]:
        """
        공정 실행의 메인 진입점 (SimPy generator 방식, 출력 blocking 지원)
        
        Args:
            input_data: 입력 데이터
            
        Yields:
            simpy.Event: SimPy 이벤트들
            
        Returns:
            Any: 처리 결과
        """
        print(f"[시간 {self.env.now:.1f}] {self.process_name} 실행 시작")
        
        # 실행 가능 여부 확인
        if not self.can_execute(input_data):
            raise RuntimeError(f"{self.process_name} 실행 조건을 만족하지 않습니다.")
        
        # 출력 스토어가 가득 찬 경우 운송 대기
        if self.enable_output_blocking and self.output_store and len(self.output_store.items) >= self.output_store.capacity:
            print(f"[시간 {self.env.now:.1f}] {self.process_name} 출력 스토어 가득참. 운송 대기 중...")
            self.waiting_for_transport = True
            
            # 운송 준비 이벤트 생성 및 대기
            if self.transport_ready_event is None:
                self.transport_ready_event = self.env.event()
            
            yield self.transport_ready_event  # 운송이 완료될 때까지 대기
            print(f"[시간 {self.env.now:.1f}] {self.process_name} 운송 완료, 공정 재개")
            
            # 이벤트 초기화
            self.transport_ready_event = None
            self.waiting_for_transport = False
        
        # 1. input_store에서 자재 가져오기
        consumed_materials = yield from self._consume_input_materials()
        if not consumed_materials:
            print(f"[시간 {self.env.now:.1f}] {self.process_name} 자재 부족으로 처리 중단")
            return None
        
        # 2. processing_time 동안 실제 처리
        print(f"[시간 {self.env.now:.1f}] {self.process_name} 처리 시작 (소요시간: {self.processing_time})")
        yield self.env.timeout(self.processing_time)
        print(f"[시간 {self.env.now:.1f}] {self.process_name} 처리 완료")
        
        # 3. 출력 자원 생산
        produced_resources = yield from self.produce_resources(consumed_materials)
        
        # 4. output_store에 저장
        yield from self._store_output_to_buffers(produced_resources)
        
        # 5. 운송 요청 (자동 전송이 활성화된 경우)
        if self.auto_transfer_enabled and self.resource_manager:
            print(f"[시간 {self.env.now:.1f}] {self.process_name} 출하품 운송 요청 시작")
            yield from self.request_transport_for_output(produced_resources)
        
        return produced_resources
    
    @abstractmethod
    def process_logic(self, input_data: Any = None) -> Generator[simpy.Event, None, Any]:
        """
        구체적인 프로세스 로직을 구현해야 하는 추상 메서드
        
        Args:
            input_data: 입력 데이터
            
        Yields:
            simpy.Event: SimPy 이벤트들
            
        Returns:
            Any: 처리 결과
        """
        pass

    
    def get_batch_size(self) -> int:
        """
        배치 크기를 반환합니다. (input_resources 딕셔너리 기반)
        실제로는 자재 종류별로 필요한 수량을 정확히 반영해야 하므로,
        이 메서드는 전체 배치 크기보다는 자재 종류 수를 반환하는 것이 더 적절합니다.
        
        Returns:
            int: 자재 종류 수 (실제 소모는 _consume_input_materials에서 자재 종류별로 처리)
        """
        if hasattr(self, '_input_resources_dict') and self._input_resources_dict:
            return len(self._input_resources_dict)  # 자재 종류 수 반환
        else:
            return 1  # 기본값
    
    def get_batch_status(self) -> Dict[str, Any]:
        """
        배치 상태 정보를 반환합니다. (input_resources 딕셔너리 기반)
        
        Returns:
            Dict[str, Any]: 배치 처리 관련 상태 정보를 담은 딕셔너리
        """
        batch_size = self.get_batch_size()
        enable_batch_processing = batch_size > 1
        
        # 자재 종류별 필요 수량 정보 추가
        material_requirements = {}
        if hasattr(self, '_input_resources_dict') and self._input_resources_dict:
            material_requirements = self._input_resources_dict.copy()
            
        return {
            'batch_size': batch_size,
            'enable_batch_processing': enable_batch_processing,
            'input_store_items': len(self.input_store.items) if self.input_store else 0,
            'material_requirements': material_requirements,
            'total_materials_needed': sum(material_requirements.values()) if material_requirements else 0
        }
    



    
    def add_input_resource(self, resource: Resource) -> None:
        """
        입력 자원을 추가합니다.
        
        Args:
            resource: 추가할 입력 자원
        """
        self.input_resources.append(resource)
        print(f"[{self.process_name}] 입력 자원 추가: {resource.resource_name}")
    
    def add_output_resource(self, resource: Resource) -> None:
        """
        출력 자원을 추가합니다.
        
        Args:
            resource: 추가할 출력 자원
        """
        self.output_resources.append(resource)
        # 출력 자원은 produce_resources에서 output_store에 직접 추가됨
        print(f"[{self.process_name}] 출력 자원 추가: {resource.resource_name}")
    
    def add_resource_requirement(self, requirement: ResourceRequirement) -> None:
        """
        자원 요구사항을 추가합니다.
        
        Args:
            requirement: 추가할 자원 요구사항
        """
        self.resource_requirements.append(requirement)
    
    def consume_resources(self, input_data: Any = None) -> bool:
        """
        입력 자원을 소비
        
        Args:
            input_data: 입력 데이터
            
        Returns:
            bool: 소비 성공 여부
        """
        # 자원 요구사항에 따라 입력 자원 소비
        for requirement in self.resource_requirements:
            if requirement.is_mandatory:
                # 필수 자원이 있는지 확인 (resource_name 기반으로 검색)
                available_resources = [r for r in self.input_resources 
                                     if r.resource_name == requirement.resource_name]
                if len(available_resources) < requirement.required_quantity:
                    print(f"[{self.process_name}] 필수 자원 부족: {requirement.resource_name}")
                    return False
        
        print(f"[{self.process_name}] 자원 소비 완료")
        return True
    
    def produce_resources(self, consumed_materials: List[Any] = None) -> Generator[simpy.Event, None, List[Resource]]:
        """
        출력 자원을 생산 (output_resources 딕셔너리 기반)
        소모된 자재를 기반으로 새로운 제품을 생산
        
        Args:
            consumed_materials: 소모된 자재 리스트
            
        Returns:
            List[Resource]: 생산된 자원 리스트
            
        Raises:
            RuntimeError: 출력 스토어가 가득 찬 경우
        """
        # 출력 스토어 용량 확인 (blocking 활성화된 경우)
        if self.enable_output_blocking and self.output_store:
            current_items = len(self.output_store.items)
            if current_items >= self.output_store.capacity:
                self.waiting_for_transport = True
                raise RuntimeError(f"[{self.process_name}] 출력 스토어 가득참 ({current_items}/{self.output_store.capacity}). 운송을 기다리는 중...")
        
        produced_resources = []
        
        print(f"[시간 {self.env.now:.1f}] {self.process_name} 제품 생산 시작 (소모자재: {len(consumed_materials) if consumed_materials else 0}개)")
        
        # output_resources 딕셔너리 기반으로 출력 자원 생산
        if hasattr(self, '_output_resources_dict') and self._output_resources_dict:
            # 딕셔너리의 각 자원별로 생산량만큼 생산
            for resource_name, quantity in self._output_resources_dict.items():
                for i in range(int(quantity)):
                    # 리소스 매니저에서 템플릿 Product 찾기
                    template_product = None
                    if hasattr(self, 'resource_manager') and self.resource_manager:
                        template_product = self.resource_manager.get_product_template(resource_name)
                    
                    # 템플릿이 없으면 오류 발생
                    if not template_product:
                        raise RuntimeError(f"[{self.process_name}] 리소스 매니저에서 템플릿 Product '{resource_name}'을 찾을 수 없습니다. 먼저 Product 템플릿을 등록해주세요.")
                    
                    # Product 객체 생성
                    from src.Resource.product import Product
                    
                    # 템플릿 Product 기반으로 제품 생성
                    produced_resource = Product(
                        # resource_id=f"{resource_name}_{self.env.now:.0f}_{i}",
                        resource_name=resource_name,
                        resource_type=template_product.resource_type
                    )
                    print(f"[시간 {self.env.now:.1f}] {self.process_name} 템플릿 Product '{resource_name}' 기반으로 제품 생성: {produced_resource.resource_id}")
                    
                    produced_resources.append(produced_resource)
                    
                    # 출력 스토어에 추가 (있는 경우)
                    if self.output_store:
                        yield self.output_store.put(produced_resource)
        
        print(f"[시간 {self.env.now:.1f}] {self.process_name} 제품 생산 완료: {len(produced_resources)}개")
        return produced_resources
    
    def get_resource_status(self) -> Dict[str, Any]:
        """
        자원 상태 정보를 반환합니다.
        
        Returns:
            Dict[str, Any]: 자원 관리 관련 상태 정보를 담은 딕셔너리
        """
        return {
            'input_resources': len(self.input_resources),
            'output_resources': len(self.output_resources),
            'resource_requirements': len(self.resource_requirements),
            'input_store': {
                'capacity': self.input_store.capacity if self.input_store else 0,
                'current_items': len(self.input_store.items) if self.input_store else 0,
                'utilization_rate': len(self.input_store.items) / self.input_store.capacity if self.input_store and self.input_store.capacity > 0 else 0
            },
            'output_store': {
                'capacity': self.output_store.capacity if self.output_store else 0,
                'current_items': len(self.output_store.items) if self.output_store else 0,
                'utilization_rate': len(self.output_store.items) / self.output_store.capacity if self.output_store and self.output_store.capacity > 0 else 0
            }
        }
    
    
    def get_process_info(self) -> Dict[str, Any]:
        """
        공정 정보를 반환합니다.
        
        Returns:
            Dict[str, Any]: 공정의 상세 정보를 담은 딕셔너리
        """
        batch_size = self.get_batch_size()
        
        if hasattr(self, '_output_resources_dict') and self._output_resources_dict:
            output_quantity = sum(self._output_resources_dict.values())
        else:
            output_quantity = 1
            
        return {
            'process_id': self.process_id,
            'process_name': self.process_name,
            'processing_time': self.processing_time,
            'machines': len(self.machines),
            'workers': len(self.workers),
            'batch_size': batch_size,
            'output_quantity': output_quantity,
            'output_store_capacity': self.output_store.capacity if self.output_store else 0,
            'parallel_safe': self.parallel_safe,
            'auto_transfer_enabled': self.auto_transfer_enabled,
            'transport_process': self.transport_process.process_name if self.transport_process else None,
            'resource_status': self.get_resource_status(),
            'batch_status': self.get_batch_status(),
            'output_store': {
                'capacity': self.output_store.capacity if self.output_store else 0,
                'current_items': len(self.output_store.items) if self.output_store else 0,
                'enabled': self.output_store is not None
            }
        }
    
    # def apply_failure_weight_to_machines(self) -> None:
    #     """
    #     기계 고장률 가중치를 적용합니다.
    #     """
    #     for machine in self.machines:
    #         if hasattr(machine, 'set_failure_rate'):
    #             original_rate = getattr(machine, 'original_failure_rate', machine.failure_rate)
    #             machine.original_failure_rate = original_rate
    #             machine.failure_rate = original_rate * self.failure_weight_machine
    #             machine_name = getattr(machine, 'name', getattr(machine, 'resource_id', 'Unknown'))
    #             print(f"[{self.process_name}] 기계 {machine_name} 고장률 가중치 적용: {self.failure_weight_machine}")
    
    # def apply_failure_weight_to_workers(self) -> None:
    #     """
    #     작업자 실수율 가중치를 적용합니다.
    #     """
    #     for worker in self.workers:
    #         if hasattr(worker, 'set_error_rate'):
    #             original_rate = getattr(worker, 'original_error_rate', worker.error_rate)
    #             worker.original_error_rate = original_rate
    #             worker.error_rate = original_rate * self.failure_weight_worker
    #             worker_name = getattr(worker, 'name', getattr(worker, 'resource_id', 'Unknown'))
    #             print(f"[{self.process_name}] 작업자 {worker_name} 실수율 가중치 적용: {self.failure_weight_worker}")
    
    
    # ========== 출하품 Transport 관리 메서드들 ==========
    
    def set_output_store_capacity(self, capacity: int) -> 'BaseProcess':
        """
        출력 스토어 용량을 설정합니다.
        
        Args:
            capacity: 스토어 용량 (1 이상)
            
        Returns:
            BaseProcess: 자기 자신 (메서드 체이닝용)
        """
        if self.output_store:
            # SimPy Store는 capacity를 직접 변경할 수 없으므로 새로운 Store 생성
            self.output_store = simpy.Store(self.env, capacity=max(1, capacity))
            print(f"[{self.process_name}] 출력 스토어 용량 설정: {self.output_store.capacity}")
        else:
            print(f"[{self.process_name}] 출력 스토어가 비활성화되어 있음")
        return self
    
    def set_transport_process(self, transport_process):
        """TransportProcess를 할당합니다."""
        self.transport_process = transport_process
        print(f"[{self.process_name}] TransportProcess 할당: {transport_process.process_name}")
        return self
    
    def set_resource_manager(self, resource_manager):
        """ResourceManager를 할당합니다."""
        self.resource_manager = resource_manager
        print(f"[{self.process_name}] ResourceManager 할당 완료")
        return self
    
    def _auto_transfer_to_next_process(self):
        """자동으로 다음 공정으로 제품을 전송합니다."""
        if not self.transport_process or not self.output_store:
            print(f"[{self.process_name}] 자동 전송 조건 불충족: transport_process={self.transport_process is not None}, output_store={self.output_store is not None}")
            return
            
        try:
            # 출력 스토어에 제품이 있는지 확인
            if len(self.output_store.items) == 0:
                print(f"[{self.process_name}] 출력 스토어가 비어있음 - 자동 전송 중지")
                return
                
            # 출력 스토어에서 제품 가져오기
            get_event = self.output_store.get()
            product = yield get_event
            print(f"[{self.process_name}] 자동 전송 시작: {product.resource_name}")
            
            # TransportProcess 실행
            yield from self.transport_process.execute()
            print(f"[{self.process_name}] 자동 전송 완료")
            
        except Exception as e:
            print(f"[{self.process_name}] 자동 전송 오류: {e}")
            # 오류 발생 시 제품을 다시 출력 스토어에 넣기
            if 'product' in locals():
                try:
                    put_event = self.output_store.put(product)
                    yield put_event
                    print(f"[{self.process_name}] 오류로 인한 제품 복원 완료")
                except Exception as restore_error:
                    print(f"[{self.process_name}] 제품 복원 실패: {restore_error}")
    
    def enable_output_blocking_feature(self, enable: bool = True) -> 'BaseProcess':
        """
        출력 blocking 기능을 활성화/비활성화합니다.
        
        Args:
            enable: blocking 활성화 여부 (기본값: True)
            
        Returns:
            BaseProcess: 자기 자신 (메서드 체이닝용)
        """
        self.enable_output_blocking = enable
        status = "활성화" if enable else "비활성화"
        print(f"[{self.process_name}] 출력 blocking 기능 {status}")
        return self
    
    def transport_output_items(self, count: int = None) -> int:
        """
        출력 아이템들을 transport로 옮깁니다 (공정 재개 신호 포함).
        
        Args:
            count: 옮길 아이템 수 (None이면 모든 아이템)
            
        Returns:
            int: 실제로 옮겨진 아이템 수
        """
        if not self.output_store:
            print(f"[{self.process_name}] 출력 스토어가 비활성화되어 있음")
            return 0
        
        current_items = len(self.output_store.items)
        if count is None:
            count = current_items
        
        transported_count = min(count, current_items)
        
        # 출력 스토어에서 아이템 제거 (SimPy Store의 get 메서드 사용)
        for _ in range(transported_count):
            try:
                yield from self.output_store.get()
            except Exception as e:
                print(f"[{self.process_name}] 출력 스토어에서 아이템 제거 실패: {e}")
                break
        
        remaining_items = len(self.output_store.items)
        print(f"[시간 {self.env.now:.1f}] {self.process_name} 출하품 운송: {transported_count}개 (잔여: {remaining_items})")
        
        # 운송 완료 후 공정 재개 신호
        if self.waiting_for_transport and self.transport_ready_event is not None:
            self.transport_ready_event.succeed()
            print(f"[시간 {self.env.now:.1f}] {self.process_name} 운송 완료, 공정 재개 신호 발송")
        
        return transported_count
    
    def is_output_store_full(self) -> bool:
        """
        출력 스토어가 가득 찬 상태인지 확인합니다.
        
        Returns:
            bool: 스토어가 가득 찬 경우 True
        """
        if not self.output_store:
            return False
        return len(self.output_store.items) >= self.output_store.capacity
    
    def get_available_output_space(self) -> int:
        """
        출력 스토어의 사용 가능한 공간을 반환합니다.
        
        Returns:
            int: 사용 가능한 공간 수
        """
        if not self.output_store:
            return 0
        return self.output_store.capacity - len(self.output_store.items)
    
    def clear_output_store(self) -> int:
        """
        출력 스토어를 완전히 비웁니다 (강제 초기화).
        
        Returns:
            int: 제거된 아이템 수
        """
        if not self.output_store:
            print(f"[{self.process_name}] 출력 스토어가 비활성화되어 있음")
            return 0
        
        removed_count = len(self.output_store.items)
        # 출력 스토어의 모든 아이템 제거
        while len(self.output_store.items) > 0:
            try:
                yield from self.output_store.get()
            except Exception as e:
                print(f"[{self.process_name}] 출력 스토어 초기화 중 오류: {e}")
                break
        
        print(f"[{self.process_name}] 출력 스토어 강제 초기화: {removed_count}개 제거")
        
        # 대기 중인 공정 재개
        if self.waiting_for_transport and self.transport_ready_event is not None:
            self.transport_ready_event.succeed()
        
        return removed_count
    
    
    def _consume_input_materials(self) -> Generator[simpy.Event, None, List[Any]]:
        """
        input_store에서 필요한 자재를 배치로 소모 (모든 자재가 도착한 후 한 번에 처리)
        
        Returns:
            List[Any]: 소모된 자재 리스트
        """
        consumed_materials = []
        
        # input_resources 딕셔너리에서 자재 종류별 필요 수량 확인
        if not hasattr(self, '_input_resources_dict') or not self._input_resources_dict:
            print(f"[시간 {self.env.now:.1f}] {self.process_name} input_resources가 정의되지 않음")
            return consumed_materials
        
        print(f"[시간 {self.env.now:.1f}] {self.process_name} 배치 자재 소모 시작 (필요 자재: {self._input_resources_dict})")
        
        # 필요한 자재 종류별 수량 계산
        total_materials_needed = sum(int(qty) for qty in self._input_resources_dict.values())
        print(f"[시간 {self.env.now:.1f}] {self.process_name} 총 필요 자재 수량: {total_materials_needed}개")
        
        # 모든 필요한 자재가 도착할 때까지 대기
        while len(consumed_materials) < total_materials_needed:
            # input_store가 비어있으면 대기
            if len(self.input_store.items) == 0:
                print(f"[시간 {self.env.now:.1f}] {self.process_name} input_store 비어있음, 자재 대기 중... (현재: {len(consumed_materials)}/{total_materials_needed})")
                material = yield self.input_store.get()
            else:
                material = yield self.input_store.get()
            
            # 자재 종류 확인
            material_name = getattr(material, 'resource_name', getattr(material, 'name', 'Unknown'))
            
            # 필요한 자재인지 확인
            if material_name in self._input_resources_dict:
                # 해당 자재가 이미 충분히 수집되었는지 확인
                current_count = sum(1 for m in consumed_materials 
                                 if getattr(m, 'resource_name', getattr(m, 'name', 'Unknown')) == material_name)
                required_count = int(self._input_resources_dict[material_name])
                
                if current_count < required_count:
                    consumed_materials.append(material)
                    print(f"[시간 {self.env.now:.1f}] {self.process_name} {material_name} 수집: {current_count + 1}/{required_count} (전체: {len(consumed_materials)}/{total_materials_needed})")
                else:
                    # 이미 충분한 수량이 수집된 자재는 다시 input_store에 넣음
                    yield self.input_store.put(material)
                    print(f"[시간 {self.env.now:.1f}] {self.process_name} {material_name} 초과 수집됨, input_store에 반환")
            else:
                # 필요한 자재가 아니면 다시 input_store에 넣음
                yield self.input_store.put(material)
                print(f"[시간 {self.env.now:.1f}] {self.process_name} 불필요한 자재 {material_name} 반환")
        
        # 수집된 자재들을 필요한 순서로 정렬 (input_resources 딕셔너리 순서대로)
        sorted_materials = []
        for resource_name, required_quantity in self._input_resources_dict.items():
            count = 0
            for material in consumed_materials:
                material_name = getattr(material, 'resource_name', getattr(material, 'name', 'Unknown'))
                if material_name == resource_name and count < int(required_quantity):
                    sorted_materials.append(material)
                    count += 1
        
        print(f"[시간 {self.env.now:.1f}] {self.process_name} 배치 자재 소모 완료: {len(sorted_materials)}개")
        
        # 자재 종류별 수집 현황 출력
        for resource_name, required_quantity in self._input_resources_dict.items():
            collected_count = sum(1 for m in sorted_materials 
                                if getattr(m, 'resource_name', getattr(m, 'name', 'Unknown')) == resource_name)
            print(f"[시간 {self.env.now:.1f}] {self.process_name} {resource_name}: {collected_count}/{int(required_quantity)}")
        
        return sorted_materials
    
    def request_transport_for_output(self, output_products: Any) -> Generator[simpy.Event, None, None]:
        """
        출하품을 위한 Transport 요청 (완료까지 대기)
        
        Args:
            output_products: 운송할 출하품
            
        Yields:
            simpy.Event: SimPy 이벤트들
        """
        if not self.transport_process:
            print(f"[시간 {self.env.now:.1f}] {self.process_name} Transport 요청 실패: transport_process가 없습니다")
            return
        
        print(f"[시간 {self.env.now:.1f}] {self.process_name} Transport 요청을 transport_process에게 전달")
        
        # transport_process에게 운송 요청하고 완료 이벤트 받기
        completion_event = self.transport_process.execute(output_products)
        
        if not self.resource_manager:
            print(f"[시간 {self.env.now:.1f}] {self.process_name} Transport 요청 실패: resource_manager가 없습니다")
            return
        
        print(f"[시간 {self.env.now:.1f}] {self.process_name} Transport 요청을 ResourceManager에게 전달")
        
        # ResourceManager에게 운송 요청하고 완료 이벤트 받기
        completion_event = self.resource_manager.request_transport(
            process_id=self.process_id,
        )
        
        if completion_event:
            print(f"[시간 {self.env.now:.1f}] {self.process_name} Transport 요청 접수됨 - 완료까지 대기")
            
            # 출력 버퍼에서 제품 제거 (요청 접수 성공으로 간주)
            if hasattr(self, 'current_output_count') and self.current_output_count > 0:
                self.current_output_count -= 1
                print(f"[시간 {self.env.now:.1f}] {self.process_name} 출력 버퍼에서 제품 제거 (운송 요청 접수 완료, 남은 개수: {self.current_output_count})")
            
            # 적재 완료까지만 대기 (적재 완료 시점에서 공정 재개)
            try:
                completion_info = yield completion_event
                print(f"[시간 {self.env.now:.1f}] {self.process_name} Transport 알림 수신: {completion_info}")
                
                if completion_info and completion_info.get('success', False):
                    stage = completion_info.get('stage', 'complete')
                    if stage == 'loading_complete':
                        print(f"[시간 {self.env.now:.1f}] {self.process_name} ✅ Transport 적재 완료 - 공정 진행 재개!")
                        # 적재 완료 시점에서 즉시 공정 재개 (더 이상 대기하지 않음)
                        return
                    elif stage == 'unloading_complete':
                        print(f"[시간 {self.env.now:.1f}] {self.process_name} ✅ Transport 하역 완료 - 전체 운송 완료")
                        # 하역 완료까지 받은 경우도 정상 완료
                        return
                    else:
                        print(f"[시간 {self.env.now:.1f}] {self.process_name} ✅ Transport 성공적으로 완료")
                        return
                else:
                    print(f"[시간 {self.env.now:.1f}] {self.process_name} ❌ Transport 실패")
                    
            except Exception as e:
                print(f"[시간 {self.env.now:.1f}] {self.process_name} Transport 완료 대기 중 오류: {e}")
        else:
            print(f"[시간 {self.env.now:.1f}] {self.process_name} Transport 요청 접수 실패")

    def _request_transport(self) -> Generator[simpy.Event, None, None]:
        """
        운송 요청을 보내는 메서드
        """
        if not self.transport_process:
            error_msg = f"[시간 {self.env.now:.1f}] {self.process_name} 운송 프로세스가 설정되지 않음"
            print(error_msg)
            raise RuntimeError(error_msg)
        
        if not self.output_store or len(self.output_store.items) == 0:
            error_msg = f"[시간 {self.env.now:.1f}] {self.process_name} 출력 스토어가 비어있어 운송 요청 불가"
            print(error_msg)
            raise RuntimeError(error_msg)
        
        print(f"[시간 {self.env.now:.1f}] {self.process_name} 운송 요청 발송")
        
        try:
            # TransportProcess 실행
            yield from self.transport_process.execute()
            print(f"[시간 {self.env.now:.1f}] {self.process_name} 운송 완료")
        except Exception as e:
            print(f"[시간 {self.env.now:.1f}] {self.process_name} 운송 오류: {e}")

    def _store_output_to_buffers(self, result: Any) -> Generator[simpy.Event, None, None]:
        """
        프로세스 출력 결과를 출력 스토어에 저장
        
        Args:
            result: 프로세스 실행 결과
            
        Yields:
            simpy.Event: SimPy 이벤트들
        """
        if result is None:
            return
        
        # 출력 스토어에 저장
        if self.output_store is not None:
            try:
                # output_resources 딕셔너리 기반으로 출력 스토어에 저장
                if hasattr(self, '_output_resources_dict') and self._output_resources_dict:
                    output_quantity = sum(self._output_resources_dict.values())
                else:
                    output_quantity = 1  # 기본값
                
                print(f"[시간 {self.env.now:.1f}] {self.process_name} 출력 {output_quantity}개를 출력 스토어에 저장")
                
                # 출력 스토어 용량 체크
                available_space = self.output_store.capacity - len(self.output_store.items)
                if output_quantity > available_space:
                    print(f"[시간 {self.env.now:.1f}] {self.process_name} 경고: 출력 스토어 용량 부족 (필요: {output_quantity}, 가용: {available_space})")
                    output_quantity = available_space
                
                if output_quantity > 0:
                    # 출력 스토어에 저장 (SimPy Store는 put 메서드 사용)
                    for _ in range(output_quantity):
                        yield from self.output_store.put(result)
                    print(f"[시간 {self.env.now:.1f}] {self.process_name} 출력 스토어에 {output_quantity}개 저장 완료")
                else:
                    print(f"[시간 {self.env.now:.1f}] {self.process_name} 출력 스토어 가득함, 저장 실패")
                    
            except Exception as e:
                print(f"[시간 {self.env.now:.1f}] {self.process_name} 출력 스토어 저장 오류: {e}")
        else:
            print(f"[시간 {self.env.now:.1f}] {self.process_name} 출력 스토어가 비활성화되어 있음 - 건너뜀")
        


    def __repr__(self) -> str:
        return f"{self.__class__.__name__}({self.process_name})"
    
    def __str__(self) -> str:
        return f"{self.process_name} (ID: {self.process_id})"
