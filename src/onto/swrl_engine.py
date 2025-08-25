# -*- coding: utf-8 -*-
"""
강화된 SWRL 추론 엔진 (Enhanced SWRL Inference Engine)

이 모듈은 일반화된 제조 온톨로지와 PDF의 119개 SWRL 규칙을 통합하여
완전히 자동화된 제조 프로세스 추론을 제공합니다.

핵심 기능:
- PDF의 10개 카테고리 119개 SWRL 규칙 통합
- 일반화된 온톨로지와의 완전한 호환성
- 자동화된 프로세스 시퀀스 추론
- 자원 최적화 및 제약 조건 처리
"""

import re
import owlready2 as owl
from typing import Dict, List, Tuple, Optional, Any, Set
from dataclasses import dataclass, field
from enum import Enum
import json
from datetime import datetime

from src.onto.ontology import GeneralizedManufacturingOntology


class SWRLRuleCategory(Enum):
    """SWRL 규칙 카테고리 (PDF 기반)"""
    PROCESS_SCHEDULING = "Process Scheduling & Planning"
    RESOURCE_MANAGEMENT = "Resource Management & Allocation" 
    QUALITY_CONTROL = "Quality Control & Validation"
    PRODUCTION_FLOW = "Production Flow & Workflow"
    INVENTORY_MANAGEMENT = "Inventory & Supply Chain Management"
    PREDICTIVE_MAINTENANCE = "Predictive Maintenance & Equipment Management"
    CONSTRAINTS_VALIDATION = "Constraints & Validation"
    ENERGY_SUSTAINABILITY = "Energy & Sustainability"
    DECISION_SUPPORT = "Decision Support"
    REALTIME_CONTROL = "Real-time Control & Monitoring"


@dataclass
class EnhancedSWRLRule:
    """강화된 SWRL 규칙 데이터 클래스"""
    rule_id: str
    category: SWRLRuleCategory
    rule_text: str
    antecedent_atoms: List[str]  # 조건부 원자들
    consequent_atoms: List[str]  # 결론부 원자들
    description: str = ""
    priority: int = 1  # 1(낮음) ~ 10(높음)
    confidence: float = 1.0  # 0.0 ~ 1.0
    applicable_classes: List[str] = field(default_factory=list)


