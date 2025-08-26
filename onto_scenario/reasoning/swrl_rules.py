# -*- coding: utf-8 -*-
"""
SWRL 규칙 정의

제조 시뮬레이션을 위한 핵심 SWRL 규칙들을 정의합니다.
SWRL_Rules_for_Simulation.md에서 선별된 20개 규칙을 구현합니다.
"""

from owlready2 import *
from typing import List, Dict, Any, Optional, Tuple
import logging

logger = logging.getLogger(__name__)

class SWRLRuleError(Exception):
    """SWRL 규칙 관련 에러"""
    pass

class ManufacturingSWRLRules:
    """제조 시뮬레이션을 위한 SWRL 규칙 관리 클래스"""
    
    def __init__(self, ontology):
        """
        Args:
            ontology: ManufacturingOntology 인스턴스
        """
        self.ontology = ontology
        self.onto = ontology.get_ontology()
        self.rules = {}
        self.rule_priority = {
            # 1단계: 기본 구조 추론 (높은 우선순위)
            "process_sequence": 1,
            "resource_allocation": 1, 
            "pipeline_creation": 1,
            
            # 2단계: 상세 매핑 추론 (중간 우선순위)
            "buffer_mapping": 2,
            "transport_requirements": 2,
            "order_generation": 2,
            
            # 3단계: 검증 및 최적화 (낮은 우선순위)
            "conflict_detection": 3,
            "simulation_validation": 3,
            "quality_management": 3,
            "supply_chain_management": 3
        }
    
    def define_all_rules(self):
        """모든 SWRL 규칙을 정의합니다."""
        logger.info("SWRL 규칙 정의 시작")
        
        try:
            # A. 핵심 추론 규칙 (기존 규칙 선별)
            self._define_process_sequence_rules()
            self._define_resource_allocation_rules()
            self._define_transport_rules()
            
            # B. 시뮬레이션 특화 신규 규칙
            self._define_buffer_mapping_rules()
            self._define_pipeline_rules()
            self._define_order_generation_rules()
            self._define_validation_rules()
            self._define_special_process_rules()
            
            logger.info(f"총 {len(self.rules)}개 SWRL 규칙 정의 완료")
            
        except Exception as e:
            logger.error(f"SWRL 규칙 정의 실패: {e}")
            raise SWRLRuleError(f"SWRL 규칙 정의 실패: {e}")
    
    def _define_process_sequence_rules(self):
        """A1. 공정 순서 추론 그룹"""
        with self.onto:
            # 규칙 34: 제품 흐름 기반 공정 순서
            # SWRL 구문: Process(?p1) ^ Process(?p2) ^ Product(?item) ^ hasOutput(?p1, ?item) ^ hasInput(?p2, ?item) -> precedes(?p1, ?p2)
            rule_34 = """
            Process(?p1), Process(?p2), Product(?item), hasOutput(?p1, ?item), hasInput(?p2, ?item) -> precedes(?p1, ?p2), followedBy(?p1, ?p2)
            """
            self.rules["rule_34_product_flow_sequence"] = {
                "rule": rule_34,
                "priority": self.rule_priority["process_sequence"],
                "description": "제품 흐름 기반 공정 순서 추론",
                "swrl_text": rule_34
            }
            
            # 규칙 41: 라우팅 기반 공정 순서 (동일 라인 내)
            # SWRL 구문: Process(?p1) ^ Process(?p2) ^ hasLineID(?p1, ?line) ^ hasLineID(?p2, ?line) -> followedBy(?p1, ?p2)
            rule_41 = """
            Process(?p1), Process(?p2), hasLineID(?p1, ?line), hasLineID(?p2, ?line) -> followedBy(?p1, ?p2)
            """
            self.rules["rule_41_routing_sequence"] = {
                "rule": rule_41,
                "priority": self.rule_priority["process_sequence"],
                "description": "동일 라인 내 라우팅 기반 공정 순서",
                "swrl_text": rule_41
            }
    
    def _define_resource_allocation_rules(self):
        """A2. 자원 할당 추론 그룹"""
        with self.onto:
            # 규칙 1: 기계 능력 기반 할당
            # SWRL 구문: ManufacturingProcess(?op) ^ Machine(?m) ^ hasLineID(?op, ?line) ^ isAvailable(?m, true) -> usesResource(?op, ?m) ^ assignedMachine(?op, ?m)
            rule_1 = """
            ManufacturingProcess(?op), Machine(?m), isAvailable(?m, true) -> usesResource(?op, ?m), assignedMachine(?op, ?m)
            """
            self.rules["rule_1_machine_capability"] = {
                "rule": rule_1,
                "priority": self.rule_priority["resource_allocation"],
                "description": "기계 능력 기반 자원 할당",
                "swrl_text": rule_1
            }
            
            # 규칙 12: 용량 기반 자원 할당
            # SWRL 구문: Process(?p) ^ Machine(?m) ^ hasCapacity(?m, ?capacity) ^ isAvailable(?m, true) -> usesResource(?p, ?m)
            rule_12 = """
            Process(?p), Machine(?m), hasCapacity(?m, ?capacity), isAvailable(?m, true) -> usesResource(?p, ?m)
            """
            self.rules["rule_12_capacity_allocation"] = {
                "rule": rule_12,
                "priority": self.rule_priority["resource_allocation"],
                "description": "용량 기반 자원 할당",
                "swrl_text": rule_12
            }
    
    def _define_transport_rules(self):
        """A3. 운송 및 공급망 그룹"""
        with self.onto:
            # 규칙 33: 위치 기반 운송 필요성 감지
            # SWRL 구문: Process(?p1) ^ Process(?p2) ^ Product(?item) ^ precedes(?p1, ?p2) ^ hasLocation(?p1, ?loc1) ^ hasLocation(?p2, ?loc2) ^ differentFrom(?loc1, ?loc2) -> requiresTransport(?item, ?loc1, ?loc2)
            rule_33 = """
            Process(?p1), Process(?p2), Product(?item), precedes(?p1, ?p2), hasOutput(?p1, ?item), hasInput(?p2, ?item), hasLocation(?p1, ?loc1), hasLocation(?p2, ?loc2) -> usesTransport(?p1, ?p2)
            """
            self.rules["rule_33_transport_detection"] = {
                "rule": rule_33,
                "priority": self.rule_priority["transport_requirements"],
                "description": "위치 기반 운송 필요성 감지",
                "swrl_text": rule_33
            }
    
    def _define_buffer_mapping_rules(self):
        """B1. 버퍼 매핑 그룹"""
        with self.onto:
            # 규칙 B1: 연속 공정 간 버퍼 매핑
            # SWRL 구문: Process(?p1) ^ Process(?p2) ^ Product(?item) ^ IntermediateBuffer(?b) ^ precedes(?p1, ?p2) ^ hasOutput(?p1, ?item) ^ hasInput(?p2, ?item) -> isStoredIn(?item, ?b) ^ storesProduct(?b, ?item)
            rule_b1 = """
            Process(?p1), Process(?p2), Product(?item), IntermediateBuffer(?b), precedes(?p1, ?p2), hasOutput(?p1, ?item), hasInput(?p2, ?item) -> isStoredIn(?item, ?b), storesProduct(?b, ?item)
            """
            self.rules["rule_b1_buffer_mapping"] = {
                "rule": rule_b1,
                "priority": self.rule_priority["buffer_mapping"],
                "description": "연속 공정 간 버퍼 매핑",
                "swrl_text": rule_b1
            }
            
            # 규칙 B2: 버퍼 용량 검증
            # SWRL 구문: Process(?p) ^ Buffer(?b) ^ Product(?item) ^ isStoredIn(?item, ?b) ^ hasCapacity(?b, ?capacity) ^ hasCurrentStock(?b, ?stock) -> validBufferMapping(?p, ?b)
            rule_b2 = """
            Process(?p), Buffer(?b), Product(?item), isStoredIn(?item, ?b), hasCapacity(?b, ?capacity), hasCurrentStock(?b, ?stock) -> validBufferMapping(?p, ?b)
            """
            self.rules["rule_b2_buffer_validation"] = {
                "rule": rule_b2,
                "priority": self.rule_priority["buffer_mapping"],
                "description": "버퍼 용량 검증",
                "swrl_text": rule_b2
            }
    
    def _define_pipeline_rules(self):
        """B2. 파이프라인 워크플로우 그룹"""
        with self.onto:
            # 규칙 P1: 파이프라인 라인 생성
            rule_p1 = """
            ProcessChain(?chain), hasLineID(?chain, ?lineId), containsProcess(?chain, ?process) -> belongsToLine(?process, ?chain)
            """
            self.rules["rule_p1_pipeline_creation"] = {
                "rule": rule_p1,
                "priority": self.rule_priority["pipeline_creation"],
                "description": "파이프라인 라인 생성",
                "swrl_text": rule_p1
            }
            
            # 규칙 P2: 라인별 자원 복제
            rule_p2 = """
            Process(?process), Machine(?machine), hasLineID(?process, ?line), usesResource(?process, ?machine) -> assignedMachine(?process, ?machine)
            """
            self.rules["rule_p2_line_resource"] = {
                "rule": rule_p2,
                "priority": self.rule_priority["pipeline_creation"],
                "description": "라인별 자원 복제",
                "swrl_text": rule_p2
            }
    
    def _define_order_generation_rules(self):
        """B3. 동적 주문 생성 그룹"""
        with self.onto:
            # 규칙 O1: 연속 주문 생성
            rule_o1 = """
            ProductionLine(?line), hasFirstProcess(?line, ?firstProcess), hasProcessingTime(?firstProcess, ?interval) -> createContinuousOrders(?line, ?interval)
            """
            self.rules["rule_o1_continuous_orders"] = {
                "rule": rule_o1,
                "priority": self.rule_priority["order_generation"],
                "description": "연속 주문 생성",
                "swrl_text": rule_o1
            }
            
            # 규칙 O2: 파이프라인 동기화
            rule_o2 = """
            PipelineWorkflow(?system), hasLines(?system, ?lineCount), ContinuousOrder(?order) -> assignOrderToLine(?order, ?lineCount)
            """
            self.rules["rule_o2_pipeline_sync"] = {
                "rule": rule_o2, 
                "priority": self.rule_priority["order_generation"],
                "description": "파이프라인 동기화",
                "swrl_text": rule_o2
            }
    
    def _define_validation_rules(self):
        """B5. 시뮬레이션 검증 그룹"""
        with self.onto:
            # 규칙 R2: 자원 충돌 방지
            rule_r2 = """
            Process(?p1), Process(?p2), Machine(?m), assignedMachine(?p1, ?m), assignedMachine(?p2, ?m), hasProcessingTime(?p1, ?time1), hasProcessingTime(?p2, ?time2) -> resourceConflict(?p1, ?p2, ?m)
            """
            self.rules["rule_r2_resource_conflict"] = {
                "rule": rule_r2,
                "priority": self.rule_priority["conflict_detection"],
                "description": "자원 충돌 감지",
                "swrl_text": rule_r2
            }
    
    def _define_special_process_rules(self):
        """B6. 특수 공정 처리 그룹"""
        with self.onto:
            # 규칙 PT1: 조립 공정 입력 비율
            rule_pt1 = """
            AssemblyProcess(?ap), hasInput(?ap, ?component), hasOutput(?ap, ?assembly) -> isMultiInputAssembly(?ap)
            """
            self.rules["rule_pt1_assembly_ratio"] = {
                "rule": rule_pt1,
                "priority": self.rule_priority["quality_management"],
                "description": "조립 공정 입력 비율 처리",
                "swrl_text": rule_pt1
            }
            
            # 규칙 Q1: 품질 검사 삽입
            rule_q1 = """
            Process(?p), hasOutput(?p, ?product), FinishedProduct(?product) -> requiresQualityInspection(?p)
            """
            self.rules["rule_q1_quality_inspection"] = {
                "rule": rule_q1,
                "priority": self.rule_priority["quality_management"],
                "description": "완제품 품질 검사 삽입",
                "swrl_text": rule_q1
            }
    
    def get_rules_by_priority(self, priority: int) -> List[Dict[str, Any]]:
        """우선순위별 규칙 반환
        
        Args:
            priority: 우선순위 (1: 높음, 2: 중간, 3: 낮음)
            
        Returns:
            해당 우선순위의 규칙 리스트
        """
        return [rule_data for rule_data in self.rules.values() 
                if rule_data["priority"] == priority]
    
    def get_all_rules(self) -> Dict[str, Dict[str, Any]]:
        """모든 규칙 반환"""
        return self.rules.copy()
    
    def print_rules_summary(self):
        """규칙 요약 출력"""
        print("=== SWRL 규칙 요약 ===")
        
        priority_names = {1: "높음", 2: "중간", 3: "낮음"}
        
        for priority in [1, 2, 3]:
            rules_at_priority = self.get_rules_by_priority(priority)
            print(f"\\n🔥 우선순위 {priority} ({priority_names[priority]}): {len(rules_at_priority)}개")
            
            for rule_name, rule_data in self.rules.items():
                if rule_data["priority"] == priority:
                    print(f"  - {rule_name}: {rule_data['description']}")
    
    def validate_rules(self) -> Tuple[bool, List[str]]:
        """규칙 유효성 검증
        
        Returns:
            (검증 성공 여부, 에러 메시지 리스트)
        """
        errors = []
        
        if not self.rules:
            errors.append("정의된 SWRL 규칙이 없습니다")
        
        # 각 우선순위별로 최소 1개 규칙이 있는지 확인
        for priority in [1, 2, 3]:
            rules_at_priority = self.get_rules_by_priority(priority)
            if not rules_at_priority:
                errors.append(f"우선순위 {priority}에 정의된 규칙이 없습니다")
        
        is_valid = len(errors) == 0
        return is_valid, errors

