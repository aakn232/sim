from src.Processes.base_process import BaseProcess
from typing import Any, List, Generator, Dict, Union, Optional, TYPE_CHECKING
import simpy
from src.Resource.resource_base import Resource, ResourceRequirement, ResourceType

if TYPE_CHECKING:
    from src.Processes.transport_process import TransportProcess


class ManufacturingProcess(BaseProcess):
    """제조 공정을 정의하는 클래스입니다 (SimPy 기반)."""

    def __init__(self, env: simpy.Environment, process_id: str, process_name: str,
                 machines, workers, 
                 input_resources: Union[Dict[str, float], None], 
                 output_resources: Union[Dict[str, float], None],
                 resource_requirements: List[ResourceRequirement],
                 processing_time: float = 2.0,
                 failure_weight_machine: float = 1.0, 
                 failure_weight_worker: float = 1.0,
                 resource_manager=True,  # 기본값을 True로 변경하여 자동 운송 활성화
                 transport_process: Optional['TransportProcess'] = None):
        """
        제조 공정의 초기화 메서드입니다 (SimPy 환경 필수).

        :param env: SimPy 환경 객체 (필수)
        :param machines: 사용될 기계 목록 (machine 또는 worker 중 하나는 필수)
        :param workers: 작업자 목록 (machine 또는 worker 중 하나는 필수)
        :param input_resources: 입력 자원 (Dict[str, float]로 자원량 지정, 예: {"철강": 1.3, "플라스틱": 2.0})
        :param output_resources: 출력 자원 (Dict[str, float]로 자원량 지정, 예: {"완제품": 1.5, "부품": 0.8})
        :param resource_requirements: 자원 요구사항 목록 (필수)
        :param process_id: 공정 고유 ID (필수)
        :param process_name: 공정 이름 (필수)
        :param processing_time: 제조 처리 시간 (시뮬레이션 시간 단위)
        :param failure_weight_machine: 기계 고장률 가중치 (기본값: 1.0)
        :param failure_weight_worker: 작업자 실수율 가중치 (기본값: 1.0)
        :param resource_manager: 자원 관리자 객체 (transport 할당용, 선택적)
        :param transport_process: 운송 공정 객체 (TransportProcess 인스턴스, 선택적)
        """
        # BaseProcess 초기화 (자원 정보 포함)
        super().__init__(
            env=env, 
            process_id=process_id, 
            process_name=process_name,
            machines=machines, 
            workers=workers, 
            processing_time=processing_time,
            failure_weight_machine=failure_weight_machine,
            failure_weight_worker=failure_weight_worker,
            input_resources=input_resources,
            output_resources=output_resources,
            resource_requirements=resource_requirements
        )
        
        # Transport 관련 설정
        self.resource_manager = resource_manager
        self.transport_process = transport_process  # 참조용 (직접 호출하지 않음)
        self.auto_transport_enabled = resource_manager is not None  # resource_manager가 있으면 자동 transport 활성화
        
        print(f"[{self.process_name}] Transport 설정 - 자동 운송: {'활성화' if self.auto_transport_enabled else '비활성화'}")
        
        # BaseProcess의 배치 처리 기능 활용 (production_line 대신)
        # self.production_line은 BaseProcess.current_batch로 대체됨
        
        # 제조 공정 특화 자원 설정 (인라인 처리)
        # 기본 자원 설정 (BaseProcess에서 처리됨)
        self._setup_default_resources()
        
        # 원자재 요구사항 추가 (제조용 입력)
        raw_material_req = ResourceRequirement(
            resource_type=ResourceType.RAW_MATERIAL,
            resource_name="원자재",
            required_quantity=1.0,
            unit="kg",
            is_mandatory=True
        )
        self.add_resource_requirement(raw_material_req)
        
        # 운송 자원 요구사항 추가 (원자재 운반용)
        transport_req = ResourceRequirement(
            resource_type=ResourceType.TRANSPORT,
            resource_name="운송장비",
            required_quantity=1.0,
            unit="대", 
            is_mandatory=False  # 선택적 (수동 운반도 가능)
        )
        self.add_resource_requirement(transport_req)
        
        # BaseProcess의 고급 기능들 활용 (주석 처리된 메서드들은 제거)
        # self.apply_failure_weight_to_machines()
        # self.apply_failure_weight_to_workers()
        

        
    def start_process(self):
        """제조 공정 시작"""
        print(f"[{self.process_name}] 제조 공정 시작")
        
    def stop_process(self):
        """제조 공정 중지"""
        print(f"[{self.process_name}] 제조 공정 중지")
        
        
    def process_logic(self, input_data: Any = None) -> Generator[simpy.Event, None, Any]:
        """
        제조 공정의 핵심 로직 (SimPy generator 방식)
        
        Args:
            input_data: 입력 데이터 (제조할 제품 정보)
            
        Yields:
            simpy.Event: SimPy 이벤트들
            
        Returns:
            Any: 제조된 제품
        """
        print(f"[시간 {self.env.now:.1f}] {self.process_name} 제조 로직 시작")
        
        # 1. 자원 소비
        if not self.consume_resources(input_data):
            raise Exception("필요한 자원이 부족합니다")
        
        # 2. 제조 처리 시간 대기
        yield self.env.timeout(self.processing_time)
        
        # 3. 자원 생산
        output_resources = yield from self.produce_resources(input_data)
        
        print(f"[시간 {self.env.now:.1f}] {self.process_name} 제조 로직 완료")
        
        # 4. 출하품 생성 후 운송 요청 (자동 운송이 활성화된 경우)
        if self.auto_transport_enabled and self.resource_manager:
            print(f"[시간 {self.env.now:.1f}] {self.process_name} 출하품 운송 요청 시작")
            yield from self.request_transport_for_output(output_resources)
        
        return output_resources
    
    def request_transport_for_output(self, output_products: Any) -> Generator[simpy.Event, None, None]:
        """
        출하품을 위한 Transport 요청 (완료까지 대기)
        
        Args:
            output_products: 운송할 출하품
            
        Yields:
            simpy.Event: SimPy 이벤트들
        """
        if not self.resource_manager:
            print(f"[시간 {self.env.now:.1f}] {self.process_name} Transport 요청 실패: resource_manager가 없습니다")
            return
        
        print(f"[시간 {self.env.now:.1f}] {self.process_name} Transport 요청을 ResourceManager에게 전달")
        
        # ResourceManager에게 운송 요청하고 완료 이벤트 받기
        completion_event = self.resource_manager.request_transport(
            requester_id=self.process_id,
            output_products=output_products,
            priority=7  # 제조 완료 후 운송은 높은 우선순위
        )
        
        if completion_event:
            print(f"[시간 {self.env.now:.1f}] {self.process_name} Transport 요청 접수됨 - 완료까지 대기")
            
            # 출력 버퍼에서 제품 제거 (요청 접수 성공으로 간주)
            if hasattr(self, 'current_output_count') and self.current_output_count > 0:
                self.current_output_count -= 1
                print(f"[시간 {self.env.now:.1f}] {self.process_name} 출력 버퍼에서 제품 제거 (운송 요청 접수 완료, 남은 개수: {self.current_output_count})")
            
            # 운송 완료까지 대기
            try:
                completion_info = yield completion_event
                print(f"[시간 {self.env.now:.1f}] {self.process_name} Transport 완료 알림 수신: {completion_info}")
                
                if completion_info and completion_info.get('success', False):
                    print(f"[시간 {self.env.now:.1f}] {self.process_name} Transport 성공적으로 완료")
                else:
                    print(f"[시간 {self.env.now:.1f}] {self.process_name} Transport 실패")
                    
            except Exception as e:
                print(f"[시간 {self.env.now:.1f}] {self.process_name} Transport 완료 대기 중 오류: {e}")
        else:
            print(f"[시간 {self.env.now:.1f}] {self.process_name} Transport 요청 접수 실패")
    
    def request_batch_transport(self, batch_products: List[Any]) -> bool:
        """
        배치 단위로 Transport 요청 (단순 요청만 담당)
        
        Args:
            batch_products: 운송 요청할 제품들의 배치
            
        Returns:
            bool: 요청 성공 여부
        """
        if not self.resource_manager:
            print(f"[시간 {self.env.now:.1f}] {self.process_name} 배치 운송 요청 실패: resource_manager가 없습니다")
            return False
        
        print(f"[시간 {self.env.now:.1f}] {self.process_name} 배치 운송 요청 ({len(batch_products)}개 제품)")
        
        # 배치 전체를 하나의 운송 요청으로 처리
        success = self.resource_manager.request_transport(
            requester_id=self.process_id,
            output_products=batch_products,
            priority=6  # 배치 운송은 일반 우선순위
        )
        
        if success:
            print(f"[시간 {self.env.now:.1f}] {self.process_name} 배치 운송 요청 접수됨 - ResourceManager에서 처리")
        else:
            print(f"[시간 {self.env.now:.1f}] {self.process_name} 배치 운송 요청 접수 실패")
            
        return success
    

    

    
