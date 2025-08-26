# -*- coding: utf-8 -*-
"""
추론 엔진

SWRL 규칙을 적용하고 추론 결과를 관리하는 엔진입니다.
"""

from typing import Dict, Any, List, Optional, Tuple
import logging
from pathlib import Path

from .swrl_rules import ManufacturingSWRLRules, SWRLRuleApplier

logger = logging.getLogger(__name__)

class InferenceEngineError(Exception):
    """추론 엔진 에러"""
    pass

class ManufacturingInferenceEngine:
    """제조 시뮬레이션을 위한 추론 엔진"""
    
    def __init__(self, ontology, instances):
        """
        Args:
            ontology: ManufacturingOntology 인스턴스
            instances: 온톨로지 인스턴스 딕셔너리
        """
        self.ontology = ontology
        self.instances = instances
        self.swrl_rules = ManufacturingSWRLRules(ontology)
        self.rule_applier = SWRLRuleApplier(ontology, instances)
        self.inference_complete = False
        self.inference_results = {}
    
    def initialize_reasoning(self):
        """추론을 위한 초기화"""
        logger.info("추론 엔진 초기화")
        
        try:
            # SWRL 규칙 정의
            self.swrl_rules.define_all_rules()
            
            # 규칙 검증
            is_valid, errors = self.swrl_rules.validate_rules()
            if not is_valid:
                error_msg = "\\n".join(errors)
                raise InferenceEngineError(f"SWRL 규칙 검증 실패: {error_msg}")
            
            logger.info("추론 엔진 초기화 완료")
            
        except Exception as e:
            logger.error(f"추론 엔진 초기화 실패: {e}")
            raise InferenceEngineError(f"추론 엔진 초기화 실패: {e}")
    
    def run_inference(self) -> Dict[str, List[Dict[str, Any]]]:
        """추론을 실행합니다.
        
        Returns:
            추론 결과 딕셔너리
            
        Raises:
            InferenceEngineError: 추론 실행 실패
        """
        try:
            logger.info("추론 실행 시작")
            
            # 초기화되지 않았다면 초기화
            if not self.swrl_rules.rules:
                self.initialize_reasoning()
            
            # 추론 실행
            inference_results = self.rule_applier.apply_all_rules()
            
            # 결과를 카테고리별로 분류
            self.inference_results = self._categorize_inference_results(inference_results)
            
            self.inference_complete = True
            
            logger.info("추론 실행 완료")
            return self.inference_results.copy()
            
        except Exception as e:
            logger.error(f"추론 실행 실패: {e}")
            raise InferenceEngineError(f"추론 실행 실패: {e}")
    
    def _categorize_inference_results(self, results: List[Dict[str, Any]]) -> Dict[str, List[Dict[str, Any]]]:
        """추론 결과를 카테고리별로 분류합니다."""
        categorized = {
            "process_sequences": [],        # 공정 순서 관계
            "resource_allocations": [],     # 자원 할당 관계
            "buffer_mappings": [],          # 버퍼 매핑 관계
            "transport_requirements": [],   # 운송 요구사항
            "validation_results": [],       # 검증 결과
            "optimization_suggestions": [] # 최적화 제안
        }
        
        for result in results:
            rule_name = result.get("rule", "")
            
            if "sequence" in rule_name:
                categorized["process_sequences"].append(result)
            elif "capability" in rule_name or "allocation" in rule_name:
                categorized["resource_allocations"].append(result)
            elif "buffer" in rule_name or "mapping" in rule_name:
                categorized["buffer_mappings"].append(result)
            elif "transport" in rule_name:
                categorized["transport_requirements"].append(result)
            elif "conflict" in rule_name or "validation" in rule_name:
                categorized["validation_results"].append(result)
            else:
                categorized["optimization_suggestions"].append(result)
        
        return categorized
    
    def get_process_sequences(self) -> List[Dict[str, Any]]:
        """공정 순서 관계를 반환합니다."""
        return self.inference_results.get("process_sequences", [])
    
    def get_resource_allocations(self) -> List[Dict[str, Any]]:
        """자원 할당 관계를 반환합니다."""
        return self.inference_results.get("resource_allocations", [])
    
    def get_buffer_mappings(self) -> List[Dict[str, Any]]:
        """버퍼 매핑 관계를 반환합니다."""
        return self.inference_results.get("buffer_mappings", [])
    
    def get_transport_requirements(self) -> List[Dict[str, Any]]:
        """운송 요구사항을 반환합니다."""
        return self.inference_results.get("transport_requirements", [])
    
    def get_validation_results(self) -> List[Dict[str, Any]]:
        """검증 결과를 반환합니다."""
        return self.inference_results.get("validation_results", [])
    
    def generate_simpy_instructions(self) -> Dict[str, Any]:
        """SimPy 코드 생성을 위한 지시사항을 생성합니다.
        
        Returns:
            SimPy 코드 생성에 필요한 지시사항 딕셔너리
        """
        if not self.inference_complete:
            raise InferenceEngineError("추론이 완료되지 않았습니다. run_inference()를 먼저 호출하세요.")
        
        instructions = {
            "workflow_chains": self._generate_workflow_instructions(),
            "resource_assignments": self._generate_resource_instructions(),
            "buffer_configurations": self._generate_buffer_instructions(),
            "transport_processes": self._generate_transport_instructions(),
            "validation_checks": self._generate_validation_instructions()
        }
        
        return instructions
    
    def _generate_workflow_instructions(self) -> List[Dict[str, Any]]:
        """워크플로우 생성 지시사항"""
        instructions = []
        
        # 공정 순서 관계를 기반으로 ProcessChain 생성 지시
        sequences = self.get_process_sequences()
        
        # 라인별로 그룹화
        lines = {}
        for seq in sequences:
            pred = seq.get("predecessor")
            succ = seq.get("successor")
            
            # 라인 정보 추출 (공정 인스턴스에서)
            pred_instance = self.instances["processes"].get(pred)
            if pred_instance and hasattr(pred_instance, 'hasLineID') and pred_instance.hasLineID:
                line_id = pred_instance.hasLineID[0]
                
                if line_id not in lines:
                    lines[line_id] = []
                
                lines[line_id].append({
                    "predecessor": pred,
                    "successor": succ,
                    "products": seq.get("common_products", [])
                })
        
        # 각 라인별로 ProcessChain 생성 지시사항
        for line_id, line_sequences in lines.items():
            instructions.append({
                "type": "process_chain",
                "line_id": line_id,
                "sequences": line_sequences,
                "operator": ">>",  # ProcessChain 연산자
                "description": f"라인 {line_id} 공정 체인 생성"
            })
        
        return instructions
    
    def _generate_resource_instructions(self) -> List[Dict[str, Any]]:
        """자원 할당 지시사항"""
        instructions = []
        
        allocations = self.get_resource_allocations()
        for alloc in allocations:
            instructions.append({
                "type": "resource_assignment",
                "process_id": alloc.get("process"),
                "machine_id": alloc.get("machine"),
                "line_id": alloc.get("line"),
                "assignment_type": "machines",  # ManufacturingProcess(..., machines=[machine])
                "description": f"공정 {alloc.get('process')}에 기계 {alloc.get('machine')} 할당"
            })
        
        return instructions
    
    def _generate_buffer_instructions(self) -> List[Dict[str, Any]]:
        """버퍼 매핑 지시사항"""
        instructions = []
        
        mappings = self.get_buffer_mappings()
        for mapping in mappings:
            instructions.append({
                "type": "buffer_mapping",
                "process1_id": mapping.get("process1"),
                "process2_id": mapping.get("process2"),
                "product_id": mapping.get("product"),
                "buffer_id": mapping.get("buffer"),
                "mapping_type": "output_to_input",  # process1 output -> buffer -> process2 input
                "description": f"공정 {mapping.get('process1')} → {mapping.get('buffer')} → 공정 {mapping.get('process2')}"
            })
        
        return instructions
    
    def _generate_transport_instructions(self) -> List[Dict[str, Any]]:
        """운송 프로세스 지시사항"""
        instructions = []
        
        # 공정 순서에서 위치가 다른 경우 운송 필요성 판단
        sequences = self.get_process_sequences()
        for seq in sequences:
            pred_id = seq.get("predecessor")
            succ_id = seq.get("successor")
            
            pred_instance = self.instances["processes"].get(pred_id)
            succ_instance = self.instances["processes"].get(succ_id)
            
            if (pred_instance and succ_instance and
                hasattr(pred_instance, 'hasLocation') and pred_instance.hasLocation and
                hasattr(succ_instance, 'hasLocation') and succ_instance.hasLocation):
                
                pred_location = pred_instance.hasLocation[0]
                succ_location = succ_instance.hasLocation[0]
                
                if pred_location != succ_location:
                    instructions.append({
                        "type": "transport_process",
                        "from_process": pred_id,
                        "to_process": succ_id,
                        "from_location": pred_location,
                        "to_location": succ_location,
                        "products": seq.get("common_products", []),
                        "transport_type": "auto_select",  # AGV 또는 Conveyor 자동 선택
                        "description": f"{pred_location} → {succ_location} 운송"
                    })
        
        return instructions
    
    def _generate_validation_instructions(self) -> List[Dict[str, Any]]:
        """검증 지시사항"""
        return [
            {
                "type": "resource_conflict_check",
                "description": "동일 자원에 대한 시간 충돌 검사"
            },
            {
                "type": "buffer_capacity_check", 
                "description": "버퍼 용량 초과 검사"
            },
            {
                "type": "process_continuity_check",
                "description": "공정 연속성 검사"
            }
        ]
    
    def print_inference_summary(self):
        """추론 결과 요약 출력"""
        if not self.inference_complete:
            print("⚠️ 추론이 완료되지 않았습니다.")
            return
        
        print("=== 추론 엔진 결과 요약 ===")
        
        for category, results in self.inference_results.items():
            print(f"\\n📋 {category}: {len(results)}개")
            
            # 상위 3개 결과만 출력
            for i, result in enumerate(results[:3]):
                print(f"  {i+1}. {result.get('description', result.get('rule', '설명 없음'))}")
            
            if len(results) > 3:
                print(f"  ... 외 {len(results) - 3}개")
        
        # SWRL 규칙 통계
        print("\\n=== SWRL 규칙 통계 ===")
        self.swrl_rules.print_rules_summary()
        
        # 추론 결과 통계
        print("\\n=== 추론 결과 통계 ===")
        self.rule_applier.print_inference_summary()
    
    def validate_inference_results(self) -> Tuple[bool, List[str]]:
        """추론 결과 유효성 검증
        
        Returns:
            (검증 성공 여부, 에러 메시지 리스트)
        """
        errors = []
        
        if not self.inference_complete:
            errors.append("추론이 완료되지 않았습니다")
            return False, errors
        
        # 기본 추론 결과 존재 확인
        sequences = self.get_process_sequences()
        allocations = self.get_resource_allocations()
        
        if not sequences:
            errors.append("공정 순서 관계가 추론되지 않았습니다")
        
        if not allocations:
            errors.append("자원 할당 관계가 추론되지 않았습니다")
        
        # SimPy 코드 생성 가능성 확인
        try:
            instructions = self.generate_simpy_instructions()
            if not instructions["workflow_chains"]:
                errors.append("워크플로우 체인을 생성할 수 없습니다")
            if not instructions["resource_assignments"]:
                errors.append("자원 할당을 생성할 수 없습니다")
        except Exception as e:
            errors.append(f"SimPy 지시사항 생성 실패: {e}")
        
        is_valid = len(errors) == 0
        return is_valid, errors
    
    def export_inference_results(self, file_path: str):
        """추론 결과를 JSON 파일로 내보냅니다."""
        import json
        
        if not self.inference_complete:
            raise InferenceEngineError("추론이 완료되지 않았습니다")
        
        export_data = {
            "inference_results": self.inference_results,
            "simpy_instructions": self.generate_simpy_instructions(),
            "rule_summary": {
                "total_rules": len(self.swrl_rules.get_all_rules()),
                "rules_by_priority": {
                    str(priority): len(self.swrl_rules.get_rules_by_priority(priority))
                    for priority in [1, 2, 3]
                }
            },
            "metadata": {
                "total_inferences": sum(len(results) for results in self.inference_results.values()),
                "inference_complete": self.inference_complete
            }
        }
        
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(export_data, f, ensure_ascii=False, indent=2)
            logger.info(f"추론 결과 내보내기 완료: {file_path}")
        except Exception as e:
            logger.error(f"추론 결과 내보내기 실패: {e}")
            raise InferenceEngineError(f"추론 결과 내보내기 실패: {e}")