# -*- coding: utf-8 -*-
"""
통합 입력 처리기

JSON 입력 데이터를 파싱, 검증하고 온톨로지 인스턴스화를 위한 구조화된 데이터를 제공합니다.
"""

from typing import Dict, Any, List, Tuple, Optional
from pathlib import Path
import logging

from .json_parser import ManufacturingJsonParser, JsonParseError, JsonValidationError
from .data_validator import ManufacturingDataValidator, DataValidationError

# 로깅 설정
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class InputProcessingError(Exception):
    """입력 처리 중 발생하는 에러"""
    pass

class ManufacturingInputHandler:
    """제조 시뮬레이션용 통합 입력 처리기
    
    JSON 입력부터 온톨로지 인스턴스화까지의 전체 입력 처리 파이프라인을 담당합니다.
    """
    
    def __init__(self, schema_path: Optional[str] = None, strict_validation: bool = True):
        """
        Args:
            schema_path: JSON 스키마 파일 경로
            strict_validation: 엄격한 검증 모드 (경고도 에러로 처리)
        """
        self.parser = ManufacturingJsonParser(schema_path)
        self.validator = ManufacturingDataValidator()
        self.strict_validation = strict_validation
        self.processed_data: Optional[Dict[str, Any]] = None
        
    def process_json_file(self, file_path: str) -> Dict[str, Any]:
        """JSON 파일을 처리합니다.
        
        Args:
            file_path: JSON 파일 경로
            
        Returns:
            처리된 데이터 딕셔너리
            
        Raises:
            InputProcessingError: 입력 처리 실패
        """
        try:
            logger.info(f"JSON 파일 처리 시작: {file_path}")
            
            # 1단계: JSON 파싱 및 스키마 검증
            data = self.parser.parse_json_file(file_path)
            logger.info("JSON 파싱 및 스키마 검증 완료")
            
            # 2단계: 데이터 무결성 검증
            is_valid, errors, warnings = self.validator.validate_all(data)
            
            # 에러 처리
            if errors:
                error_msg = "\\n".join(errors)
                logger.error(f"데이터 검증 실패:\\n{error_msg}")
                raise InputProcessingError(f"데이터 검증 실패: {error_msg}")
            
            # 경고 처리
            if warnings:
                warning_msg = "\\n".join(warnings)
                logger.warning(f"데이터 검증 경고:\\n{warning_msg}")
                if self.strict_validation:
                    raise InputProcessingError(f"데이터 검증 경고 (엄격 모드): {warning_msg}")
            
            logger.info("데이터 검증 완료")
            
            # 3단계: 데이터 구조화
            structured_data = self._structure_data(data)
            self.processed_data = structured_data
            
            logger.info("입력 데이터 처리 완료")
            return structured_data
            
        except (JsonParseError, JsonValidationError) as e:
            logger.error(f"JSON 처리 에러: {e}")
            raise InputProcessingError(f"JSON 처리 에러: {e}")
        except Exception as e:
            logger.error(f"예상치 못한 에러: {e}")
            raise InputProcessingError(f"입력 처리 중 예상치 못한 에러: {e}")
    
    def process_json_string(self, json_string: str) -> Dict[str, Any]:
        """JSON 문자열을 처리합니다.
        
        Args:
            json_string: JSON 문자열
            
        Returns:
            처리된 데이터 딕셔너리
        """
        try:
            logger.info("JSON 문자열 처리 시작")
            
            # JSON 파싱 및 검증
            data = self.parser.parse_json_string(json_string)
            
            # 데이터 검증 및 구조화 (process_json_file과 동일)
            is_valid, errors, warnings = self.validator.validate_all(data)
            
            if errors:
                error_msg = "\\n".join(errors)
                raise InputProcessingError(f"데이터 검증 실패: {error_msg}")
            
            if warnings and self.strict_validation:
                warning_msg = "\\n".join(warnings)
                raise InputProcessingError(f"데이터 검증 경고 (엄격 모드): {warning_msg}")
            
            structured_data = self._structure_data(data)
            self.processed_data = structured_data
            
            logger.info("JSON 문자열 처리 완료")
            return structured_data
            
        except (JsonParseError, JsonValidationError) as e:
            raise InputProcessingError(f"JSON 처리 에러: {e}")
    
    def _structure_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """데이터를 온톨로지 인스턴스화에 적합한 구조로 변환합니다.
        
        Args:
            data: 원본 JSON 데이터
            
        Returns:
            구조화된 데이터
        """
        structured = {
            "metadata": data.get("metadata", {}),
            "entities": self._extract_entities(data),
            "relationships": self._extract_relationships(data),
            "workflows": self._extract_workflow_structure(data)
        }
        
        return structured
    
    def _extract_entities(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """모든 엔티티 정보를 추출합니다."""
        entities = {
            "products": {},
            "resources": {},  
            "processes": {}
        }
        
        # 제품 엔티티
        products = data.get("products", {})
        for category in ["raw_materials", "semi_finished", "finished_products"]:
            for product in products.get(category, []):
                product_id = product["id"]
                entities["products"][product_id] = {
                    "id": product_id,
                    "name": product["name"],
                    "korean_name": product["korean_name"],
                    "category": category,
                    "specifications": product.get("specifications", {})
                }
        
        # 자원 엔티티  
        resources = data.get("resources", {})
        for category in ["machines", "transport", "buffers"]:
            for resource in resources.get(category, []):
                resource_id = resource["id"]
                entities["resources"][resource_id] = {
                    "id": resource_id,
                    "name": resource["name"],
                    "korean_name": resource["korean_name"],
                    "category": category,
                    "type": resource.get(f"{category[:-1]}_type", ""),  # machine_type, transport_type, buffer_type
                    "capacity": resource.get("capacity", 1),
                    "location": resource.get("location", ""),
                    "properties": {k: v for k, v in resource.items() 
                                 if k not in ["id", "name", "korean_name", "capacity", "location"]}
                }
        
        # 공정 엔티티
        for process in data.get("processes", []):
            process_id = process["id"]
            entities["processes"][process_id] = {
                "id": process_id,
                "name": process["name"],
                "korean_name": process["korean_name"],
                "process_type": process["process_type"],
                "processing_time": process["processing_time"],
                "line_id": process["line_id"],
                "inputs": process.get("inputs", []),
                "outputs": process.get("outputs", []),
                "required_resources": process.get("required_resources", []),
                "buffer_mappings": process.get("buffer_mappings", {}),
                "transport_info": process.get("transport_info", {})
            }
        
        return entities
    
    def _extract_relationships(self, data: Dict[str, Any]) -> Dict[str, List[Dict[str, Any]]]:
        """엔티티 간 관계를 추출합니다."""
        relationships = {
            "process_input": [],      # 공정 → 입력 제품
            "process_output": [],     # 공정 → 출력 제품  
            "process_resource": [],   # 공정 → 자원
            "process_sequence": [],   # 공정 → 공정 (순서)
            "buffer_mapping": []      # 공정 → 버퍼 (매핑)
        }
        
        # 공정-제품 관계
        for process in data.get("processes", []):
            process_id = process["id"]
            
            # 입력 관계
            for input_item in process.get("inputs", []):
                relationships["process_input"].append({
                    "process_id": process_id,
                    "product_id": input_item["product_id"],
                    "quantity": input_item["quantity"]
                })
            
            # 출력 관계
            for output_item in process.get("outputs", []):
                relationships["process_output"].append({
                    "process_id": process_id,
                    "product_id": output_item["product_id"],
                    "quantity": output_item["quantity"]
                })
            
            # 자원 관계
            for resource_id in process.get("required_resources", []):
                relationships["process_resource"].append({
                    "process_id": process_id,
                    "resource_id": resource_id
                })
        
        # 공정 순서 관계 (워크플로우에서 추출)
        for chain in data.get("workflows", {}).get("process_chains", []):
            process_sequence = chain.get("process_sequence", [])
            for i in range(len(process_sequence) - 1):
                relationships["process_sequence"].append({
                    "predecessor": process_sequence[i],
                    "successor": process_sequence[i + 1],
                    "line_id": chain.get("line_id"),
                    "unit_type": chain.get("unit_type")
                })
        
        return relationships
    
    def _extract_workflow_structure(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """워크플로우 구조를 추출합니다."""
        workflows = data.get("workflows", {})
        
        return {
            "pipeline_config": workflows.get("pipeline_config", {}),
            "process_chains": workflows.get("process_chains", []),
            "material_supply": workflows.get("material_supply", {})
        }
    
    def get_entity_by_id(self, entity_type: str, entity_id: str) -> Optional[Dict[str, Any]]:
        """ID로 엔티티를 검색합니다.
        
        Args:
            entity_type: "products", "resources", "processes" 중 하나
            entity_id: 엔티티 ID
            
        Returns:
            엔티티 데이터 (없으면 None)
        """
        if not self.processed_data:
            return None
        
        entities = self.processed_data.get("entities", {})
        return entities.get(entity_type, {}).get(entity_id)
    
    def get_processes_by_line(self, line_id: int) -> List[Dict[str, Any]]:
        """라인별 공정 목록을 반환합니다."""
        if not self.processed_data:
            return []
        
        processes = self.processed_data.get("entities", {}).get("processes", {})
        return [p for p in processes.values() if p.get("line_id") == line_id]
    
    def get_resources_by_type(self, resource_type: str) -> List[Dict[str, Any]]:
        """타입별 자원 목록을 반환합니다."""
        if not self.processed_data:
            return []
        
        resources = self.processed_data.get("entities", {}).get("resources", {})
        return [r for r in resources.values() if r.get("category") == resource_type]