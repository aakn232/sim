"""
YAML 설정 파일 파싱 모듈

config.yaml 파일을 읽고 파싱하여 시뮬레이션 객체 생성을 위한 데이터를 제공합니다.
"""

import yaml
import os
from pathlib import Path
from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)


class ConfigParser:
    """YAML 설정 파일을 파싱하는 클래스"""
    
    def __init__(self, config_path: Optional[str] = None):
        """
        ConfigParser 초기화
        
        Args:
            config_path: 설정 파일 경로 (기본값: 프로젝트 루트의 config.yaml)
        """
        if config_path is None:
            # 프로젝트 루트 디렉토리에서 config.yaml 찾기
            project_root = Path(__file__).parent.parent.parent.parent
            config_path = project_root / "config.yaml"
        
        self.config_path = Path(config_path)
        self.config_data = None
        
        if not self.config_path.exists():
            raise FileNotFoundError(f"설정 파일을 찾을 수 없습니다: {self.config_path}")
    
    def parse_config(self) -> Dict[str, Any]:
        """
        YAML 설정 파일을 파싱합니다.
        
        Returns:
            파싱된 설정 데이터 딕셔너리
            
        Raises:
            yaml.YAMLError: YAML 파싱 오류
            FileNotFoundError: 설정 파일을 찾을 수 없음
        """
        try:
            logger.info(f"설정 파일 파싱 시작: {self.config_path}")
            
            with open(self.config_path, 'r', encoding='utf-8') as file:
                self.config_data = yaml.safe_load(file)
            
            if self.config_data is None:
                raise ValueError("설정 파일이 비어있거나 잘못된 형식입니다.")
            
            # 필수 섹션 검증
            self._validate_config_structure()
            
            logger.info("설정 파일 파싱 완료")
            return self.config_data
            
        except yaml.YAMLError as e:
            logger.error(f"YAML 파싱 오류: {e}")
            raise
        except Exception as e:
            logger.error(f"설정 파일 파싱 중 오류 발생: {e}")
            raise
    
    def _validate_config_structure(self):
        """설정 파일의 기본 구조를 검증합니다."""
        required_sections = [
            'process_info',
            'process_info.resources',
            'process_info.processes',
            'process_info.workflows',
            'process_info.supply_system'
        ]
        
        for section in required_sections:
            keys = section.split('.')
            current = self.config_data
            
            for key in keys:
                if key not in current:
                    raise ValueError(f"필수 섹션이 누락되었습니다: {section}")
                current = current[key]
    
    def get_metadata(self) -> Dict[str, Any]:
        """시뮬레이션 메타데이터를 반환합니다."""
        return self.config_data.get('process_info', {}).get('metadata', {})
    
    def get_global_config(self) -> Dict[str, Any]:
        """전역 설정을 반환합니다."""
        return self.config_data.get('process_info', {}).get('global_config', {})
    
    def get_resources(self) -> Dict[str, Any]:
        """자원 정의를 반환합니다."""
        return self.config_data.get('process_info', {}).get('resources', {})
    
    def get_processes(self) -> Dict[str, Any]:
        """공정 정의를 반환합니다."""
        return self.config_data.get('process_info', {}).get('processes', {})
    
    def get_workflows(self) -> list:
        """워크플로우 정의를 반환합니다."""
        return self.config_data.get('process_info', {}).get('workflows', [])
    
    def get_supply_system(self) -> Dict[str, Any]:
        """자재 공급 시스템 정의를 반환합니다."""
        return self.config_data.get('process_info', {}).get('supply_system', {})
    
    def get_products(self) -> list:
        """제품 자원 목록을 반환합니다."""
        resources = self.get_resources()
        products = []
        
        # 원자재
        products.extend(resources.get('products', {}).get('raw_materials', []))
        # 중간제품
        products.extend(resources.get('products', {}).get('semi_finished', []))
        # 완성품
        products.extend(resources.get('products', {}).get('finished_product', []))
        
        return products
    
    def get_machines(self) -> list:
        """기계 자원 목록을 반환합니다."""
        resources = self.get_resources()
        machines = []
        
        # 일반 기계
        machines.extend(resources.get('machines', []))
        # 프레스 기계
        machines.extend(resources.get('press_machines', []))
        # 창고 장비
        machines.extend(resources.get('warehouse_equipment', []))
        
        return machines
    
    def get_buffers(self) -> list:
        """버퍼 자원 목록을 반환합니다."""
        return self.get_resources().get('buffers', [])
    
    def get_workers(self) -> list:
        """작업자 자원 목록을 반환합니다."""
        return self.get_resources().get('workers', [])
    
    def get_transports(self) -> list:
        """운송 자원 목록을 반환합니다."""
        return self.get_resources().get('transports', [])
    
    def get_manufacturing_processes(self) -> list:
        """제조 공정 목록을 반환합니다."""
        return self.get_processes().get('manufacturing_processes', [])
    
    def get_assembly_processes(self) -> list:
        """조립 공정 목록을 반환합니다."""
        return self.get_processes().get('assembly_processes', [])
    
    def get_quality_control_processes(self) -> list:
        """품질 관리 공정 목록을 반환합니다."""
        return self.get_processes().get('quality_control_processes', [])
    
    def get_transport_processes(self) -> list:
        """운송 공정 목록을 반환합니다."""
        return self.get_processes().get('transport_processes', [])
    
    def get_workflow_by_id(self, workflow_id: str) -> Optional[Dict[str, Any]]:
        """ID로 워크플로우를 찾습니다."""
        workflows = self.get_workflows()
        for workflow in workflows:
            if workflow.get('id') == workflow_id:
                return workflow
        return None
    
    def get_process_by_id(self, process_id: str) -> Optional[Dict[str, Any]]:
        """ID로 공정을 찾습니다."""
        # 모든 공정 타입에서 검색
        all_processes = []
        all_processes.extend(self.get_manufacturing_processes())
        all_processes.extend(self.get_assembly_processes())
        all_processes.extend(self.get_transport_processes())
        
        for process in all_processes:
            if process.get('id') == process_id:
                return process
        return None
    
    def get_resource_by_id(self, resource_id: str) -> Optional[Dict[str, Any]]:
        """ID로 자원을 찾습니다."""
        # 모든 자원 타입에서 검색
        all_resources = []
        all_resources.extend(self.get_products())
        all_resources.extend(self.get_machines())
        all_resources.extend(self.get_buffers())
        all_resources.extend(self.get_workers())
        all_resources.extend(self.get_transports())
        
        for resource in all_resources:
            if resource.get('id') == resource_id:
                return resource
        return None
