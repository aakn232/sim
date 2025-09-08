"""
시뮬레이션 객체 생성 팩토리 모듈

파싱된 config.yaml 데이터를 바탕으로 src 프레임워크의 시뮬레이션 객체를 생성합니다.
"""

import simpy
from typing import Dict, Any, List, Optional
import logging
from pathlib import Path
import sys

# 프로젝트 루트를 Python 경로에 추가
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from src.Resource.product import Product
from src.Resource.machine import Machine
from src.Resource.buffer import Buffer, BufferPolicy
from src.Resource.worker import Worker
from src.Resource.transport import Transport
from src.Resource.resource_base import ResourceType, ResourceRequirement
from src.Processes.manufacturing_process import ManufacturingProcess
from src.Processes.assembly_process import AssemblyProcess
from src.Processes.transport_process import TransportProcess
from src.Processes.quality_control_process import QualityControlProcess

logger = logging.getLogger(__name__)


class ObjectFactory:
    """시뮬레이션 객체를 생성하는 팩토리 클래스"""
    
    def __init__(self, env: simpy.Environment, resource_manager=None):
        """
        ObjectFactory 초기화
        
        Args:
            env: SimPy 시뮬레이션 환경
            resource_manager: ResourceManager 인스턴스 (TransportProcess 자동 등록용)
        """
        self.env = env
        self.resource_manager = resource_manager
        self.created_objects = {}  # 생성된 객체들을 추적
        
        # ResourceType 매핑
        self.resource_type_mapping = {
            'RAW_MATERIAL': ResourceType.RAW_MATERIAL,
            'SEMI_FINISHED': ResourceType.SEMI_FINISHED,
            'FINISHED_PRODUCT': ResourceType.FINISHED_PRODUCT,
            'MACHINE': ResourceType.MACHINE,
            'BUFFER': ResourceType.BUFFER,
            'WORKER': ResourceType.WORKER,
            'TRANSPORT': ResourceType.TRANSPORT
        }
    
    def create_product(self, product_data: Dict[str, Any]) -> Product:
        """
        Product 객체를 생성합니다.
        
        Args:
            product_data: 제품 데이터
            
        Returns:
            생성된 Product 객체
        """
        try:
            product_id = product_data['id']
            resource_name = product_data['name']
            resource_type_str = product_data.get('resource_type', 'SEMI_FINISHED')
            resource_type = self.resource_type_mapping.get(resource_type_str, ResourceType.SEMI_FINISHED)
            
            product = Product(
                resource_name=resource_name,
                resource_id=product_id,
                resource_type=resource_type
            )
            
            self.created_objects[product_id] = product
            logger.info(f"Product 객체 생성 완료: {product_id}")
            return product
            
        except KeyError as e:
            logger.error(f"Product 생성 중 필수 필드 누락: {e}")
            raise
        except Exception as e:
            logger.error(f"Product 생성 중 오류 발생: {e}")
            raise
    
    def create_machine(self, machine_data: Dict[str, Any]) -> Machine:
        """
        Machine 객체를 생성합니다.
        
        Args:
            machine_data: 기계 데이터
            
        Returns:
            생성된 Machine 객체
        """
        try:
            machine_id = machine_data['id']
            resource_name = machine_data['name']
            capacity = machine_data.get('capacity', 1)
            processing_time = machine_data.get('processing_time', 1.0)
            failure_rate = machine_data.get('failure_rate', 0.0)
            
            # 고장 관련 매개변수 설정
            failure_probability = failure_rate if failure_rate > 0 else None
            mean_time_to_failure = None  # config.yaml에 정의되지 않음
            mean_time_to_repair = None   # config.yaml에 정의되지 않음
            
            machine = Machine(
                env=self.env,
                resource_id=machine_id,
                resource_name=resource_name,
                capacity=capacity,
                processing_time=processing_time,
                failure_probability=failure_probability,
                mean_time_to_failure=mean_time_to_failure,
                mean_time_to_repair=mean_time_to_repair
            )
            
            # 추가 속성 설정
            machine.location = machine_data.get('location', 'UNKNOWN')
            
            self.created_objects[machine_id] = machine
            logger.info(f"Machine 객체 생성 완료: {machine_id}")
            return machine
            
        except KeyError as e:
            logger.error(f"Machine 생성 중 필수 필드 누락: {e}")
            raise
        except Exception as e:
            logger.error(f"Machine 생성 중 오류 발생: {e}")
            raise
    
    def create_buffer(self, buffer_data: Dict[str, Any]) -> Buffer:
        """
        Buffer 객체를 생성합니다.
        
        Args:
            buffer_data: 버퍼 데이터
            
        Returns:
            생성된 Buffer 객체
        """
        try:
            buffer_id = buffer_data['id']
            resource_name = buffer_data['name']
            buffer_type = buffer_data.get('buffer_type', 'INTERMEDIATE')
            capacity = buffer_data.get('capacity', 100)
            
            # 버퍼 정책 설정 (기본값: FIFO)
            policy = BufferPolicy.FIFO
            
            buffer = Buffer(
                env=self.env,
                resource_id=buffer_id,
                resource_name=resource_name,
                buffer_type=buffer_type,
                capacity=capacity,
                policy=policy
            )
            
            # 추가 속성 설정
            buffer.location = buffer_data.get('location', 'UNKNOWN')
            
            self.created_objects[buffer_id] = buffer
            logger.info(f"Buffer 객체 생성 완료: {buffer_id}")
            return buffer
            
        except KeyError as e:
            logger.error(f"Buffer 생성 중 필수 필드 누락: {e}")
            raise
        except Exception as e:
            logger.error(f"Buffer 생성 중 오류 발생: {e}")
            raise
    
    def create_worker(self, worker_data: Dict[str, Any]) -> Worker:
        """
        Worker 객체를 생성합니다.
        
        Args:
            worker_data: 작업자 데이터
            
        Returns:
            생성된 Worker 객체
        """
        try:
            worker_id = worker_data['id']
            resource_name = worker_data['name']
            skill_level = worker_data.get('skill_level', 'intermediate')
            efficiency = worker_data.get('efficiency', 1.0)
            work_hours = worker_data.get('work_hours', 8.0)
            
            # Worker 클래스의 실제 생성자 매개변수에 맞게 수정
            # skills: List[str], processing_time: float, failure_probability: Optional[float]
            skills = [skill_level] if skill_level else []
            processing_time = efficiency
            failure_probability = 0.1 if efficiency < 0.9 else None  # 효율성이 낮으면 실수 확률 설정
            
            worker = Worker(
                env=self.env,
                resource_id=worker_id,
                resource_name=resource_name,
                skills=skills,
                processing_time=processing_time,
                failure_probability=failure_probability
            )
            
            # 추가 속성 설정
            worker.location = worker_data.get('location', 'UNKNOWN')
            
            self.created_objects[worker_id] = worker
            logger.info(f"Worker 객체 생성 완료: {worker_id}")
            return worker
            
        except KeyError as e:
            logger.error(f"Worker 생성 중 필수 필드 누락: {e}")
            raise
        except Exception as e:
            logger.error(f"Worker 생성 중 오류 발생: {e}")
            raise
    
    def create_transport(self, transport_data: Dict[str, Any]) -> Transport:
        """
        Transport 객체를 생성합니다.
        
        Args:
            transport_data: 운송 자원 데이터
            
        Returns:
            생성된 Transport 객체
        """
        try:
            transport_id = transport_data['id']
            resource_name = transport_data['name']
            capacity = transport_data.get('capacity', 1)
            speed = transport_data.get('speed', 1.0)
            transport_type = transport_data.get('transport_type', 'AGV')
            
            # Transport 클래스의 실제 생성자 매개변수에 맞게 수정
            # capacity: int, transport_speed: float, transport_type: str
            transport = Transport(
                env=self.env,
                resource_id=transport_id,
                resource_name=resource_name,
                capacity=capacity,
                transport_speed=speed,
                transport_type=transport_type.lower()
            )
            
            # 추가 속성 설정
            transport.location = transport_data.get('location', 'UNKNOWN')
            
            self.created_objects[transport_id] = transport
            logger.info(f"Transport 객체 생성 완료: {transport_id}")
            return transport
            
        except KeyError as e:
            logger.error(f"Transport 생성 중 필수 필드 누락: {e}")
            raise
        except Exception as e:
            logger.error(f"Transport 생성 중 오류 발생: {e}")
            raise
    
    def create_manufacturing_process(self, process_data: Dict[str, Any]) -> ManufacturingProcess:
        """
        ManufacturingProcess 객체를 생성합니다.
        
        Args:
            process_data: 제조 공정 데이터
            
        Returns:
            생성된 ManufacturingProcess 객체
        """
        try:
            process_id = process_data['id']
            name = process_data['name']
            processing_time = process_data.get('processing_time', 1.0)
            batch_size = process_data.get('batch_size', 1)
            
            # 기계와 작업자 참조 가져오기
            machines = self._get_resources_by_ids(process_data.get('machines', []))
            workers = self._get_resources_by_ids(process_data.get('workers', []))
            
            # 입출력 자원 정보 - 실제 객체로 변환
            input_resources_data = process_data.get('input_resources', [])
            output_resources_data = process_data.get('output_resources', [])
            
            # 입력 자원을 실제 Product 객체로 변환
            input_resources = []
            for input_data in input_resources_data:
                product_id = input_data.get('product_id')
                if product_id and product_id in self.created_objects:
                    product_obj = self.created_objects[product_id]
                    # 수량 정보 추가
                    product_obj.required_quantity = input_data.get('quantity', 1)
                    input_resources.append(product_obj)
                else:
                    logger.warning(f"입력 자원 객체를 찾을 수 없습니다: {product_id}")
            
            # 출력 자원을 실제 Product 객체로 변환
            output_resources = []
            for output_data in output_resources_data:
                product_id = output_data.get('product_id')
                if product_id and product_id in self.created_objects:
                    product_obj = self.created_objects[product_id]
                    # 수량 정보 추가
                    product_obj.output_quantity = output_data.get('quantity', 1)
                    output_resources.append(product_obj)
                else:
                    logger.warning(f"출력 자원 객체를 찾을 수 없습니다: {product_id}")
            
            # ManufacturingProcess 클래스의 실제 생성자 매개변수에 맞게 수정
            process_name = process_data.get('display_name', name)
            
            # 기본 자원 요구사항 생성
            resource_requirements = []
            
            # 입력 자원 요구사항
            for input_resource in input_resources:
                req = ResourceRequirement(
                    resource_type=ResourceType.RAW_MATERIAL,
                    resource_name=input_resource.resource_id,
                    required_quantity=getattr(input_resource, 'required_quantity', 1),
                    unit="piece",
                    is_mandatory=True
                )
                resource_requirements.append(req)
            
            # 출력 자원 요구사항
            for output_resource in output_resources:
                req = ResourceRequirement(
                    resource_type=ResourceType.SEMI_FINISHED,
                    resource_name=output_resource.resource_id,
                    required_quantity=getattr(output_resource, 'output_quantity', 1),
                    unit="piece",
                    is_mandatory=True
                )
                resource_requirements.append(req)
            
            process = ManufacturingProcess(
                env=self.env,
                process_id=process_id,
                process_name=process_name,
                machines=machines,
                workers=workers,
                input_resources=input_resources,  # 실제 객체 리스트 전달
                output_resources=output_resources,  # 실제 객체 리스트 전달
                resource_requirements=resource_requirements,
                processing_time=processing_time,
                products_per_cycle=batch_size
            )
            

            
            self.created_objects[process_id] = process
            logger.info(f"ManufacturingProcess 객체 생성 완료: {process_id}")
            return process
            
        except KeyError as e:
            logger.error(f"ManufacturingProcess 생성 중 필수 필드 누락: {e}")
            raise
        except Exception as e:
            logger.error(f"ManufacturingProcess 생성 중 오류 발생: {e}")
            raise
    
    def create_assembly_process(self, process_data: Dict[str, Any]) -> AssemblyProcess:
        """
        AssemblyProcess 객체를 생성합니다.
        
        Args:
            process_data: 조립 공정 데이터
            
        Returns:
            생성된 AssemblyProcess 객체
        """
        try:
            process_id = process_data['id']
            name = process_data['name']
            processing_time = process_data.get('processing_time', 1.0)
            batch_size = process_data.get('batch_size', 1)
            
            # 기계와 작업자 참조 가져오기
            machines = self._get_resources_by_ids(process_data.get('machines', []))
            workers = self._get_resources_by_ids(process_data.get('workers', []))
            
            # 입출력 자원 정보 - 딕셔너리 형태를 Resource 객체 리스트로 변환
            input_resources_data = process_data.get('input_resources', [])
            output_resources_data = process_data.get('output_resources', [])
            
            input_resources = []
            output_resources = []
            
            # 입력 자원 처리
            if isinstance(input_resources_data, dict):
                for resource_name, quantity in input_resources_data.items():
                    # Product 객체로 변환
                    product = self._find_product_by_id(resource_name)
                    if product:
                        input_resources.append(product)
                    else:
                        # Product를 찾을 수 없는 경우 기본 Resource 생성
                        from src.Resource.resource_base import Resource, ResourceType
                        resource = Resource(
                            resource_id=f"input_{resource_name}",
                            name=resource_name,
                            resource_type=ResourceType.RAW_MATERIAL,
                            properties={"quantity": float(quantity), "unit": "단위"}
                        )
                        input_resources.append(resource)
            elif isinstance(input_resources_data, list):
                # 리스트가 전달된 경우, 각 항목이 Resource 객체인지 확인
                for item in input_resources_data:
                    if hasattr(item, 'resource_id'):
                        # 이미 Resource 객체인 경우
                        input_resources.append(item)
                    elif isinstance(item, dict):
                        # 딕셔너리인 경우 Resource로 변환
                        from src.Resource.resource_base import Resource, ResourceType
                        resource = Resource(
                            resource_id=f"input_{item.get('name', 'unknown')}",
                            name=item.get('name', 'unknown'),
                            resource_type=ResourceType.RAW_MATERIAL,
                            properties=item.get('properties', {"unit": "단위"})
                        )
                        input_resources.append(resource)
                    else:
                        # 문자열인 경우 기본 Resource 생성
                        from src.Resource.resource_base import Resource, ResourceType
                        resource = Resource(
                            resource_id=f"input_{str(item)}",
                            name=str(item),
                            resource_type=ResourceType.RAW_MATERIAL,
                            properties={"unit": "단위"}
                        )
                        input_resources.append(resource)
            
            # 출력 자원 처리
            if isinstance(output_resources_data, dict):
                for resource_name, quantity in output_resources_data.items():
                    # Product 객체로 변환
                    product = self._find_product_by_id(resource_name)
                    if product:
                        output_resources.append(product)
                    else:
                        # Product를 찾을 수 없는 경우 기본 Resource 생성
                        from src.Resource.resource_base import Resource, ResourceType
                        resource = Resource(
                            resource_id=f"output_{resource_name}",
                            name=resource_name,
                            resource_type=ResourceType.SEMI_FINISHED,
                            properties={"quantity": float(quantity), "unit": "개"}
                        )
                        output_resources.append(resource)
            elif isinstance(output_resources_data, list):
                # 리스트가 전달된 경우, 각 항목이 Resource 객체인지 확인
                for item in output_resources_data:
                    if hasattr(item, 'resource_id'):
                        # 이미 Resource 객체인 경우
                        output_resources.append(item)
                    elif isinstance(item, dict):
                        # 딕셔너리인 경우 Resource로 변환
                        from src.Resource.resource_base import Resource, ResourceType
                        resource = Resource(
                            resource_id=f"output_{item.get('name', 'unknown')}",
                            name=item.get('name', 'unknown'),
                            resource_type=ResourceType.SEMI_FINISHED,
                            properties=item.get('properties', {"unit": "개"})
                        )
                        output_resources.append(resource)
                    else:
                        # 문자열인 경우 기본 Resource 생성
                        from src.Resource.resource_base import Resource, ResourceType
                        resource = Resource(
                            resource_id=f"output_{str(item)}",
                            name=str(item),
                            resource_type=ResourceType.SEMI_FINISHED,
                            properties={"unit": "개"}
                        )
                        output_resources.append(resource)
            
            # 기본 자원 요구사항 생성
            from src.Resource.resource_base import ResourceRequirement, ResourceType
            resource_requirements = []
            
            # 기계 요구사항
            if machines:
                machine_req = ResourceRequirement(
                    resource_type=ResourceType.MACHINE,
                    resource_name="조립기계",
                    required_quantity=1.0,
                    unit="대",
                    is_mandatory=True
                )
                resource_requirements.append(machine_req)
            
            # 작업자 요구사항
            if workers:
                worker_req = ResourceRequirement(
                    resource_type=ResourceType.WORKER,
                    resource_name="조립작업자",
                    required_quantity=1.0,
                    unit="명",
                    is_mandatory=True
                )
                resource_requirements.append(worker_req)
            
            process = AssemblyProcess(
                env=self.env,
                process_id=process_id,
                process_name=name,  # 'name' 대신 'process_name' 사용
                machines=machines,
                workers=workers,
                input_resources=input_resources,
                output_resources=output_resources,
                resource_requirements=resource_requirements,
                assembly_time=processing_time,
                products_per_cycle=batch_size
            )
            
            self.created_objects[process_id] = process
            logger.info(f"AssemblyProcess 객체 생성 완료: {process_id}")
            return process
            
        except KeyError as e:
            logger.error(f"AssemblyProcess 생성 중 필수 필드 누락: {e}")
            raise
        except Exception as e:
            logger.error(f"AssemblyProcess 생성 중 오류 발생: {e}")
            raise
    
    def create_transport_process(self, process_data: Dict[str, Any]) -> TransportProcess:
        """
        TransportProcess 객체를 생성합니다.
        
        Args:
            process_data: 운송 공정 데이터
            
        Returns:
            생성된 TransportProcess 객체
        """
        try:
            process_id = process_data['id']
            name = process_data['name']
            
            # 운송 자원 참조 가져오기
            transports = self._get_resources_by_ids(process_data.get('transports', []))
            
            # 운송 관련 시간 정보
            loading_time = process_data.get('loading_time', 0.0)
            transport_time = process_data.get('transport_time', 1.0)
            unloading_time = process_data.get('unloading_time', 0.0)
            cooldown_time = process_data.get('cooldown_time', 0.0)
            
            # 위치 정보
            from_location = process_data.get('from_location', 'UNKNOWN')
            to_location = process_data.get('to_location', 'UNKNOWN')
            
            # TransportProcess 생성을 위한 기본 매개변수들
            # machines와 workers는 transports를 사용하므로 빈 리스트로 설정
            machines = []
            workers = []
            input_resources = []  # 운송 공정은 일반적으로 입력 자원을 직접 사용하지 않음
            output_resources = []  # 운송 공정은 일반적으로 출력 자원을 직접 생성하지 않음
            resource_requirements = []  # 기본 자원 요구사항
            
            process = TransportProcess(
                env=self.env,
                process_id=process_id,
                process_name=name,  # 'name' 대신 'process_name' 사용
                machines=machines,
                workers=workers,
                input_resources=input_resources,
                output_resources=output_resources,
                resource_requirements=resource_requirements,
                loading_time=loading_time,
                transport_time=transport_time,
                unloading_time=unloading_time,
                cooldown_time=cooldown_time,
                from_location=from_location,
                to_location=to_location,
                resource_manager=self.resource_manager
            )
            
            # 추가 속성 설정
            process.transports = transports  # 운송 자원 설정
            
            self.created_objects[process_id] = process
            logger.info(f"TransportProcess 객체 생성 완료: {process_id}")
            return process
            
        except KeyError as e:
            logger.error(f"TransportProcess 생성 중 필수 필드 누락: {e}")
            raise
        except Exception as e:
            logger.error(f"TransportProcess 생성 중 오류 발생: {e}")
            raise
    
    def create_quality_control_process(self, process_data: Dict[str, Any]) -> QualityControlProcess:
        """
        QualityControlProcess 객체를 생성합니다.
        
        Args:
            process_data: 품질 관리 공정 데이터
            
        Returns:
            생성된 QualityControlProcess 객체
        """
        try:
            process_id = process_data['id']
            name = process_data['name']
            processing_time = process_data.get('processing_time', 1.0)
            batch_size = process_data.get('batch_size', 1)
            
            # 기계와 작업자 참조 가져오기
            machines = self._get_resources_by_ids(process_data.get('machines', []))
            workers = self._get_resources_by_ids(process_data.get('workers', []))
            
            # 입출력 자원 정보 - 딕셔너리 형태를 Resource 객체 리스트로 변환
            input_resources_data = process_data.get('input_resources', [])
            output_resources_data = process_data.get('output_resources', [])
            
            # input_resources를 Resource 객체 리스트로 변환
            input_resources = []
            if isinstance(input_resources_data, list):
                for resource_data in input_resources_data:
                    if isinstance(resource_data, dict):
                        product_id = resource_data.get('product_id')
                        quantity = resource_data.get('quantity', 1)
                        if product_id:
                            # 제품 자원을 찾아서 Resource 객체로 변환
                            product = self._find_product_by_id(product_id)
                            if product:
                                input_resources.append(product)
                            else:
                                logger.warning(f"입력 자원 객체를 찾을 수 없습니다: {product_id}")
            
            # output_resources를 Resource 객체 리스트로 변환
            output_resources = []
            if isinstance(output_resources_data, list):
                for resource_data in output_resources_data:
                    if isinstance(resource_data, dict):
                        product_id = resource_data.get('product_id')
                        quantity = resource_data.get('quantity', 1)
                        if product_id:
                            # 제품 자원을 찾아서 Resource 객체로 변환
                            product = self._find_product_by_id(product_id)
                            if product:
                                output_resources.append(product)
                            else:
                                logger.warning(f"출력 자원 객체를 찾을 수 없습니다: {product_id}")
            
            # 기본 자원 요구사항 생성
            from src.Resource.resource_base import ResourceRequirement, ResourceType
            resource_requirements = []
            
            # 기계 요구사항
            if machines:
                machine_req = ResourceRequirement(
                    resource_type=ResourceType.MACHINE,
                    name="검사기계",
                    required_quantity=1.0,
                    unit="대",
                    is_mandatory=True
                )
                resource_requirements.append(machine_req)
            
            # 작업자 요구사항
            if workers:
                worker_req = ResourceRequirement(
                    resource_type=ResourceType.WORKER,
                    resource_name="검사작업자",
                    required_quantity=1.0,
                    unit="명",
                    is_mandatory=True
                )
                resource_requirements.append(worker_req)
            
            process = QualityControlProcess(
                env=self.env,
                process_id=process_id,
                process_name=name,  # 'name' 대신 'process_name' 사용
                machines=machines,
                workers=workers,
                input_resources=input_resources,
                output_resources=output_resources,
                resource_requirements=resource_requirements,
                processing_time=processing_time,  # 'processing_time' 사용
                # products_per_cycle 제거됨 - output_resources의 수량 사용
            )
            
            self.created_objects[process_id] = process
            logger.info(f"QualityControlProcess 객체 생성 완료: {process_id}")
            return process
            
        except KeyError as e:
            logger.error(f"QualityControlProcess 생성 중 필수 필드 누락: {e}")
            raise
        except Exception as e:
            logger.error(f"QualityControlProcess 생성 중 오류 발생: {e}")
            raise
    
    def _get_resources_by_ids(self, resource_ids: List[str]) -> List[Any]:
        """
        ID 리스트로 자원 객체들을 가져옵니다.
        
        Args:
            resource_ids: 자원 ID 리스트
            
        Returns:
            자원 객체 리스트
        """
        resources = []
        for resource_id in resource_ids:
            if resource_id in self.created_objects:
                resources.append(self.created_objects[resource_id])
            else:
                logger.warning(f"자원을 찾을 수 없습니다: {resource_id}")
        
        return resources
    
    def _find_product_by_id(self, product_id: str) -> Optional[Product]:
        """
        제품 ID로 제품 객체를 찾습니다.
        
        Args:
            product_id: 제품 ID
            
        Returns:
            찾은 제품 객체 또는 None
        """
        return self.created_objects.get(product_id)
    
    def get_created_object(self, object_id: str) -> Optional[Any]:
        """
        생성된 객체를 ID로 가져옵니다.
        
        Args:
            object_id: 객체 ID
            
        Returns:
            생성된 객체 또는 None
        """
        return self.created_objects.get(object_id)
    
    def get_all_created_objects(self) -> Dict[str, Any]:
        """
        생성된 모든 객체를 반환합니다.
        
        Returns:
            생성된 객체들의 딕셔너리
        """
        return self.created_objects.copy()
    
    def clear_created_objects(self):
        """생성된 객체 목록을 초기화합니다."""
        self.created_objects.clear()
        logger.info("생성된 객체 목록이 초기화되었습니다.")