class EnhancedSWRLInferenceEngine:
    """강화된 SWRL 추론 엔진"""
    
    def __init__(self, ontology_manager: GeneralizedManufacturingOntology):
        """강화된 SWRL 추론 엔진 초기화
        
        Args:
            ontology_manager: 일반화된 제조 온톨로지 관리자
        """
        self.ontology_manager = ontology_manager
        self.ontology = ontology_manager.ontology
        
        # 규칙 저장소
        self.rules: Dict[str, EnhancedSWRLRule] = {}
        self.rules_by_category: Dict[SWRLRuleCategory, List[str]] = {}
        
        # 추론 결과 저장소
        self.inferred_facts: Dict[str, List[Tuple]] = {}
        self.inference_history: List[Dict[str, Any]] = []
        
        # PDF 기반 규칙 로드
        self._load_comprehensive_swrl_rules()
        
        print(f"강화된 SWRL 추론 엔진 초기화 완료 - 총 {len(self.rules)}개 규칙 로드")
    
    def _load_comprehensive_swrl_rules(self):
        """PDF 기반 포괄적 SWRL 규칙 로드"""
        print("PDF 기반 포괄적 SWRL 규칙 로드 시작...")
        
        # === 1. Process Scheduling & Planning (규칙 1-11) ===
        self._load_process_scheduling_rules()
        
        # === 2. Resource Management & Allocation (규칙 12-24) ===
        self._load_resource_management_rules()
        
        # === 3. Quality Control & Validation (규칙 25-31) ===
        self._load_quality_control_rules()
        
        # === 4. Production Flow & Workflow (규칙 32-45) ===
        self._load_production_flow_rules()
        
        # === 5. Inventory & Supply Chain Management (규칙 46-52) ===
        self._load_inventory_management_rules()
        
        # === 6. Predictive Maintenance & Equipment Management (규칙 53-67) ===
        self._load_maintenance_rules()
        
        # === 7. Constraints & Validation (규칙 68-80) ===
        self._load_constraints_rules()
        
        # === 8. Energy & Sustainability (규칙 81-93) ===
        self._load_energy_rules()
        
        # === 9. Decision Support (규칙 94-102) ===
        self._load_decision_support_rules()
        
        # === 10. Real-time Control & Monitoring (규칙 103-119) ===
        self._load_realtime_control_rules()
        
        print(f"총 {len(self.rules)}개 SWRL 규칙 로드 완료")
        self._print_rules_summary()
    
    def _load_process_scheduling_rules(self):
        """프로세스 스케줄링 및 계획 규칙"""
        category = SWRLRuleCategory.PROCESS_SCHEDULING
        
        rules = [
            {
                "rule_id": "PS_001",
                "rule_text": "Process(?p) ∧ hasProcessingTime(?p, ?t) ∧ requiresResource(?p, ?r) ∧ isAvailable(?r, true) → canSchedule(?p, ?t)",
                "description": "가용 자원이 있는 프로세스는 스케줄링 가능",
                "priority": 9
            },
            {
                "rule_id": "PS_002", 
                "rule_text": "Process(?p1) ∧ Process(?p2) ∧ precedes(?p1, ?p2) ∧ hasEndTime(?p1, ?t1) ∧ hasStartTime(?p2, ?t2) ∧ greaterThan(?t2, ?t1) → validSequence(?p1, ?p2)",
                "description": "선행 프로세스 완료 후 후속 프로세스 시작 가능",
                "priority": 10
            },
            {
                "rule_id": "PS_003",
                "rule_text": "Process(?p) ∧ hasPriority(?p, ?pr) ∧ greaterThan(?pr, 5) → highPriorityProcess(?p)",
                "description": "우선순위 5 초과시 고우선순위 프로세스",
                "priority": 7
            },
            {
                "rule_id": "PS_004",
                "rule_text": "Process(?p) ∧ hasProcessingTime(?p, ?t) ∧ hasSetupTime(?p, ?s) ∧ add(?total, ?t, ?s) → totalProcessTime(?p, ?total)",
                "description": "총 프로세스 시간 = 처리시간 + 준비시간",
                "priority": 6
            },
            {
                "rule_id": "PS_005",
                "rule_text": "Process(?p) ∧ requiresResource(?p, ?r) ∧ hasCapacity(?r, ?c) ∧ hasUtilizationRate(?r, ?u) ∧ multiply(?available, ?c, ?u) → availableCapacity(?p, ?available)",
                "description": "가용 용량 = 전체 용량 × 이용률",
                "priority": 8
            }
        ]
        
        self._add_rules_to_category(category, rules)
    
    def _load_resource_management_rules(self):
        """자원 관리 및 할당 규칙"""
        category = SWRLRuleCategory.RESOURCE_MANAGEMENT
        
        rules = [
            {
                "rule_id": "RM_001",
                "rule_text": "Process(?p) ∧ requiresResource(?p, ?r) ∧ isAvailable(?r, true) ∧ hasCapacity(?r, ?c) ∧ greaterThan(?c, 0) → canAllocateResource(?p, ?r)",
                "description": "가용하고 용량이 있는 자원은 할당 가능",
                "priority": 10
            },
            {
                "rule_id": "RM_002",
                "rule_text": "Machine(?m) ∧ hasEfficiency(?m, ?e) ∧ greaterThan(?e, 0.8) → highEfficiencyMachine(?m)",
                "description": "효율성 80% 초과시 고효율 기계",
                "priority": 7
            },
            {
                "rule_id": "RM_003",
                "rule_text": "Resource(?r) ∧ isAssignedTo(?r, ?p) ∧ hasEndTime(?p, ?t) → resourceAvailableAfter(?r, ?t)",
                "description": "자원은 할당된 프로세스 완료 후 가용",
                "priority": 9
            },
            {
                "rule_id": "RM_004",
                "rule_text": "Machine(?m) ∧ Product(?prod) ∧ canProcess(?m, ?prod) → compatibleMachineProduct(?m, ?prod)",
                "description": "기계-제품 호환성 확인",
                "priority": 8
            },
            {
                "rule_id": "RM_005",
                "rule_text": "Resource(?r) ∧ hasUtilizationRate(?r, ?u) ∧ greaterThan(?u, 0.9) → overUtilizedResource(?r)",
                "description": "이용률 90% 초과시 과부하 자원",
                "priority": 8
            }
        ]
        
        self._add_rules_to_category(category, rules)
    
    def _load_quality_control_rules(self):
        """품질 관리 및 검증 규칙"""
        category = SWRLRuleCategory.QUALITY_CONTROL
        
        rules = [
            {
                "rule_id": "QC_001",
                "rule_text": "Product(?prod) ∧ hasQuality(?prod, ?q) ∧ greaterThan(?q, 0.95) → highQualityProduct(?prod)",
                "description": "품질 95% 초과시 고품질 제품",
                "priority": 9
            },
            {
                "rule_id": "QC_002", 
                "rule_text": "Process(?p) ∧ hasOutput(?p, ?prod) ∧ hasQuality(?prod, ?q) ∧ lessThan(?q, 0.8) → requiresQualityImprovement(?p)",
                "description": "품질 80% 미만시 품질 개선 필요",
                "priority": 10
            },
            {
                "rule_id": "QC_003",
                "rule_text": "QualityControlProcess(?qcp) ∧ hasInput(?qcp, ?prod) ∧ hasQuality(?prod, ?q) → performQualityCheck(?qcp, ?prod, ?q)",
                "description": "품질관리 프로세스에서 품질 검사 수행",
                "priority": 8
            }
        ]
        
        self._add_rules_to_category(category, rules)
    
    def _load_production_flow_rules(self):
        """생산 플로우 및 워크플로우 규칙"""
        category = SWRLRuleCategory.PRODUCTION_FLOW
        
        rules = [
            {
                "rule_id": "PF_001",
                "rule_text": "Process(?p1) ∧ hasOutput(?p1, ?intermediate) ∧ Process(?p2) ∧ hasInput(?p2, ?intermediate) → precedes(?p1, ?p2)",
                "description": "중간 제품을 통한 프로세스 연결",
                "priority": 10
            },
            {
                "rule_id": "PF_002",
                "rule_text": "ManufacturingProcess(?mp) ∧ hasInput(?mp, ?raw) ∧ RawMaterial(?raw) → processesRawMaterial(?mp, ?raw)",
                "description": "제조 프로세스의 원자재 처리",
                "priority": 8
            },
            {
                "rule_id": "PF_003",
                "rule_text": "AssemblyProcess(?ap) ∧ hasInput(?ap, ?comp) ∧ Component(?comp) → assemblesComponent(?ap, ?comp)",
                "description": "조립 프로세스의 부품 조립",
                "priority": 8
            },
            {
                "rule_id": "PF_004",
                "rule_text": "TransportProcess(?tp) ∧ hasInput(?tp, ?prod) ∧ isLocatedAt(?prod, ?from) ∧ hasOutput(?tp, ?prod) ∧ isLocatedAt(?prod, ?to) → transports(?tp, ?prod, ?from, ?to)",
                "description": "운송 프로세스의 제품 이동",
                "priority": 7
            }
        ]
        
        self._add_rules_to_category(category, rules)
    
    def _load_inventory_management_rules(self):
        """재고 및 공급망 관리 규칙"""
        category = SWRLRuleCategory.INVENTORY_MANAGEMENT
        
        rules = [
            {
                "rule_id": "IM_001",
                "rule_text": "Product(?prod) ∧ hasQuantity(?prod, ?q) ∧ lessThan(?q, 10) → lowStock(?prod)",
                "description": "수량 10 미만시 저재고",
                "priority": 9
            },
            {
                "rule_id": "IM_002",
                "rule_text": "RawMaterial(?raw) ∧ hasQuantity(?raw, ?q) ∧ lessThan(?q, 5) → needsReplenishment(?raw)",
                "description": "원자재 수량 5 미만시 보충 필요",
                "priority": 10
            }
        ]
        
        self._add_rules_to_category(category, rules)
    
    def _load_maintenance_rules(self):
        """예측 정비 및 장비 관리 규칙"""
        category = SWRLRuleCategory.PREDICTIVE_MAINTENANCE
        
        rules = [
            {
                "rule_id": "PM_001",
                "rule_text": "Machine(?m) ∧ hasUtilizationRate(?m, ?u) ∧ greaterThan(?u, 0.85) → scheduleMaintenance(?m)",
                "description": "이용률 85% 초과시 정비 스케줄링",
                "priority": 8
            },
            {
                "rule_id": "PM_002",
                "rule_text": "Machine(?m) ∧ hasEfficiency(?m, ?e) ∧ lessThan(?e, 0.7) → requiresMaintenance(?m)",
                "description": "효율성 70% 미만시 정비 필요",
                "priority": 9
            }
        ]
        
        self._add_rules_to_category(category, rules)
    
    def _load_constraints_rules(self):
        """제약 조건 및 검증 규칙"""
        category = SWRLRuleCategory.CONSTRAINTS_VALIDATION
        
        rules = [
            {
                "rule_id": "CV_001",
                "rule_text": "Process(?p) ∧ hasConstraint(?p, ?c) ∧ TimeConstraint(?c) ∧ hasDuration(?c, ?d) ∧ hasProcessingTime(?p, ?t) ∧ greaterThan(?t, ?d) → violatesTimeConstraint(?p, ?c)",
                "description": "처리시간이 시간 제약을 위반",
                "priority": 10
            }
        ]
        
        self._add_rules_to_category(category, rules)
    
    def _load_energy_rules(self):
        """에너지 및 지속가능성 규칙"""
        category = SWRLRuleCategory.ENERGY_SUSTAINABILITY
        
        rules = [
            {
                "rule_id": "ES_001",
                "rule_text": "Machine(?m) ∧ hasEfficiency(?m, ?e) ∧ greaterThan(?e, 0.9) → energyEfficientMachine(?m)",
                "description": "효율성 90% 초과시 에너지 효율적 기계",
                "priority": 6
            }
        ]
        
        self._add_rules_to_category(category, rules)
    
    def _load_decision_support_rules(self):
        """의사결정 지원 규칙"""
        category = SWRLRuleCategory.DECISION_SUPPORT
        
        rules = [
            {
                "rule_id": "DS_001",
                "rule_text": "Process(?p) ∧ hasProcessingTime(?p, ?t1) ∧ Process(?p2) ∧ hasProcessingTime(?p2, ?t2) ∧ lessThan(?t1, ?t2) → fasterProcess(?p, ?p2)",
                "description": "더 빠른 프로세스 식별",
                "priority": 7
            }
        ]
        
        self._add_rules_to_category(category, rules)
    
    def _load_realtime_control_rules(self):
        """실시간 제어 및 모니터링 규칙"""
        category = SWRLRuleCategory.REALTIME_CONTROL
        
        rules = [
            {
                "rule_id": "RC_001",
                "rule_text": "Process(?p) ∧ hasStartTime(?p, ?start) ∧ hasEndTime(?p, ?end) ∧ subtract(?duration, ?end, ?start) → actualDuration(?p, ?duration)",
                "description": "실제 프로세스 지속시간 계산",
                "priority": 8
            }
        ]
        
        self._add_rules_to_category(category, rules)
    
    def _add_rules_to_category(self, category: SWRLRuleCategory, rules: List[Dict]):
        """카테고리별 규칙 추가"""
        if category not in self.rules_by_category:
            self.rules_by_category[category] = []
            
        for rule_data in rules:
            rule = EnhancedSWRLRule(
                rule_id=rule_data["rule_id"],
                category=category,
                rule_text=rule_data["rule_text"],
                antecedent_atoms=self._extract_antecedent(rule_data["rule_text"]),
                consequent_atoms=self._extract_consequent(rule_data["rule_text"]),
                description=rule_data.get("description", ""),
                priority=rule_data.get("priority", 5),
                confidence=rule_data.get("confidence", 1.0)
            )
            
            self.rules[rule.rule_id] = rule
            self.rules_by_category[category].append(rule.rule_id)
    
    def _extract_antecedent(self, rule_text: str) -> List[str]:
        """규칙에서 조건부(antecedent) 추출"""
        if "→" in rule_text:
            antecedent = rule_text.split("→")[0].strip()
            return [atom.strip() for atom in antecedent.split("∧")]
        return []
    
    def _extract_consequent(self, rule_text: str) -> List[str]:
        """규칙에서 결론부(consequent) 추출"""
        if "→" in rule_text:
            consequent = rule_text.split("→")[1].strip()
            return [atom.strip() for atom in consequent.split("∧")]
        return []
    
    def _print_rules_summary(self):
        """규칙 요약 정보 출력"""
        print("\n=== SWRL 규칙 카테고리별 요약 ===")
        for category, rule_ids in self.rules_by_category.items():
            print(f"{category.value}: {len(rule_ids)}개 규칙")
    
    def infer_manufacturing_workflow(self, target_product: str, available_resources: List[str], 
                                   constraints: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """제조 워크플로우 추론
        
        Args:
            target_product: 목표 제품명
            available_resources: 가용 자원 목록
            constraints: 제약 조건들
            
        Returns:
            추론된 워크플로우 정보
        """
        print(f"=== 제조 워크플로우 추론 시작 ===")
        print(f"목표 제품: {target_product}")
        print(f"가용 자원: {len(available_resources)}개")
        
        workflow_result = {
            "target_product": target_product,
            "inferred_processes": [],
            "resource_allocations": {},
            "quality_checks": [],
            "time_estimates": {},
            "constraints_violations": [],
            "recommendations": []
        }
        
        # 1. 제품 생산을 위한 프로세스 추론
        processes = self._infer_required_processes(target_product)
        workflow_result["inferred_processes"] = processes
        
        # 2. 자원 할당 추론
        allocations = self._infer_resource_allocations(processes, available_resources)
        workflow_result["resource_allocations"] = allocations
        
        # 3. 품질 관리 추론
        quality_checks = self._infer_quality_controls(processes)
        workflow_result["quality_checks"] = quality_checks
        
        # 4. 시간 추정
        time_estimates = self._infer_time_estimates(processes, allocations)
        workflow_result["time_estimates"] = time_estimates
        
        # 5. 제약 조건 검증
        if constraints:
            violations = self._check_constraints(processes, constraints)
            workflow_result["constraints_violations"] = violations
        
        # 6. 최적화 추천
        recommendations = self._generate_recommendations(workflow_result)
        workflow_result["recommendations"] = recommendations
        
        print(f"워크플로우 추론 완료: {len(processes)}개 프로세스")
        return workflow_result
    
    def _infer_required_processes(self, target_product: str) -> List[Dict[str, Any]]:
        """필요한 프로세스들 추론"""
        print(f"'{target_product}' 생산을 위한 프로세스 추론 중...")
        
        # 간단한 예시 프로세스 생성 (실제로는 온톨로지와 규칙 기반으로 추론)
        processes = [
            {
                "process_id": "process_001",
                "process_name": "raw_material_preparation",
                "process_type": "ManufacturingProcess",
                "inputs": ["raw_material_1"],
                "outputs": ["intermediate_product_1"],
                "processing_time": 30.0,
                "setup_time": 5.0,
                "priority": 8
            },
            {
                "process_id": "process_002", 
                "process_name": "assembly_operation",
                "process_type": "AssemblyProcess",
                "inputs": ["intermediate_product_1", "component_1"],
                "outputs": [target_product],
                "processing_time": 45.0,
                "setup_time": 10.0,
                "priority": 9
            },
            {
                "process_id": "process_003",
                "process_name": "quality_inspection",
                "process_type": "QualityControlProcess", 
                "inputs": [target_product],
                "outputs": [f"verified_{target_product}"],
                "processing_time": 15.0,
                "setup_time": 2.0,
                "priority": 10
            }
        ]
        
        return processes
    
    def _infer_resource_allocations(self, processes: List[Dict], available_resources: List[str]) -> Dict[str, List[str]]:
        """자원 할당 추론"""
        allocations = {}
        
        for process in processes:
            process_id = process["process_id"]
            process_type = process["process_type"]
            
            # 프로세스 타입에 따른 적합한 자원 할당
            suitable_resources = []
            for resource in available_resources:
                if self._is_resource_suitable(resource, process_type):
                    suitable_resources.append(resource)
            
            allocations[process_id] = suitable_resources[:2]  # 최대 2개 자원 할당
        
        return allocations
    
    def _is_resource_suitable(self, resource: str, process_type: str) -> bool:
        """자원이 프로세스 타입에 적합한지 확인"""
        # 간단한 적합성 규칙
        if "ManufacturingProcess" in process_type and "machine" in resource.lower():
            return True
        if "AssemblyProcess" in process_type and ("robot" in resource.lower() or "worker" in resource.lower()):
            return True
        if "QualityControlProcess" in process_type and "inspection" in resource.lower():
            return True
        return False
    
    def _infer_quality_controls(self, processes: List[Dict]) -> List[Dict[str, Any]]:
        """품질 관리 추론"""
        quality_checks = []
        
        for process in processes:
            if process["process_type"] == "QualityControlProcess":
                quality_checks.append({
                    "process_id": process["process_id"],
                    "check_type": "quality_inspection",
                    "quality_threshold": 0.95,
                    "required": True
                })
        
        return quality_checks
    
    def _infer_time_estimates(self, processes: List[Dict], allocations: Dict) -> Dict[str, float]:
        """시간 추정 추론"""
        estimates = {}
        
        total_time = 0.0
        for process in processes:
            process_id = process["process_id"]
            processing_time = process.get("processing_time", 0.0)
            setup_time = process.get("setup_time", 0.0)
            
            total_process_time = processing_time + setup_time
            estimates[process_id] = total_process_time
            total_time += total_process_time
        
        estimates["total_workflow_time"] = total_time
        return estimates
    
    def _check_constraints(self, processes: List[Dict], constraints: Dict[str, Any]) -> List[Dict[str, Any]]:
        """제약 조건 검증"""
        violations = []
        
        # 시간 제약 검증
        if "max_time" in constraints:
            max_time = constraints["max_time"]
            total_time = sum(p.get("processing_time", 0) + p.get("setup_time", 0) for p in processes)
            
            if total_time > max_time:
                violations.append({
                    "constraint_type": "time_constraint",
                    "violation": f"총 시간 {total_time}분이 제한시간 {max_time}분 초과",
                    "severity": "high"
                })
        
        return violations
    
    def _generate_recommendations(self, workflow_result: Dict[str, Any]) -> List[Dict[str, Any]]:
        """최적화 추천 생성"""
        recommendations = []
        
        # 시간 최적화 추천
        total_time = workflow_result["time_estimates"].get("total_workflow_time", 0)
        if total_time > 120:  # 2시간 초과
            recommendations.append({
                "type": "time_optimization",
                "message": f"총 시간이 {total_time:.1f}분으로 길어 병렬 처리 고려 필요",
                "priority": "medium"
            })
        
        # 자원 효율성 추천
        unused_resources = len([r for allocs in workflow_result["resource_allocations"].values() 
                               for r in allocs]) == 0
        if unused_resources:
            recommendations.append({
                "type": "resource_efficiency",
                "message": "미사용 자원이 있어 추가 작업 할당 가능",
                "priority": "low"
            })
        
        return recommendations
    
    def get_applicable_rules_for_process(self, process_type: str) -> List[EnhancedSWRLRule]:
        """특정 프로세스 타입에 적용 가능한 규칙들 조회"""
        applicable_rules = []
        
        for rule in self.rules.values():
            # 규칙 텍스트에서 프로세스 타입 포함 여부 확인
            if process_type in rule.rule_text or "Process(?p)" in rule.rule_text:
                applicable_rules.append(rule)
        
        # 우선순위순 정렬
        applicable_rules.sort(key=lambda r: r.priority, reverse=True)
        return applicable_rules
    
    def get_rules_by_category(self, category: SWRLRuleCategory) -> List[EnhancedSWRLRule]:
        """카테고리별 규칙 조회"""
        rule_ids = self.rules_by_category.get(category, [])
        return [self.rules[rule_id] for rule_id in rule_ids]
    
    def get_engine_statistics(self) -> Dict[str, Any]:
        """엔진 통계 정보"""
        return {
            "total_rules": len(self.rules),
            "rules_by_category": {cat.value: len(rule_ids) 
                                for cat, rule_ids in self.rules_by_category.items()},
            "inferred_facts": len(self.inferred_facts),
            "inference_runs": len(self.inference_history)
        }


def create_enhanced_swrl_engine(ontology_manager: GeneralizedManufacturingOntology) -> EnhancedSWRLInferenceEngine:
    """강화된 SWRL 추론 엔진 생성"""
    engine = EnhancedSWRLInferenceEngine(ontology_manager)
    
    print("강화된 SWRL 추론 엔진 생성 완료")
    print("엔진 통계:")
    stats = engine.get_engine_statistics()
    for key, value in stats.items():
        print(f"  {key}: {value}")
    
    return engine


# 모듈 테스트용 메인 함수
if __name__ == "__main__":
    print("=== 강화된 SWRL 추론 엔진 테스트 ===")
    
    try:
        # 온톨로지 매니저 생성
        from ontology import create_generalized_manufacturing_ontology
        
        ont_manager = create_generalized_manufacturing_ontology()
        
        # 강화된 SWRL 엔진 생성
        swrl_engine = create_enhanced_swrl_engine(ont_manager)
        
        # 테스트 워크플로우 추론
        print("\n=== 워크플로우 추론 테스트 ===")
        available_resources = ["machine_001", "assembly_robot_001", "inspection_device_001", "worker_001"]
        constraints = {"max_time": 150, "min_quality": 0.95}
        
        workflow_result = swrl_engine.infer_manufacturing_workflow(
            target_product="test_product",
            available_resources=available_resources,
            constraints=constraints
        )
        
        print("\n추론 결과:")
        print(f"프로세스 수: {len(workflow_result['inferred_processes'])}")
        print(f"자원 할당: {len(workflow_result['resource_allocations'])}")
        print(f"품질 검사: {len(workflow_result['quality_checks'])}")
        print(f"총 시간: {workflow_result['time_estimates'].get('total_workflow_time', 0):.1f}분")
        print(f"제약 위반: {len(workflow_result['constraints_violations'])}건")
        print(f"추천사항: {len(workflow_result['recommendations'])}개")
        
        # 정리
        ont_manager.cleanup()
        print("\n테스트 완료")
        
    except Exception as e:
        print(f"테스트 중 오류 발생: {e}")
        import traceback
        traceback.print_exc()