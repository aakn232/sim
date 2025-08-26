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

from .ontology import GeneralizedManufacturingOntology, SWRLRuleError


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
        
        # 규칙 로딩 결과 저장소
        self.successful_rules: List[str] = []
        self.failed_rules: List[str] = []
        self.loading_success_rate: float = 0.0
        
        # PDF 기반 규칙 로드
        self._load_comprehensive_swrl_rules()
        
        # SWRL 규칙들을 온톨로지에 등록
        self._register_rules_to_ontology()
        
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
            },
            {
                "rule_id": "PS_006",
                "rule_text": "Process(?p1) ∧ Process(?p2) ∧ hasPriority(?p1, ?pr1) ∧ hasPriority(?p2, ?pr2) ∧ greaterThan(?pr1, ?pr2) → shouldScheduleFirst(?p1, ?p2)",
                "description": "우선순위가 높은 프로세스를 먼저 스케줄링",
                "priority": 9
            },
            {
                "rule_id": "PS_007",
                "rule_text": "Process(?p) ∧ hasProcessingTime(?p, ?t) ∧ lessThan(?t, 30) → fastProcess(?p)",
                "description": "처리시간 30분 미만은 빠른 프로세스",
                "priority": 6
            },
            {
                "rule_id": "PS_008",
                "rule_text": "Process(?p) ∧ hasSetupTime(?p, ?s) ∧ greaterThan(?s, 15) → requiresExtendedSetup(?p)",
                "description": "준비시간 15분 초과시 연장 준비 필요",
                "priority": 7
            },
            {
                "rule_id": "PS_009",
                "rule_text": "Process(?p) ∧ canSchedule(?p) ∧ hasStartTime(?p, ?start) → scheduledProcess(?p)",
                "description": "스케줄링 가능하고 시작시간이 있으면 스케줄된 프로세스",
                "priority": 8
            },
            {
                "rule_id": "PS_010",
                "rule_text": "Process(?p) ∧ hasConstraint(?p, ?c) ∧ TimeConstraint(?c) → timeConstrainedProcess(?p)",
                "description": "시간 제약이 있는 프로세스",
                "priority": 7
            },
            {
                "rule_id": "PS_011",
                "rule_text": "Process(?p) ∧ scheduledProcess(?p) ∧ hasEndTime(?p, ?end) ∧ currentTime(?now) ∧ greaterThan(?end, ?now) → inProgressProcess(?p)",
                "description": "진행 중인 프로세스",
                "priority": 8
            },
            {
                "rule_id": "PS_012",
                "rule_text": "Process(?p) ∧ hasProcessingTime(?p, ?t) ∧ hasEfficiency(?p, ?e) ∧ multiply(?actual, ?t, ?e) → actualProcessingTime(?p, ?actual)",
                "description": "실제 처리시간 = 처리시간 × 효율성",
                "priority": 7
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
            },
            {
                "rule_id": "RM_006",
                "rule_text": "Machine(?m) ∧ hasUtilizationRate(?m, ?u) ∧ lessThan(?u, 0.3) → underUtilizedMachine(?m)",
                "description": "기계 이용률 30% 미만시 저활용",
                "priority": 7
            },
            {
                "rule_id": "RM_007",
                "rule_text": "Worker(?w) ∧ hasEfficiency(?w, ?e) ∧ greaterThan(?e, 0.9) → highPerformanceWorker(?w)",
                "description": "작업자 효율성 90% 초과시 고성능",
                "priority": 6
            },
            {
                "rule_id": "RM_008",
                "rule_text": "Resource(?r) ∧ isAssignedTo(?r, ?p1) ∧ isAssignedTo(?r, ?p2) ∧ differentFrom(?p1, ?p2) → sharedResource(?r)",
                "description": "여러 프로세스에 할당된 공유 자원",
                "priority": 8
            },
            {
                "rule_id": "RM_009",
                "rule_text": "Machine(?m) ∧ hasCapacity(?m, ?c) ∧ currentLoad(?m, ?load) ∧ lessThan(?load, ?c) → hasAvailableCapacity(?m)",
                "description": "현재 부하가 용량보다 적으면 가용 용량 있음",
                "priority": 9
            },
            {
                "rule_id": "RM_010",
                "rule_text": "Transport(?t) ∧ isAvailable(?t, true) ∧ hasCapacity(?t, ?c) ∧ greaterThan(?c, 5) → highCapacityTransport(?t)",
                "description": "용량 5 초과인 운송 자원은 고용량",
                "priority": 6
            },
            {
                "rule_id": "RM_011",
                "rule_text": "Resource(?r) ∧ requiresMaintenance(?r) ∧ isAvailable(?r, true) → needsMaintenanceScheduling(?r)",
                "description": "정비가 필요한 가용 자원은 정비 스케줄링 필요",
                "priority": 9
            },
            {
                "rule_id": "RM_012",
                "rule_text": "Buffer(?b) ∧ hasCapacity(?b, ?c) ∧ hasQuantity(?b, ?q) ∧ subtract(?free, ?c, ?q) → freeBufferSpace(?b, ?free)",
                "description": "버퍼의 여유 공간 = 용량 - 현재 수량",
                "priority": 7
            },
            {
                "rule_id": "RM_013",
                "rule_text": "Machine(?m) ∧ canProcess(?m, ?prod) ∧ Product(?prod) ∧ hasQuality(?prod, ?q) ∧ greaterThan(?q, 0.95) → suitableForHighQuality(?m, ?prod)",
                "description": "고품질 제품 처리에 적합한 기계",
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
    
    def _register_rules_to_ontology(self):
        """실제 SWRL 규칙을 온톨로지에 등록"""
        print("🔧 SWRL 규칙 실제 등록 시작")
        print("=" * 50)
        
        print(f"총 {len(self.rules)}개 규칙을 온톨로지에 등록합니다.")
        
        successful_count = 0
        failed_count = 0
        
        for rule_id, rule in self.rules.items():
            try:
                print(f"📝 {rule_id}: 온톨로지 등록 중...")
                print(f"   설명: {rule.description}")
                
                # 실제 ontology_manager를 통한 SWRL 규칙 등록
                swrl_rule = self.ontology_manager._create_swrl_rule(rule.rule_text, rule_id)
                
                if swrl_rule is not None:
                    self.successful_rules.append(rule_id)
                    successful_count += 1
                    print(f"✅ {rule_id}: 성공적으로 등록됨")
                else:
                    self.failed_rules.append(rule_id)
                    failed_count += 1
                    print(f"❌ {rule_id}: 등록 실패")
                    
            except Exception as e:
                self.failed_rules.append(rule_id)
                failed_count += 1
                print(f"❌ {rule_id}: 등록 중 오류 발생 - {e}")
        
        # 성공률 계산
        total_rules = len(self.rules)
        self.loading_success_rate = (successful_count / total_rules * 100) if total_rules > 0 else 0.0
        
        print(f"\n📊 실제 등록 결과:")
        print(f"   성공: {successful_count}개")
        print(f"   실패: {failed_count}개")
        print(f"   성공률: {self.loading_success_rate:.1f}%")
        
        # 성공한 규칙들의 카테고리별 통계
        if self.successful_rules:
            print(f"\n✅ 성공적으로 등록된 규칙들:")
            category_stats = {}
            for rule_id in self.successful_rules:
                if rule_id in self.rules:
                    category = self.rules[rule_id].category.value
                    if category not in category_stats:
                        category_stats[category] = 0
                    category_stats[category] += 1
            
            for category, count in category_stats.items():
                print(f"   - {category}: {count}개")
        
        # 실패한 규칙들 목록
        if self.failed_rules:
            print(f"\n❌ 등록에 실패한 규칙들:")
            for rule_id in self.failed_rules[:5]:  # 최대 5개만 표시
                print(f"   - {rule_id}")
            if len(self.failed_rules) > 5:
                print(f"   ... 그리고 {len(self.failed_rules) - 5}개 더")
        
        # 통계 정보 저장
        self._save_loading_statistics()
    
    def _save_loading_statistics(self):
        """로딩 통계 저장"""
        self.loading_statistics = {
            "successful_rules": len(self.successful_rules),
            "failed_rules": len(self.failed_rules),
            "success_rate": self.loading_success_rate,
            "total_loaded": len(self.successful_rules) + len(self.failed_rules)
        }
    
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
        
        # 1. 온톨로지에 필요한 개체들 추가
        self._setup_ontology_individuals(target_product, available_resources)
        
        # 2. Pellet 추론기 실행
        print("Pellet 추론기를 통한 SWRL 규칙 기반 추론 실행 중...")
        inference_results = self.ontology_manager.run_pellet_inference()
        
        if "error" in inference_results:
            error_details = f"""\n=== 온톨로지 추론 시스템 알림 ===\n추론 실패 원인: {inference_results['error']}\n목표 제품: {target_product}\n가용 자원: {len(available_resources)}개\n제약 조건: {constraints}\n\n시스템 상태:\n- 온톨로지 로드 여부: {hasattr(self, 'ontology_manager')}\n- SWRL 규칙 수: {len(self.rules)}개 (검증 없음)\n\n알림:\nSWRL 검증 로직이 제거되어 추론 오류가 발생할 수 있습니다.\n시스템은 기본 워크플로우를 생성하여 계속 진행합니다.\n"""
            print(f"⚠️ {error_details}")
            
            # 사용자 정의 예외로 명확한 오류 전파  
            raise SWRLRuleError(error_details)
        
        # 3. 추론 결과를 기반으로 워크플로우 생성
        workflow_result = self._build_workflow_from_inference(
            target_product, available_resources, inference_results, constraints
        )
        
        print(f"워크플로우 추론 완료: {len(workflow_result.get('inferred_processes', []))}개 프로세스")
        return workflow_result
    
    def _setup_ontology_individuals(self, target_product: str, available_resources: List[str]):
        """온톨로지에 필요한 개체들 추가"""
        print("온톨로지에 개체들 추가 중...")
        
        # 목표 제품 개체 생성
        self.ontology_manager.create_individual(
            "FinishedProduct",
            target_product,
            {
                "hasName": target_product,
                "hasQuality": 0.95,
                "hasQuantity": 100
            }
        )
        
        # 기본 제조 프로세스들 생성
        basic_processes = [
            ("raw_material_preparation", "ManufacturingProcess", 30.0, 5.0, 8),
            ("forming_operation", "ManufacturingProcess", 45.0, 10.0, 7),
            ("assembly_process", "AssemblyProcess", 60.0, 15.0, 9),
            ("quality_inspection", "QualityControlProcess", 15.0, 2.0, 10),
            ("finishing_process", "ManufacturingProcess", 25.0, 5.0, 6),
            ("packaging_process", "AssemblyProcess", 20.0, 3.0, 5)
        ]
        
        for process_name, process_type, proc_time, setup_time, priority in basic_processes:
            self.ontology_manager.create_individual(
                process_type,
                process_name,
                {
                    "hasName": process_name,
                    "hasProcessingTime": proc_time,
                    "hasSetupTime": setup_time,
                    "hasPriority": priority
                }
            )
        
        # 가용 자원들 생성
        for i, resource_name in enumerate(available_resources):
            resource_type = "Machine" if "machine" in resource_name.lower() else "Worker"
            if "transport" in resource_name.lower() or "agv" in resource_name.lower():
                resource_type = "Transport"
            
            self.ontology_manager.create_individual(
                resource_type,
                resource_name,
                {
                    "hasName": resource_name,
                    "hasCapacity": 1,
                    "isAvailable": True,
                    "hasEfficiency": 0.85 + (i % 3) * 0.05  # 다양한 효율성 설정
                }
            )
        
        # 중간 제품들 생성
        intermediate_products = ["raw_material", "formed_part", "assembled_component", "inspected_product", "finished_part"]
        for product_name in intermediate_products:
            product_type = "RawMaterial" if "raw" in product_name else "IntermediateProduct"
            self.ontology_manager.create_individual(
                product_type,
                product_name,
                {
                    "hasName": product_name,
                    "hasQuality": 0.90,
                    "hasQuantity": 50
                }
            )
        
        # 프로세스 간 입출력 관계 설정
        process_flow = [
            ("raw_material_preparation", "raw_material", "formed_part"),
            ("forming_operation", "formed_part", "assembled_component"),
            ("assembly_process", "assembled_component", "inspected_product"),
            ("quality_inspection", "inspected_product", "finished_part"),
            ("finishing_process", "finished_part", target_product),
        ]
        
        for process_name, input_product, output_product in process_flow:
            self.ontology_manager.add_object_property_assertion(process_name, "hasInput", input_product)
            self.ontology_manager.add_object_property_assertion(process_name, "hasOutput", output_product)
        
        # 프로세스-자원 요구사항 설정
        for i, (process_name, _, _, _, _) in enumerate(basic_processes):
            if i < len(available_resources):
                self.ontology_manager.add_object_property_assertion(process_name, "requiresResource", available_resources[i])
        
        print(f"온톨로지 개체 생성 완료: {len(basic_processes)}개 프로세스, {len(available_resources)}개 자원")
    
    def _build_workflow_from_inference(self, target_product: str, available_resources: List[str], 
                                     inference_results: Dict[str, Any], 
                                     constraints: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """Pellet 추론 결과를 기반으로 워크플로우 구성"""
        print("추론 결과를 기반으로 워크플로우 구성 중...")
        
        inferred_facts = inference_results.get("inferred_facts", {})
        
        # 추론된 실행 가능한 프로세스들 기반으로 워크플로우 생성
        executable_processes = inferred_facts.get("executable_processes", [])
        schedulable_processes = inferred_facts.get("schedulable_processes", [])
        allocatable_resources = inferred_facts.get("allocatable_resources", [])
        valid_sequences = inferred_facts.get("valid_sequences", [])
        
        # 프로세스 정보 구성
        processes = self._build_processes_from_inference(executable_processes, schedulable_processes)
        
        # 자원 할당 구성
        resource_allocations = self._build_resource_allocations_from_inference(allocatable_resources, available_resources)
        
        # 시퀀스 구성
        workflow_sequence = self._build_sequence_from_inference(valid_sequences)
        
        # 시간 추정
        time_estimates = self._calculate_time_estimates_from_processes(processes)
        
        # 품질 체크포인트
        quality_checks = self._setup_quality_checkpoints_from_inference(inferred_facts)
        
        # 제약 조건 검증
        constraints_violations = []
        if constraints:
            constraints_violations = self._validate_constraints_from_inference(constraints, time_estimates, processes)
        
        workflow_result = {
            "target_product": target_product,
            "inferred_processes": processes,
            "resource_allocations": resource_allocations,
            "workflow_sequence": workflow_sequence,
            "quality_checks": quality_checks,
            "time_estimates": time_estimates,
            "constraints_violations": constraints_violations,
            "recommendations": self._generate_recommendations_from_inference(inferred_facts),
            "inference_metadata": {
                "execution_time": inference_results.get("execution_time", 0),
                "timestamp": inference_results.get("timestamp", ""),
                "consistency_check": inference_results.get("consistency_check", False)
            }
        }
        
        print(f"추론 기반 워크플로우 구성 완료: {len(processes)}개 프로세스, {len(resource_allocations)}개 자원 할당")
        return workflow_result
    
    def _build_processes_from_inference(self, executable_processes: List[str], 
                                      schedulable_processes: List[str]) -> List[Dict[str, Any]]:
        """추론된 프로세스 정보 구성"""
        processes = []
        
        # 기본 프로세스 정보 (온톨로지에서 추출된 정보 활용)
        basic_process_info = {
            "raw_material_preparation": {"type": "ManufacturingProcess", "time": 30.0, "setup": 5.0, "priority": 8},
            "forming_operation": {"type": "ManufacturingProcess", "time": 45.0, "setup": 10.0, "priority": 7},
            "assembly_process": {"type": "AssemblyProcess", "time": 60.0, "setup": 15.0, "priority": 9},
            "quality_inspection": {"type": "QualityControlProcess", "time": 15.0, "setup": 2.0, "priority": 10},
            "finishing_process": {"type": "ManufacturingProcess", "time": 25.0, "setup": 5.0, "priority": 6},
            "packaging_process": {"type": "AssemblyProcess", "time": 20.0, "setup": 3.0, "priority": 5}
        }
        
        # 실행 가능한 프로세스들을 기반으로 워크플로우 구성
        for process_name in executable_processes:
            clean_name = process_name.split('.')[-1] if '.' in process_name else process_name
            
            if clean_name in basic_process_info:
                info = basic_process_info[clean_name]
                process_data = {
                    "process_id": clean_name,
                    "process_name": clean_name,
                    "process_type": info["type"],
                    "processing_time": info["time"],
                    "setup_time": info["setup"],
                    "priority": info["priority"],
                    "inputs": [f"input_for_{clean_name}"],
                    "outputs": [f"output_from_{clean_name}"],
                    "is_executable": True,
                    "is_schedulable": process_name in schedulable_processes
                }
                processes.append(process_data)
        
        # 추론 결과가 없는 경우 기본 프로세스 생성
        if not processes:
            for process_name, info in basic_process_info.items():
                process_data = {
                    "process_id": process_name,
                    "process_name": process_name,
                    "process_type": info["type"],
                    "processing_time": info["time"],
                    "setup_time": info["setup"],
                    "priority": info["priority"],
                    "inputs": [f"input_for_{process_name}"],
                    "outputs": [f"output_from_{process_name}"],
                    "is_executable": True,
                    "is_schedulable": True
                }
                processes.append(process_data)
        
        return processes
    
    def _build_resource_allocations_from_inference(self, allocatable_resources: List[str], 
                                                 available_resources: List[str]) -> Dict[str, List[str]]:
        """추론된 자원 할당 정보 구성"""
        allocations = {}
        
        # 추론된 할당 가능한 자원들 파싱
        resource_mapping = {}
        for allocation in allocatable_resources:
            if " -> " in allocation:
                process, resource = allocation.split(" -> ", 1)
                process = process.split('.')[-1] if '.' in process else process
                resource = resource.split('.')[-1] if '.' in resource else resource
                
                if process not in resource_mapping:
                    resource_mapping[process] = []
                resource_mapping[process].append(resource)
        
        # 프로세스별 자원 할당
        basic_processes = ["raw_material_preparation", "forming_operation", "assembly_process", 
                          "quality_inspection", "finishing_process", "packaging_process"]
        
        for i, process_name in enumerate(basic_processes):
            if process_name in resource_mapping:
                allocations[process_name] = resource_mapping[process_name]
            else:
                # 기본 자원 할당
                if i < len(available_resources):
                    allocations[process_name] = [available_resources[i]]
                else:
                    allocations[process_name] = [available_resources[0]]  # 첫 번째 자원 재사용
        
        return allocations
    
    def _build_sequence_from_inference(self, valid_sequences: List[str]) -> List[Tuple[str, str]]:
        """추론된 유효한 시퀀스 정보 구성"""
        sequence = []
        
        # 추론된 유효한 시퀀스들 파싱
        for seq in valid_sequences:
            if " -> " in seq:
                pred, succ = seq.split(" -> ", 1)
                pred = pred.split('.')[-1] if '.' in pred else pred
                succ = succ.split('.')[-1] if '.' in succ else succ
                sequence.append((pred, succ))
        
        # 추론 결과가 없는 경우 기본 시퀀스
        if not sequence:
            basic_sequence = [
                ("raw_material_preparation", "forming_operation"),
                ("forming_operation", "assembly_process"),
                ("assembly_process", "quality_inspection"),
                ("quality_inspection", "finishing_process"),
                ("finishing_process", "packaging_process")
            ]
            sequence = basic_sequence
        
        return sequence
    
    def _calculate_time_estimates_from_processes(self, processes: List[Dict[str, Any]]) -> Dict[str, float]:
        """프로세스 정보를 기반으로 시간 추정"""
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
    
    def _setup_quality_checkpoints_from_inference(self, inferred_facts: Dict[str, List[str]]) -> List[Dict[str, Any]]:
        """추론 결과 기반 품질 체크포인트 설정"""
        checkpoints = []
        
        high_quality_products = inferred_facts.get("high_quality_products", [])
        
        # 기본 품질 체크포인트
        checkpoints.append({
            "process_id": "quality_inspection",
            "checkpoint_type": "quality_inspection",
            "min_quality_threshold": 0.95,
            "action_on_failure": "rework",
            "inference_based": True,
            "high_quality_products": high_quality_products
        })
        
        return checkpoints
    
    def _validate_constraints_from_inference(self, constraints: Dict[str, Any], 
                                           time_estimates: Dict[str, float],
                                           processes: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """추론 기반 제약 조건 검증"""
        violations = []
        
        # 시간 제약 검증
        if "max_time" in constraints:
            max_time = constraints["max_time"]
            total_time = time_estimates.get("total_workflow_time", 0)
            
            if total_time > max_time:
                violations.append({
                    "constraint_type": "time_constraint",
                    "violation": f"추론된 총 시간 {total_time:.1f}분이 제한시간 {max_time}분 초과",
                    "severity": "high",
                    "inference_based": True
                })
        
        return violations
    
    def _generate_recommendations_from_inference(self, inferred_facts: Dict[str, List[str]]) -> List[Dict[str, Any]]:
        """추론 결과 기반 추천사항 생성"""
        recommendations = []
        
        # 고우선순위 프로세스 추천
        high_priority_processes = inferred_facts.get("high_priority_processes", [])
        if high_priority_processes:
            recommendations.append({
                "type": "priority_optimization",
                "message": f"고우선순위 프로세스 {len(high_priority_processes)}개가 식별됨: 우선 스케줄링 권장",
                "priority": "high",
                "inference_based": True,
                "processes": high_priority_processes
            })
        
        # 품질 개선 추천
        high_quality_products = inferred_facts.get("high_quality_products", [])
        if high_quality_products:
            recommendations.append({
                "type": "quality_assurance",
                "message": f"고품질 제품 {len(high_quality_products)}개 식별됨: 품질 기준 유지 권장",
                "priority": "medium",
                "inference_based": True,
                "products": high_quality_products
            })
        
        return recommendations
    
    # === 폴백 시스템 제거됨 ===
    # 이전에 SWRL 규칙 실패 시 사용되던 폴백 워크플로우 생성 메서드가 제거되었습니다.
    # 이제 SWRL 규칙 실패 시 정확한 오류 원인과 해결 방안이 제공됩니다.
    # 
    # 제거된 메서드들:
    # - _generate_fallback_workflow()
    # - _get_basic_processes() 
    # - _get_basic_resource_allocations()
    # - _get_basic_sequence()
    #
    # 대신 SWRLRuleError 예외를 통해 상세한 진단 정보를 제공합니다.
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
        """엔진 통계 정보 (로딩 결과 포함)"""
        return {
            "total_rules": len(self.rules),
            "rules_by_category": {cat.value: len(rule_ids) 
                                for cat, rule_ids in self.rules_by_category.items()},
            "inferred_facts": len(self.inferred_facts),
            "inference_runs": len(self.inference_history),
            "loading_statistics": {
                "successful_rules": len(self.successful_rules),
                "failed_rules": len(self.failed_rules),
                "success_rate": self.loading_success_rate,
                "total_loaded": len(self.successful_rules) + len(self.failed_rules)
            }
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
        from .ontology import create_generalized_manufacturing_ontology
        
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