class SWRLRuleApplier:
    """SWRL 규칙 적용기
    
    실제로는 Owlready2의 SWRL 지원이 제한적이므로,
    Python 코드로 규칙 로직을 구현합니다.
    """
    
    def __init__(self, ontology, instances):
        """
        Args:
            ontology: ManufacturingOntology 인스턴스
            instances: 온톨로지 인스턴스 딕셔너리
        """
        self.ontology = ontology
        self.onto = ontology.get_ontology()
        self.instances = instances
        self.inference_results = []
    
    def apply_rule_34_product_flow_sequence(self):
        """규칙 34: 제품 흐름 기반 공정 순서 적용"""
        logger.info("규칙 34 적용: 제품 흐름 기반 공정 순서")
        
        products = self.instances.get("products", {})
        processes = self.instances.get("processes", {})
        
        inferred_sequences = []
        
        # 모든 공정 쌍에 대해 제품 흐름 확인
        for p1_id, p1_instance in processes.items():
            for p2_id, p2_instance in processes.items():
                if p1_id == p2_id:
                    continue
                    
                # p1의 출력과 p2의 입력이 일치하는 제품이 있는지 확인
                p1_outputs = set()
                p2_inputs = set()
                
                if hasattr(p1_instance, 'hasOutput') and p1_instance.hasOutput:
                    for output in p1_instance.hasOutput:
                        p1_outputs.add(output.name)
                
                if hasattr(p2_instance, 'hasInput') and p2_instance.hasInput:
                    for input_item in p2_instance.hasInput:
                        p2_inputs.add(input_item.name)
                
                # 공통 제품이 있으면 순서 관계 추론
                common_products = p1_outputs.intersection(p2_inputs)
                if common_products:
                    # precedes 관계 설정
                    if not (hasattr(p1_instance, 'precedes') and p2_instance in p1_instance.precedes):
                        p1_instance.precedes.append(p2_instance)
                        p1_instance.followedBy.append(p2_instance)
                        
                        inferred_sequences.append({
                            "predecessor": p1_id,
                            "successor": p2_id,
                            "common_products": list(common_products),
                            "rule": "rule_34_product_flow_sequence"
                        })
        
        self.inference_results.extend(inferred_sequences)
        logger.info(f"규칙 34로 {len(inferred_sequences)}개 공정 순서 관계 추론")
        
        return inferred_sequences
    
    def apply_rule_1_machine_capability(self):
        """규칙 1: 기계 능력 기반 할당 적용"""
        logger.info("규칙 1 적용: 기계 능력 기반 할당")
        
        processes = self.instances.get("processes", {})
        resources = self.instances.get("resources", {})
        
        inferred_allocations = []
        
        for process_id, process_instance in processes.items():
            if not hasattr(process_instance, 'hasLineID') or not process_instance.hasLineID:
                continue
            
            process_line = process_instance.hasLineID[0]
            
            # 같은 라인의 기계들 찾기
            for resource_id, resource_instance in resources.items():
                if not isinstance(resource_instance, self.onto.Machine):
                    continue
                    
                # 기계가 사용 가능하고 같은 라인에 있는지 확인 (간소화된 로직)
                if (hasattr(resource_instance, 'isAvailable') and 
                    resource_instance.isAvailable and 
                    resource_instance.isAvailable[0]):
                    
                    # 기계 할당
                    if not (hasattr(process_instance, 'usesResource') and 
                            resource_instance in process_instance.usesResource):
                        process_instance.usesResource.append(resource_instance)
                        
                        if not (hasattr(process_instance, 'assignedMachine') and 
                                resource_instance in process_instance.assignedMachine):
                            process_instance.assignedMachine.append(resource_instance)
                        
                        inferred_allocations.append({
                            "process": process_id,
                            "machine": resource_id,
                            "line": process_line,
                            "rule": "rule_1_machine_capability"
                        })
                        
                        break  # 한 공정당 하나의 기계만 할당
        
        self.inference_results.extend(inferred_allocations)
        logger.info(f"규칙 1로 {len(inferred_allocations)}개 기계 할당 추론")
        
        return inferred_allocations
    
    def apply_buffer_mapping_rules(self):
        """버퍼 매핑 규칙 적용"""
        logger.info("버퍼 매핑 규칙 적용")
        
        processes = self.instances.get("processes", {})
        resources = self.instances.get("resources", {})
        
        inferred_mappings = []
        
        # 연속된 공정 간 버퍼 매핑
        for p1_id, p1_instance in processes.items():
            if not (hasattr(p1_instance, 'precedes') and p1_instance.precedes):
                continue
                
            for p2_instance in p1_instance.precedes:
                p2_id = p2_instance.name
                
                # p1과 p2 사이의 공통 제품 찾기
                common_products = []
                if (hasattr(p1_instance, 'hasOutput') and p1_instance.hasOutput and
                    hasattr(p2_instance, 'hasInput') and p2_instance.hasInput):
                    
                    for output in p1_instance.hasOutput:
                        for input_item in p2_instance.hasInput:
                            if output.name == input_item.name:
                                common_products.append(output)
                
                # 적절한 중간 버퍼 찾기
                for resource_id, resource_instance in resources.items():
                    if isinstance(resource_instance, self.onto.IntermediateBuffer):
                        # 각 공통 제품을 이 버퍼에 저장
                        for product in common_products:
                            product.isStoredIn.append(resource_instance)
                            resource_instance.storesProduct.append(product)
                            
                            inferred_mappings.append({
                                "process1": p1_id,
                                "process2": p2_id,
                                "product": product.name,
                                "buffer": resource_id,
                                "rule": "rule_b1_buffer_mapping"
                            })
                        
                        break  # 첫 번째 적절한 버퍼 사용
        
        self.inference_results.extend(inferred_mappings)
        logger.info(f"버퍼 매핑 규칙으로 {len(inferred_mappings)}개 매핑 추론")
        
        return inferred_mappings
    
    def apply_all_rules(self) -> List[Dict[str, Any]]:
        """모든 규칙을 우선순위 순서대로 적용"""
        logger.info("모든 SWRL 규칙 적용 시작")
        
        self.inference_results.clear()
        
        # 1단계: 기본 구조 추론
        self.apply_rule_34_product_flow_sequence()
        self.apply_rule_1_machine_capability()
        
        # 2단계: 상세 매핑 추론
        self.apply_buffer_mapping_rules()
        
        # 3단계는 시뮬레이션 생성 단계에서 처리
        
        logger.info(f"총 {len(self.inference_results)}개 추론 결과 생성")
        return self.inference_results.copy()
    
    def get_inference_results(self) -> List[Dict[str, Any]]:
        """추론 결과 반환"""
        return self.inference_results.copy()
    
    def print_inference_summary(self):
        """추론 결과 요약 출력"""
        print("=== SWRL 추론 결과 요약 ===")
        
        rule_counts = {}
        for result in self.inference_results:
            rule_name = result.get("rule", "unknown")
            rule_counts[rule_name] = rule_counts.get(rule_name, 0) + 1
        
        for rule_name, count in rule_counts.items():
            print(f"📋 {rule_name}: {count}개 추론")
        
        print(f"\\n총 추론 결과: {len(self.inference_results)}개")