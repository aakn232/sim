"""
Process Builder Module

이 모듈은 ObjectFactory를 사용하여 config.yaml에 정의된 모든 공정 객체를 생성합니다.
"""

from typing import Dict, List, Any
from src.auto_gen.config_parser.object_factory import ObjectFactory
from src.Processes.manufacturing_process import ManufacturingProcess
from src.Processes.assembly_process import AssemblyProcess
from src.Processes.quality_control_process import QualityControlProcess
from src.Processes.transport_process import TransportProcess
from src.Processes.supply import MaterialSupplyManager, SupplyRoute


class ProcessBuilder:
    """
    시뮬레이션에 필요한 모든 공정 객체를 생성하는 클래스
    """
    
    def __init__(self, object_factory: ObjectFactory):
        """
        ProcessBuilder 초기화
        
        Args:
            object_factory: 객체 생성을 담당하는 ObjectFactory 인스턴스
        """
        self.object_factory = object_factory
        self.processes = {
            'manufacturing': {},
            'assembly': {},
            'quality_control': {},
            'transport': {},
            'supply': {}
        }
        
    def build_processes(self, config_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        설정 데이터를 기반으로 모든 공정을 빌드합니다.
        
        Args:
            config_data: config.yaml에서 파싱된 설정 데이터
            
        Returns:
            빌드된 공정들의 딕셔너리
        """
        # config.yaml의 실제 구조에 맞게 수정
        if 'process_info' in config_data and 'processes' in config_data['process_info']:
            processes_config = config_data['process_info']['processes']
            self._build_all_processes(processes_config)
            
        # 기존 구조도 지원 (하위 호환성)
        elif 'processes' in config_data:
            self._build_all_processes(config_data['processes'])
            
        return self.processes
    
    def _build_all_processes(self, processes_config: Dict[str, Any]):
        """모든 공정을 process_type에 따라 분류하여 빌드합니다."""
        # manufacturing_processes 섹션이 있는 경우
        if 'manufacturing_processes' in processes_config:
            for process_config in processes_config['manufacturing_processes']:
                self._create_process_by_type(process_config)
        
        # transport_processes 섹션이 있는 경우
        if 'transport_processes' in processes_config:
            for process_config in processes_config['transport_processes']:
                self._create_process_by_type(process_config)
        
        # 기타 공정들 (process_type으로 분류)
        for section_name, section_data in processes_config.items():
            if section_name not in ['manufacturing_processes', 'transport_processes']:
                if isinstance(section_data, list):
                    for process_config in section_data:
                        self._create_process_by_type(process_config)
    
    def _create_process_by_type(self, process_config: Dict[str, Any]):
        """공정의 process_type에 따라 적절한 객체를 생성합니다."""
        process_id = process_config['id']
        process_type = process_config.get('process_type', 'MANUFACTURING')
        
        try:
            if process_type == 'MANUFACTURING':
                process = self.object_factory.create_manufacturing_process(process_config)
                self.processes['manufacturing'][process_id] = process
            elif process_type == 'ASSEMBLY':
                process = self.object_factory.create_assembly_process(process_config)
                self.processes['assembly'][process_id] = process
            elif process_type == 'QUALITY_CONTROL':
                process = self.object_factory.create_quality_control_process(process_config)
                self.processes['quality_control'][process_id] = process
            elif process_type == 'TRANSPORT':
                process = self.object_factory.create_transport_process(process_config)
                self.processes['transport'][process_id] = process
            else:
                # 기본적으로 manufacturing으로 처리
                process = self.object_factory.create_manufacturing_process(process_config)
                self.processes['manufacturing'][process_id] = process
                
        except Exception as e:
            print(f"경고: 공정 {process_id} 생성 실패 - {e}")
    
    def _build_manufacturing_processes(self, processes_config: List[Dict[str, Any]]):
        """제조 공정 객체들을 생성합니다."""
        for process_config in processes_config:
            process_id = process_config['id']
            process = self.object_factory.create_manufacturing_process(process_config)
            self.processes['manufacturing'][process_id] = process
            
    def _build_assembly_processes(self, processes_config: List[Dict[str, Any]]):
        """조립 공정 객체들을 생성합니다."""
        for process_config in processes_config:
            process_id = process_config['id']
            process = self.object_factory.create_assembly_process(process_config)
            self.processes['assembly'][process_id] = process
            
    def _build_quality_control_processes(self, processes_config: List[Dict[str, Any]]):
        """품질 관리 공정 객체들을 생성합니다."""
        for process_config in processes_config:
            process_id = process_config['id']
            process = self.object_factory.create_quality_control_process(process_config)
            self.processes['quality_control'][process_id] = process
            
    def _build_transport_processes(self, processes_config: List[Dict[str, Any]]):
        """운송 공정 객체들을 생성합니다."""
        for process_config in processes_config:
            process_id = process_config['id']
            process = self.object_factory.create_transport_process(process_config)
            self.processes['transport'][process_id] = process
            
    def _build_supply_management(self, supply_config: Dict[str, Any]):
        """자재 공급 관리 시스템을 생성합니다."""
        if 'material_supply_manager' in supply_config:
            manager_config = supply_config['material_supply_manager']
            manager = self.object_factory.create_material_supply_manager(manager_config)
            self.processes['supply']['material_supply_manager'] = manager
            
        if 'supply_routes' in supply_config:
            routes = []
            for route_config in supply_config['supply_routes']:
                route = self.object_factory.create_supply_route(route_config)
                routes.append(route)
            self.processes['supply']['supply_routes'] = routes
    
    def get_process(self, process_type: str, process_id: str):
        """
        특정 공정을 반환합니다.
        
        Args:
            process_type: 공정 타입 ('manufacturing', 'assembly', 'quality_control', 'transport', 'supply')
            process_id: 공정 ID
            
        Returns:
            요청된 공정 객체
        """
        if process_type in self.processes and process_id in self.processes[process_type]:
            return self.processes[process_type][process_id]
        return None
    
    def get_all_processes(self) -> Dict[str, Any]:
        """모든 공정을 반환합니다."""
        return self.processes
    
    def get_processes_by_type(self, process_type: str) -> Dict[str, Any]:
        """
        특정 타입의 모든 공정을 반환합니다.
        
        Args:
            process_type: 공정 타입
            
        Returns:
            해당 타입의 공정들
        """
        return self.processes.get(process_type, {})
    
    def validate_processes(self) -> List[str]:
        """
        생성된 공정들의 유효성을 검증합니다.
        
        Returns:
            검증 오류 메시지 리스트
        """
        errors = []
        
        # 필수 공정 검증
        if not self.processes['manufacturing']:
            errors.append("최소 하나의 제조 공정이 필요합니다.")
            
        # 공정 간 의존성 검증
        for process_type, processes in self.processes.items():
            for process_id, process in processes.items():
                if hasattr(process, 'required_resources'):
                    for resource_type, resource_id in process.required_resources.items():
                        if not resource_id:
                            errors.append(f"공정 {process_id}에 필요한 자원 {resource_type}이 정의되지 않았습니다.")
        
        return errors
    
    def get_processes_by_category(self) -> List[dict]:
        """
        공정들을 카테고리별로 그룹화하여 반환합니다.
        
        Returns:
            공정 분류별로 그룹화된 딕셔너리 리스트
        """
        sequence = []
        
        # 제조 공정
        if self.processes['manufacturing']:
            sequence.append({
                'category': 'manufacturing',
                'processes': list(self.processes['manufacturing'].keys())
            })
        
        # 조립 공정
        if self.processes['assembly']:
            sequence.append({
                'category': 'assembly',
                'processes': list(self.processes['assembly'].keys())
            })
        
        # 품질 관리 공정
        if self.processes['quality_control']:
            sequence.append({
                'category': 'quality_control',
                'processes': list(self.processes['quality_control'].keys())
            })
        
        return sequence
