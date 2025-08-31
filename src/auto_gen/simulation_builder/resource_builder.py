"""
Resource Builder Module

이 모듈은 ObjectFactory를 사용하여 시뮬레이션에 필요한 모든 자원 객체를 생성하고 관리합니다.
"""

from typing import Dict, List, Any
from src.auto_gen.config_parser.object_factory import ObjectFactory
from src.Resource.machine import Machine
from src.Resource.buffer import Buffer
from src.Resource.product import Product
from src.Resource.worker import Worker
from src.Resource.transport import Transport


class ResourceBuilder:
    """
    시뮬레이션에 필요한 모든 자원 객체를 생성하고 관리하는 클래스
    """
    
    def __init__(self, object_factory: ObjectFactory):
        """
        ResourceBuilder 초기화
        
        Args:
            object_factory: 객체 생성을 담당하는 ObjectFactory 인스턴스
        """
        self.object_factory = object_factory
        self.resources = {
            'machines': {},
            'buffers': {},
            'products': {},
            'workers': {},
            'transports': {}
        }
        
    def build_resources(self, config_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        설정 데이터를 기반으로 모든 자원을 빌드합니다.
        
        Args:
            config_data: config.yaml에서 파싱된 설정 데이터
            
        Returns:
            빌드된 자원들의 딕셔너리
        """
        # config.yaml의 실제 구조에 맞게 수정
        if 'process_info' in config_data and 'resources' in config_data['process_info']:
            resources_config = config_data['process_info']['resources']
            
            # 제품 생성
            if 'products' in resources_config:
                self._build_products(resources_config['products'])
                
            # 기계 생성
            if 'machines' in resources_config:
                self._build_machines(resources_config['machines'])
                
            # 버퍼 생성
            if 'buffers' in resources_config:
                self._build_buffers(resources_config['buffers'])
                
            # 작업자 생성
            if 'workers' in resources_config:
                self._build_workers(resources_config['workers'])
                
            # 운송 수단 생성
            if 'transports' in resources_config:
                self._build_transports(resources_config['transports'])
        
        # 기존 구조도 지원 (하위 호환성)
        else:
            # 제품 생성
            if 'products' in config_data:
                self._build_products(config_data['products'])
                
            # 기계 생성
            if 'machines' in config_data:
                self._build_machines(config_data['machines'])
                
            # 버퍼 생성
            if 'buffers' in config_data:
                self._build_buffers(config_data['buffers'])
                
            # 작업자 생성
            if 'workers' in config_data:
                self._build_workers(config_data['workers'])
                
            # 운송 수단 생성
            if 'transports' in config_data:
                self._build_transports(config_data['transports'])
            
        return self.resources
    
    def _build_products(self, products_config: Dict[str, Any]):
        """제품 객체들을 생성합니다."""
        # 제품 타입별로 처리
        for product_type, product_list in products_config.items():
            if isinstance(product_list, list):
                for product_config in product_list:
                    product_id = product_config['id']
                    # 제품 타입 정보 추가
                    product_config['product_type'] = product_type
                    product = self.object_factory.create_product(product_config)
                    self.resources['products'][product_id] = product
    
    def _build_machines(self, machines_config: List[Dict[str, Any]]):
        """기계 객체들을 생성합니다."""
        for machine_config in machines_config:
            machine_id = machine_config['id']
            machine = self.object_factory.create_machine(machine_config)
            self.resources['machines'][machine_id] = machine
            
    def _build_buffers(self, buffers_config: List[Dict[str, Any]]):
        """버퍼 객체들을 생성합니다."""
        for buffer_config in buffers_config:
            buffer_id = buffer_config['id']
            buffer = self.object_factory.create_buffer(buffer_config)
            self.resources['buffers'][buffer_id] = buffer
            
    def _build_workers(self, workers_config: List[Dict[str, Any]]):
        """작업자 객체들을 생성합니다."""
        for worker_config in workers_config:
            worker_id = worker_config['id']
            worker = self.object_factory.create_worker(worker_config)
            self.resources['workers'][worker_id] = worker
            
    def _build_transports(self, transports_config: List[Dict[str, Any]]):
        """운송 수단 객체들을 생성합니다."""
        for transport_config in transports_config:
            transport_id = transport_config['id']
            transport = self.object_factory.create_transport(transport_config)
            self.resources['transports'][transport_id] = transport
    
    def get_resource(self, resource_type: str, resource_id: str):
        """
        특정 자원을 반환합니다.
        
        Args:
            resource_type: 자원 타입 ('machines', 'buffers', 'products', 'workers', 'transports')
            resource_id: 자원 ID
            
        Returns:
            요청된 자원 객체
        """
        if resource_type in self.resources and resource_id in self.resources[resource_type]:
            return self.resources[resource_type][resource_id]
        return None
    
    def get_all_resources(self) -> Dict[str, Any]:
        """모든 자원을 반환합니다."""
        return self.resources
    
    def validate_resources(self) -> List[str]:
        """
        생성된 자원들의 유효성을 검증합니다.
        
        Returns:
            검증 오류 메시지 리스트
        """
        errors = []
        
        # 필수 자원 검증
        if not self.resources['machines']:
            errors.append("최소 하나의 기계가 필요합니다.")
            
        if not self.resources['products']:
            errors.append("최소 하나의 제품이 필요합니다.")
            
        # 자원 간 의존성 검증
        for machine_id, machine in self.resources['machines'].items():
            if hasattr(machine, 'required_skills') and machine.required_skills:
                for skill in machine.required_skills:
                    if not any(hasattr(worker, 'skills') and skill in worker.skills 
                              for worker in self.resources['workers'].values()):
                        errors.append(f"기계 {machine_id}에 필요한 스킬 {skill}을 가진 작업자가 없습니다.")
        
        return errors
