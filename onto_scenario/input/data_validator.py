# -*- coding: utf-8 -*-
"""
데이터 검증기

JSON으로 파싱된 제조 데이터의 무결성과 일관성을 검사합니다.
"""

from typing import Dict, Any, List, Set, Tuple, Optional
from collections import defaultdict

class DataValidationError(Exception):
    """데이터 검증 중 발생하는 에러"""
    pass

class ManufacturingDataValidator:
    """제조 시뮬레이션 데이터 검증기"""
    
    def __init__(self):
        self.validation_errors: List[str] = []
        self.validation_warnings: List[str] = []
    
    def validate_all(self, data: Dict[str, Any]) -> Tuple[bool, List[str], List[str]]:
        """모든 검증을 수행합니다.
        
        Args:
            data: 검증할 JSON 데이터
            
        Returns:
            (검증 성공 여부, 에러 리스트, 경고 리스트) 튜플
        """
        self.validation_errors.clear()
        self.validation_warnings.clear()
        
        # 기본 구조 검증
        self._validate_basic_structure(data)
        
        # 제품 관련 검증
        self._validate_products(data)
        
        # 자원 관련 검증  
        self._validate_resources(data)
        
        # 공정 관련 검증
        self._validate_processes(data)
        
        # 워크플로우 관련 검증
        self._validate_workflows(data)
        
        # 참조 무결성 검증
        self._validate_reference_integrity(data)
        
        # 파이프라인 일관성 검증
        self._validate_pipeline_consistency(data)
        
        is_valid = len(self.validation_errors) == 0
        return is_valid, self.validation_errors.copy(), self.validation_warnings.copy()
    
    def _validate_basic_structure(self, data: Dict[str, Any]) -> None:
        """기본 데이터 구조를 검증합니다."""
        required_sections = ["metadata", "products", "resources", "processes", "workflows"]
        
        for section in required_sections:
            if section not in data:
                self.validation_errors.append(f"필수 섹션이 누락되었습니다: {section}")
        
        # metadata 검증
        metadata = data.get("metadata", {})
        if "simulation_duration" in metadata and metadata["simulation_duration"] <= 0:
            self.validation_errors.append("시뮬레이션 duration은 0보다 커야 합니다")
    
    def _validate_products(self, data: Dict[str, Any]) -> None:
        """제품 데이터를 검증합니다."""
        products = data.get("products", {})
        
        # 제품 ID 중복 검사
        all_product_ids = set()
        for category in ["raw_materials", "semi_finished", "finished_products"]:
            for product in products.get(category, []):
                product_id = product.get("id", "")
                if product_id in all_product_ids:
                    self.validation_errors.append(f"중복된 제품 ID: {product_id}")
                all_product_ids.add(product_id)
        
        # 냉장고 제조 시뮬레이션 특화 검증
        raw_materials = products.get("raw_materials", [])
        if len(raw_materials) != 4:
            self.validation_warnings.append(
                f"냉장고 제조 시뮬레이션은 4종의 원자재가 필요합니다 (현재: {len(raw_materials)}개)"
            )
        
        finished_products = products.get("finished_products", [])
        if len(finished_products) != 1:
            self.validation_warnings.append(
                f"냉장고 제조 시뮬레이션은 1종의 완제품이 필요합니다 (현재: {len(finished_products)}개)"
            )
    
    def _validate_resources(self, data: Dict[str, Any]) -> None:
        """자원 데이터를 검증합니다."""
        resources = data.get("resources", {})
        
        # 자원 ID 중복 검사
        all_resource_ids = set()
        for category in ["machines", "transport", "buffers"]:
            for resource in resources.get(category, []):
                resource_id = resource.get("id", "")
                if resource_id in all_resource_ids:
                    self.validation_errors.append(f"중복된 자원 ID: {resource_id}")
                all_resource_ids.add(resource_id)
        
        # 기계 검증
        machines = resources.get("machines", [])
        machine_types = defaultdict(int)
        for machine in machines:
            machine_type = machine.get("machine_type", "")
            machine_types[machine_type] += 1
            
            # 용량 검증
            if machine.get("capacity", 0) <= 0:
                self.validation_errors.append(
                    f"기계 {machine.get('id', '')}의 용량이 0 이하입니다"
                )
        
        # 냉장고 제조 시뮬레이션 특화 검증
        required_machine_types = {
            "press": 4, "assembly_robot": 4, "filling_machine": 4, 
            "final_assembly_robot": 4, "inspection_machine": 4
        }
        for machine_type, expected_count in required_machine_types.items():
            actual_count = machine_types.get(machine_type, 0)
            if actual_count != expected_count:
                self.validation_warnings.append(
                    f"{machine_type} 기계는 {expected_count}대가 필요합니다 (현재: {actual_count}대)"
                )
        
        # 운송 자원 검증
        transports = resources.get("transport", [])
        for transport in transports:
            if transport.get("capacity", 0) <= 0:
                self.validation_errors.append(
                    f"운송 자원 {transport.get('id', '')}의 용량이 0 이하입니다"
                )
            if transport.get("transport_speed", 0) <= 0:
                self.validation_errors.append(
                    f"운송 자원 {transport.get('id', '')}의 속도가 0 이하입니다"
                )
        
        # 버퍼 검증
        buffers = resources.get("buffers", [])
        for buffer in buffers:
            if buffer.get("capacity", 0) <= 0:
                self.validation_errors.append(
                    f"버퍼 {buffer.get('id', '')}의 용량이 0 이하입니다"
                )
    
    def _validate_processes(self, data: Dict[str, Any]) -> None:
        """공정 데이터를 검증합니다."""
        processes = data.get("processes", [])
        
        # 공정 ID 중복 검사
        process_ids = set()
        for process in processes:
            process_id = process.get("id", "")
            if process_id in process_ids:
                self.validation_errors.append(f"중복된 공정 ID: {process_id}")
            process_ids.add(process_id)
        
        # 공정별 검증
        for process in processes:
            # 처리 시간 검증
            if process.get("processing_time", 0) <= 0:
                self.validation_errors.append(
                    f"공정 {process.get('id', '')}의 처리 시간이 0 이하입니다"
                )
            
            # 라인 ID 검증  
            line_id = process.get("line_id", -1)
            if line_id < 0 or line_id > 3:
                self.validation_errors.append(
                    f"공정 {process.get('id', '')}의 라인 ID가 유효하지 않습니다 (0-3 범위)"
                )
            
            # 입출력 제품 검증
            inputs = process.get("inputs", [])
            outputs = process.get("outputs", [])
            
            if not inputs and process.get("process_type") != "transport":
                self.validation_warnings.append(
                    f"공정 {process.get('id', '')}에 입력 제품이 없습니다"
                )
            
            if not outputs and process.get("process_type") != "transport":  
                self.validation_warnings.append(
                    f"공정 {process.get('id', '')}에 출력 제품이 없습니다"
                )
    
    def _validate_workflows(self, data: Dict[str, Any]) -> None:
        """워크플로우 데이터를 검증합니다."""
        workflows = data.get("workflows", {})
        
        # 파이프라인 설정 검증
        pipeline_config = workflows.get("pipeline_config", {})
        lines = pipeline_config.get("lines", 0)
        if lines <= 0 or lines > 4:
            self.validation_errors.append("파이프라인 라인 수는 1-4 범위여야 합니다")
        
        # 공정 체인 검증
        process_chains = workflows.get("process_chains", [])
        for chain in process_chains:
            chain_line_id = chain.get("line_id", -1)
            if chain_line_id < 0 or chain_line_id >= lines:
                self.validation_errors.append(
                    f"공정 체인 {chain.get('chain_id', '')}의 라인 ID가 유효하지 않습니다"
                )
            
            # 공정 순서 검증
            process_sequence = chain.get("process_sequence", [])
            if not process_sequence:
                self.validation_errors.append(
                    f"공정 체인 {chain.get('chain_id', '')}에 공정 순서가 정의되지 않았습니다"
                )
    
    def _validate_reference_integrity(self, data: Dict[str, Any]) -> None:
        """참조 무결성을 검증합니다."""
        # 모든 ID 수집
        product_ids = set()
        for category in ["raw_materials", "semi_finished", "finished_products"]:
            for product in data.get("products", {}).get(category, []):
                product_ids.add(product.get("id", ""))
        
        resource_ids = set()
        for category in ["machines", "transport", "buffers"]:
            for resource in data.get("resources", {}).get(category, []):
                resource_ids.add(resource.get("id", ""))
        
        process_ids = set()
        for process in data.get("processes", []):
            process_ids.add(process.get("id", ""))
        
        # 공정의 입출력 제품 참조 검증
        for process in data.get("processes", []):
            # 입력 제품 참조
            for input_item in process.get("inputs", []):
                product_id = input_item.get("product_id", "")
                if product_id not in product_ids:
                    self.validation_errors.append(
                        f"공정 {process.get('id', '')}에서 참조하는 입력 제품 {product_id}가 존재하지 않습니다"
                    )
            
            # 출력 제품 참조
            for output_item in process.get("outputs", []):
                product_id = output_item.get("product_id", "")
                if product_id not in product_ids:
                    self.validation_errors.append(
                        f"공정 {process.get('id', '')}에서 참조하는 출력 제품 {product_id}가 존재하지 않습니다"
                    )
            
            # 자원 참조
            for resource_id in process.get("required_resources", []):
                if resource_id not in resource_ids:
                    self.validation_errors.append(
                        f"공정 {process.get('id', '')}에서 참조하는 자원 {resource_id}가 존재하지 않습니다"
                    )
        
        # 워크플로우의 공정 참조 검증
        for chain in data.get("workflows", {}).get("process_chains", []):
            for process_id in chain.get("process_sequence", []):
                if process_id not in process_ids:
                    self.validation_errors.append(
                        f"공정 체인 {chain.get('chain_id', '')}에서 참조하는 공정 {process_id}가 존재하지 않습니다"
                    )
    
    def _validate_pipeline_consistency(self, data: Dict[str, Any]) -> None:
        """파이프라인 일관성을 검증합니다."""
        workflows = data.get("workflows", {})
        pipeline_config = workflows.get("pipeline_config", {})
        lines = pipeline_config.get("lines", 0)
        
        # 각 라인별로 공정이 존재하는지 확인
        processes_by_line = defaultdict(list)
        for process in data.get("processes", []):
            line_id = process.get("line_id", -1)
            if 0 <= line_id < lines:
                processes_by_line[line_id].append(process)
        
        for line_id in range(lines):
            if not processes_by_line[line_id]:
                self.validation_warnings.append(
                    f"라인 {line_id}에 공정이 정의되지 않았습니다"
                )
        
        # 각 라인의 공정 체인이 존재하는지 확인
        chains_by_line = defaultdict(list)
        for chain in workflows.get("process_chains", []):
            line_id = chain.get("line_id", -1)
            if 0 <= line_id < lines:
                chains_by_line[line_id].append(chain)
        
        for line_id in range(lines):
            if not chains_by_line[line_id]:
                self.validation_warnings.append(
                    f"라인 {line_id}에 공정 체인이 정의되지 않았습니다"
                )