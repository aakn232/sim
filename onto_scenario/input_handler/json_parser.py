# -*- coding: utf-8 -*-
"""
JSON/YAML 파서 모듈

제조 시뮬레이션을 위한 JSON/YAML 입력 파일을 파싱하여
구조화된 Python 데이터 객체로 변환합니다.
"""

import json
import yaml
import os
from typing import Dict, List, Any, Optional, Union
from pathlib import Path
import jsonschema
from jsonschema import validate, ValidationError


class ProcessInfoParser:
    """제조공정 정보를 담은 JSON/YAML 파일을 파싱하는 클래스"""
    
    def __init__(self, schema_path: Optional[str] = None):
        """
        파서 초기화
        
        Args:
            schema_path: JSON Schema 파일 경로 (선택적)
        """
        self.schema_path = schema_path
        self.schema = None
        
        if schema_path and os.path.exists(schema_path):
            self.load_schema(schema_path)
    
    def load_schema(self, schema_path: str) -> None:
        """
        JSON Schema 파일을 로드합니다.
        
        Args:
            schema_path: JSON Schema 파일 경로
            
        Raises:
            FileNotFoundError: 스키마 파일이 존재하지 않는 경우
            json.JSONDecodeError: 스키마 파일이 유효하지 않은 JSON인 경우
        """
        try:
            with open(schema_path, 'r', encoding='utf-8') as f:
                self.schema = json.load(f)
            print(f"✓ JSON Schema 로드 완료: {schema_path}")
        except FileNotFoundError:
            raise FileNotFoundError(f"JSON Schema 파일을 찾을 수 없습니다: {schema_path}")
        except json.JSONDecodeError as e:
            raise json.JSONDecodeError(f"JSON Schema 파일이 유효하지 않습니다: {e}")
    
    def parse_file(self, file_path: str) -> Dict[str, Any]:
        """
        JSON 또는 YAML 파일을 파싱합니다.
        
        Args:
            file_path: 파싱할 파일 경로
            
        Returns:
            Dict[str, Any]: 파싱된 데이터
            
        Raises:
            FileNotFoundError: 파일이 존재하지 않는 경우
            ValueError: 지원하지 않는 파일 형식인 경우
            ValidationError: 스키마 검증 실패한 경우
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"입력 파일을 찾을 수 없습니다: {file_path}")
        
        file_path = Path(file_path)
        file_extension = file_path.suffix.lower()
        
        # 파일 형식에 따라 파싱
        if file_extension == '.json':
            data = self._parse_json(file_path)
        elif file_extension in ['.yaml', '.yml']:
            data = self._parse_yaml(file_path)
        else:
            raise ValueError(f"지원하지 않는 파일 형식입니다: {file_extension}")
        
        # 스키마 검증 (스키마가 로드된 경우에만)
        if self.schema:
            self.validate_data(data)
        
        print(f"✓ 파일 파싱 완료: {file_path}")
        return data
    
    def _parse_json(self, file_path: Path) -> Dict[str, Any]:
        """
        JSON 파일을 파싱합니다.
        
        Args:
            file_path: JSON 파일 경로
            
        Returns:
            Dict[str, Any]: 파싱된 데이터
            
        Raises:
            json.JSONDecodeError: JSON 파일이 유효하지 않은 경우
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except json.JSONDecodeError as e:
            raise json.JSONDecodeError(f"JSON 파일이 유효하지 않습니다 ({file_path}): {e}")
    
    def _parse_yaml(self, file_path: Path) -> Dict[str, Any]:
        """
        YAML 파일을 파싱합니다.
        
        Args:
            file_path: YAML 파일 경로
            
        Returns:
            Dict[str, Any]: 파싱된 데이터
            
        Raises:
            yaml.YAMLError: YAML 파일이 유효하지 않은 경우
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f)
        except yaml.YAMLError as e:
            raise yaml.YAMLError(f"YAML 파일이 유효하지 않습니다 ({file_path}): {e}")
    
    def validate_data(self, data: Dict[str, Any]) -> None:
        """
        데이터를 스키마와 비교하여 검증합니다.
        
        Args:
            data: 검증할 데이터
            
        Raises:
            ValidationError: 스키마 검증 실패한 경우
        """
        if not self.schema:
            print("⚠ 스키마가 로드되지 않았습니다. 스키마 검증을 건너뜁니다.")
            return
        
        try:
            validate(instance=data, schema=self.schema)
            print("✓ 스키마 검증 통과")
        except ValidationError as e:
            raise ValidationError(f"스키마 검증 실패: {e.message}")
    
    def extract_processes(self, data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        파싱된 데이터에서 프로세스 정보를 추출합니다.
        
        Args:
            data: 파싱된 데이터
            
        Returns:
            List[Dict[str, Any]]: 프로세스 정보 리스트
        """
        processes = data.get('processes', [])
        print(f"✓ 프로세스 {len(processes)}개 추출 완료")
        return processes
    
    def extract_resources(self, data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        파싱된 데이터에서 리소스 정보를 추출합니다.
        
        Args:
            data: 파싱된 데이터
            
        Returns:
            List[Dict[str, Any]]: 리소스 정보 리스트
        """
        resources = data.get('resources', [])
        print(f"✓ 리소스 {len(resources)}개 추출 완료")
        return resources
    
    def extract_flows(self, data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        파싱된 데이터에서 플로우 정보를 추출합니다.
        
        Args:
            data: 파싱된 데이터
            
        Returns:
            List[Dict[str, Any]]: 플로우 정보 리스트
        """
        flows = data.get('flows', [])
        print(f"✓ 플로우 {len(flows)}개 추출 완료")
        return flows
    
    def extract_simulation_info(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        파싱된 데이터에서 시뮬레이션 정보를 추출합니다.
        
        Args:
            data: 파싱된 데이터
            
        Returns:
            Dict[str, Any]: 시뮬레이션 정보
        """
        simulation_info = data.get('simulation_info', {})
        print(f"✓ 시뮬레이션 정보 추출 완료: {simulation_info.get('simulation_name', 'Unknown')}")
        return simulation_info
    
    def get_summary(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        파싱된 데이터의 요약 정보를 반환합니다.
        
        Args:
            data: 파싱된 데이터
            
        Returns:
            Dict[str, Any]: 요약 정보
        """
        processes = self.extract_processes(data)
        resources = self.extract_resources(data)
        flows = self.extract_flows(data)
        simulation_info = self.extract_simulation_info(data)
        
        # 프로세스 타입별 카운트
        process_types = {}
        for process in processes:
            ptype = process.get('process_type', 'unknown')
            process_types[ptype] = process_types.get(ptype, 0) + 1
        
        # 리소스 타입별 카운트
        resource_types = {}
        for resource in resources:
            rtype = resource.get('resource_type', 'unknown')
            resource_types[rtype] = resource_types.get(rtype, 0) + 1
        
        # 플로우 타입별 카운트
        flow_types = {}
        for flow in flows:
            ftype = flow.get('flow_type', 'unknown')
            flow_types[ftype] = flow_types.get(ftype, 0) + 1
        
        return {
            'simulation_info': simulation_info,
            'summary': {
                'total_processes': len(processes),
                'total_resources': len(resources),
                'total_flows': len(flows),
                'process_types': process_types,
                'resource_types': resource_types,
                'flow_types': flow_types
            }
        }


# 편의 함수들
def parse_manufacturing_config(file_path: str, schema_path: Optional[str] = None) -> Dict[str, Any]:
    """
    제조 시뮬레이션 설정 파일을 파싱하는 편의 함수
    
    Args:
        file_path: 파싱할 파일 경로
        schema_path: JSON Schema 파일 경로 (선택적)
        
    Returns:
        Dict[str, Any]: 파싱된 데이터
    """
    parser = ProcessInfoParser(schema_path)
    return parser.parse_file(file_path)


def validate_manufacturing_config(data: Dict[str, Any], schema_path: str) -> bool:
    """
    제조 시뮬레이션 설정 데이터를 스키마로 검증하는 편의 함수
    
    Args:
        data: 검증할 데이터
        schema_path: JSON Schema 파일 경로
        
    Returns:
        bool: 검증 성공 여부
    """
    try:
        parser = ProcessInfoParser(schema_path)
        parser.validate_data(data)
        return True
    except (ValidationError, FileNotFoundError, json.JSONDecodeError):
        return False


if __name__ == "__main__":
    # 테스트용 코드
    import sys
    import os
    
    # 프로젝트 루트를 파이썬 모듈 검색 경로에 추가
    project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    sys.path.insert(0, project_root)
    
    # 샘플 파일 테스트
    config_dir = os.path.join(os.path.dirname(__file__), '..', 'config')
    input_data_dir = os.path.join(os.path.dirname(__file__), '..', 'input_data')
    
    schema_path = os.path.join(config_dir, 'manufacturing_schema.json')
    sample_json_path = os.path.join(input_data_dir, 'refrigerator_manufacturing_sample.json')
    sample_yaml_path = os.path.join(input_data_dir, 'simple_manufacturing_sample.yaml')
    
    print("=== Process Information Parser 테스트 ===")
    
    try:
        # JSON 샘플 파싱 테스트
        if os.path.exists(sample_json_path):
            print(f"\n--- JSON 샘플 파싱 테스트 ---")
            parser = ProcessInfoParser(schema_path if os.path.exists(schema_path) else None)
            data = parser.parse_file(sample_json_path)
            summary = parser.get_summary(data)
            print(f"요약: {summary}")
        
        # YAML 샘플 파싱 테스트
        if os.path.exists(sample_yaml_path):
            print(f"\n--- YAML 샘플 파싱 테스트 ---")
            parser = ProcessInfoParser(schema_path if os.path.exists(schema_path) else None)
            data = parser.parse_file(sample_yaml_path)
            summary = parser.get_summary(data)
            print(f"요약: {summary}")
        
        print("\n✅ 모든 테스트 완료")
        
    except Exception as e:
        print(f"\n❌ 테스트 실패: {e}")
        import traceback
        traceback.print_exc()