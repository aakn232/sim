# -*- coding: utf-8 -*-
"""
JSON 입력 파서

제조 시뮬레이션을 위한 JSON 입력 데이터를 파싱하고 검증합니다.
"""

import json
import jsonschema
from pathlib import Path
from typing import Dict, Any, List, Optional
import os

class JsonParseError(Exception):
    """JSON 파싱 중 발생하는 에러"""
    pass

class JsonValidationError(Exception):
    """JSON 검증 중 발생하는 에러"""  
    pass

class ManufacturingJsonParser:
    """제조 시뮬레이션용 JSON 파서 및 검증기"""
    
    def __init__(self, schema_path: Optional[str] = None):
        """
        Args:
            schema_path: JSON 스키마 파일 경로. None이면 기본 스키마 사용
        """
        if schema_path is None:
            # 기본 스키마 경로 설정
            current_dir = Path(__file__).parent
            schema_path = current_dir / "schema" / "refrigerator_schema.json"
        
        self.schema_path = Path(schema_path)
        self.schema = self._load_schema()
    
    def _load_schema(self) -> Dict[str, Any]:
        """JSON 스키마 파일을 로드합니다."""
        try:
            with open(self.schema_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            raise JsonParseError(f"스키마 파일을 찾을 수 없습니다: {self.schema_path}")
        except json.JSONDecodeError as e:
            raise JsonParseError(f"스키마 파일 파싱 에러: {e}")
    
    def parse_json_file(self, file_path: str) -> Dict[str, Any]:
        """JSON 파일을 파싱하고 검증합니다.
        
        Args:
            file_path: JSON 파일 경로
            
        Returns:
            파싱된 JSON 데이터 딕셔너리
            
        Raises:
            JsonParseError: JSON 파일 파싱 실패
            JsonValidationError: JSON 스키마 검증 실패
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
        except FileNotFoundError:
            raise JsonParseError(f"JSON 파일을 찾을 수 없습니다: {file_path}")
        except json.JSONDecodeError as e:
            raise JsonParseError(f"JSON 파일 파싱 에러: {e}")
        
        return self.validate_data(data)
    
    def parse_json_string(self, json_string: str) -> Dict[str, Any]:
        """JSON 문자열을 파싱하고 검증합니다.
        
        Args:
            json_string: JSON 문자열
            
        Returns:
            파싱된 JSON 데이터 딕셔너리
            
        Raises:
            JsonParseError: JSON 문자열 파싱 실패
            JsonValidationError: JSON 스키마 검증 실패
        """
        try:
            data = json.loads(json_string)
        except json.JSONDecodeError as e:
            raise JsonParseError(f"JSON 문자열 파싱 에러: {e}")
        
        return self.validate_data(data)
    
    def validate_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """JSON 데이터를 스키마에 따라 검증합니다.
        
        Args:
            data: 검증할 JSON 데이터
            
        Returns:
            검증된 JSON 데이터
            
        Raises:
            JsonValidationError: 스키마 검증 실패
        """
        try:
            jsonschema.validate(instance=data, schema=self.schema)
            return data
        except jsonschema.ValidationError as e:
            raise JsonValidationError(f"JSON 스키마 검증 실패: {e.message}")
        except jsonschema.SchemaError as e:
            raise JsonValidationError(f"스키마 에러: {e.message}")
    
    def extract_products(self, data: Dict[str, Any]) -> Dict[str, List[Dict[str, Any]]]:
        """제품 정보를 추출합니다.
        
        Args:
            data: JSON 데이터
            
        Returns:
            제품 카테고리별 딕셔너리
        """
        products = data.get("products", {})
        return {
            "raw_materials": products.get("raw_materials", []),
            "semi_finished": products.get("semi_finished", []),
            "finished_products": products.get("finished_products", [])
        }
    
    def extract_resources(self, data: Dict[str, Any]) -> Dict[str, List[Dict[str, Any]]]:
        """자원 정보를 추출합니다.
        
        Args:
            data: JSON 데이터
            
        Returns:
            자원 타입별 딕셔너리
        """
        resources = data.get("resources", {})
        return {
            "machines": resources.get("machines", []),
            "transport": resources.get("transport", []),
            "buffers": resources.get("buffers", [])
        }
    
    def extract_processes(self, data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """공정 정보를 추출합니다.
        
        Args:
            data: JSON 데이터
            
        Returns:
            공정 정보 리스트
        """
        return data.get("processes", [])
    
    def extract_workflows(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """워크플로우 정보를 추출합니다.
        
        Args:
            data: JSON 데이터
            
        Returns:
            워크플로우 설정 딕셔너리
        """
        return data.get("workflows", {})
    
    def get_processes_by_line(self, data: Dict[str, Any], line_id: int) -> List[Dict[str, Any]]:
        """특정 라인의 공정들을 추출합니다.
        
        Args:
            data: JSON 데이터
            line_id: 라인 ID (0-3)
            
        Returns:
            해당 라인의 공정 리스트
        """
        processes = self.extract_processes(data)
        return [p for p in processes if p.get("line_id") == line_id]
    
    def get_processes_by_type(self, data: Dict[str, Any], process_type: str) -> List[Dict[str, Any]]:
        """특정 타입의 공정들을 추출합니다.
        
        Args:
            data: JSON 데이터
            process_type: 공정 타입 ("manufacturing", "assembly", "transport", "quality_control")
            
        Returns:
            해당 타입의 공정 리스트
        """
        processes = self.extract_processes(data)
        return [p for p in processes if p.get("process_type") == process_type]