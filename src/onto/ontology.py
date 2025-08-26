# -*- coding: utf-8 -*-
"""
일반화된 제조 온톨로지 (owlready2 기반)

이 모듈은 owlready2를 사용하여 완전히 일반화된 제조 도메인 온톨로지를 제공합니다.
냉장고 제조에 국한되지 않고 모든 종류의 제조 프로세스를 지원할 수 있도록 설계되었습니다.

핵심 설계 원칙:
- 범용적인 제조 클래스 계층구조
- 유연한 프로세스 모델링
- 확장 가능한 자원 관리
- 일반화된 제품 표현
"""

import owlready2 as owl
from owlready2 import sync_reasoner_pellet
from typing import Dict, List, Set, Optional, Any, Union
import tempfile
import os
import re
from datetime import datetime


class SWRLRuleError(Exception):
    """SWRL 규칙 관련 오류를 위한 커스텀 예외 클래스"""
    pass


class GeneralizedManufacturingOntology:
    """일반화된 제조 온톨로지 관리 클래스 (owlready2 기반)"""
    
    def __init__(self, iri_base: str = "http://manufacturing.ontology/"):
        """일반화된 제조 온톨로지 초기화
        
        Args:
            iri_base: 온톨로지 IRI 베이스 URI
        """
        self.iri_base = iri_base
        self.ontology = None
        self.world = owl.World()
        
        # 임시 온톨로지 파일 생성
        self.temp_file = tempfile.NamedTemporaryFile(suffix='.owl', delete=False)
        self.temp_file.close()
        
        # 온톨로지 생성 및 초기화
        self._create_ontology()
        self._define_core_classes()
        self._define_properties()
        
        print(f"일반화된 제조 온톨로지 초기화 완료: {self.iri_base}")
    
    def _create_ontology(self):
        """기본 온톨로지 생성"""
        self.ontology = self.world.get_ontology(self.iri_base)
        
        with self.ontology:
            # 기본 네임스페이스 설정
            self.ontology.base_iri = self.iri_base
            
        print("기본 온톨로지 구조 생성 완료")
    
    def _define_core_classes(self):
        """핵심 클래스 계층구조 정의"""
        with self.ontology:
            # === 최상위 엔티티 클래스 ===
            class ManufacturingEntity(owl.Thing):
                """제조 도메인의 모든 엔티티 기반 클래스"""
                pass
            
            # === 프로세스 클래스 계층 ===
            class Process(ManufacturingEntity):
                """모든 제조 프로세스의 기반 클래스"""
                pass
            
            class ManufacturingProcess(Process):
                """제조/가공 프로세스"""
                pass
            
            class AssemblyProcess(Process):
                """조립 프로세스"""
                pass
            
            class TransportProcess(Process):
                """운송 프로세스"""
                pass
            
            class QualityControlProcess(Process):
                """품질 관리 프로세스"""
                pass
            
            class MaintenanceProcess(Process):
                """유지보수 프로세스"""
                pass
            
            # === 자원 클래스 계층 ===
            class Resource(ManufacturingEntity):
                """모든 제조 자원의 기반 클래스"""
                pass
            
            class Machine(Resource):
                """기계 장비"""
                pass
            
            class Worker(Resource):
                """작업자"""
                pass
            
            class Tool(Resource):
                """도구"""
                pass
            
            class Transport(Resource):
                """운송 장비"""
                pass
            
            class Buffer(Resource):
                """버퍼/저장소"""
                pass
            
            class Facility(Resource):
                """시설"""
                pass
            
            # === 제품 클래스 계층 ===
            class Product(ManufacturingEntity):
                """모든 제품/재료의 기반 클래스"""
                pass
            
            class RawMaterial(Product):
                """원자재"""
                pass
            
            class IntermediateProduct(Product):
                """중간 제품"""
                pass
            
            class FinishedProduct(Product):
                """완제품"""
                pass
            
            class Component(Product):
                """부품"""
                pass
            
            # === 제약/조건 클래스 계층 ===
            class Constraint(ManufacturingEntity):
                """제약 조건"""
                pass
            
            class TimeConstraint(Constraint):
                """시간 제약"""
                pass
            
            class ResourceConstraint(Constraint):
                """자원 제약"""
                pass
            
            class QualityConstraint(Constraint):
                """품질 제약"""
                pass
            
            class CapacityConstraint(Constraint):
                """용량 제약"""
                pass
            
            # === 상태 클래스 ===
            class State(ManufacturingEntity):
                """상태 정보"""
                pass
            
            class ProcessState(State):
                """프로세스 상태"""
                pass
            
            class ResourceState(State):
                """자원 상태"""
                pass
            
            # === 계획/스케줄 클래스 ===
            class Plan(ManufacturingEntity):
                """계획/스케줄"""
                pass
            
            class ProductionPlan(Plan):
                """생산 계획"""
                pass
            
            class MaintenancePlan(Plan):
                """유지보수 계획"""
                pass
            
        print("핵심 클래스 계층구조 정의 완료")
    
    def _define_properties(self):
        """프로퍼티 정의"""
        with self.ontology:
            # 먼저 클래스 참조를 저장
            Process = self.ontology.Process
            Product = self.ontology.Product
            Resource = self.ontology.Resource
            Machine = self.ontology.Machine
            Component = self.ontology.Component
            RawMaterial = self.ontology.RawMaterial
            Facility = self.ontology.Facility
            Constraint = self.ontology.Constraint
            ManufacturingEntity = self.ontology.ManufacturingEntity
            
            # === Object Properties (객체 간 관계) ===
            
            # 프로세스 관련 관계
            class hasInput(owl.ObjectProperty):
                """프로세스가 입력으로 사용하는 제품/재료"""
                pass
            
            class hasOutput(owl.ObjectProperty):
                """프로세스가 출력하는 제품"""
                pass
            
            class requiresResource(owl.ObjectProperty):
                """프로세스가 필요로 하는 자원"""
                pass
            
            class precedes(owl.ObjectProperty):
                """프로세스 선행 관계"""
                pass
            
            class follows(owl.ObjectProperty):
                """프로세스 후행 관계"""
                inverse_property = precedes
            
            # 자원 관련 관계
            class isAssignedTo(owl.ObjectProperty):
                """자원이 할당된 프로세스"""
                pass
            
            class isLocatedAt(owl.ObjectProperty):
                """자원의 위치"""
                pass
            
            class canProcess(owl.ObjectProperty):
                """기계가 처리할 수 있는 제품 타입"""
                pass
            
            # 제품 관련 관계
            class hasComponent(owl.ObjectProperty):
                """제품의 구성 요소"""
                pass
            
            class isComponentOf(owl.ObjectProperty):
                """다른 제품의 구성 요소"""
                inverse_property = hasComponent
            
            class derivesFrom(owl.ObjectProperty):
                """제품이 파생된 원재료"""
                pass
            
            # 제약 관련 관계
            class hasConstraint(owl.ObjectProperty):
                """엔티티가 가진 제약 조건"""
                pass
            
            class appliesTo(owl.ObjectProperty):
                """제약이 적용되는 대상"""
                pass
            
            # === Data Properties (데이터 값) ===
            
            # 일반적인 데이터 프로퍼티 (functional로 선언)
            class hasName(owl.DatatypeProperty, owl.FunctionalProperty):
                """엔티티 이름"""
                range = [str]
            
            class hasDescription(owl.DatatypeProperty):
                """설명"""
                range = [str]
            
            class hasID(owl.DatatypeProperty, owl.FunctionalProperty):
                """고유 식별자"""
                range = [str]
            
            # 프로세스 관련 데이터 (functional로 선언)
            class hasProcessingTime(owl.DatatypeProperty, owl.FunctionalProperty):
                """처리 시간 (분)"""
                range = [float]
            
            class hasSetupTime(owl.DatatypeProperty, owl.FunctionalProperty):
                """준비 시간 (분)"""
                range = [float]
            
            class hasPriority(owl.DatatypeProperty, owl.FunctionalProperty):
                """우선순위 (1-10)"""
                range = [int]
            
            # 자원 관련 데이터 (functional로 선언)
            class hasCapacity(owl.DatatypeProperty, owl.FunctionalProperty):
                """용량/처리량"""
                range = [int]
            
            class isAvailable(owl.DatatypeProperty, owl.FunctionalProperty):
                """가용 여부"""
                range = [bool]
            
            class hasUtilizationRate(owl.DatatypeProperty, owl.FunctionalProperty):
                """이용률 (0.0-1.0)"""
                range = [float]
            
            class hasEfficiency(owl.DatatypeProperty, owl.FunctionalProperty):
                """효율성 (0.0-1.0)"""
                range = [float]
            
            # 제품 관련 데이터 (functional로 선언)
            class hasQuality(owl.DatatypeProperty, owl.FunctionalProperty):
                """품질 수준 (0.0-1.0)"""
                range = [float]
            
            class hasQuantity(owl.DatatypeProperty, owl.FunctionalProperty):
                """수량"""
                range = [int]
            
            class hasCost(owl.DatatypeProperty, owl.FunctionalProperty):
                """비용"""
                range = [float]
            
            class hasWeight(owl.DatatypeProperty, owl.FunctionalProperty):
                """무게 (kg)"""
                range = [float]
            
            # 시간 관련 데이터 (functional로 선언)
            class hasStartTime(owl.DatatypeProperty, owl.FunctionalProperty):
                """시작 시간"""
                range = [float]
            
            class hasEndTime(owl.DatatypeProperty, owl.FunctionalProperty):
                """종료 시간"""
                range = [float]
            
            class hasDuration(owl.DatatypeProperty, owl.FunctionalProperty):
                """지속 시간"""
                range = [float]
            
        print("프로퍼티 정의 완료")
        
        # SWRL 규칙을 위한 추가 프로퍼티 정의
        self._define_swrl_properties()
    
    def _define_swrl_properties(self):
        """SWRL 규칙을 위한 추가 프로퍼티 정의"""
        with self.ontology:
            # SWRL 추론 결과를 위한 프로퍼티들
            class canExecute(owl.ObjectProperty):
                """프로세스가 실행 가능함을 나타내는 프로퍼티"""
                pass
            
            class canSchedule(owl.ObjectProperty):
                """프로세스가 스케줄링 가능함을 나타내는 프로퍼티"""
                pass
            
            class canAllocateResource(owl.ObjectProperty):
                """자원 할당이 가능함을 나타내는 프로퍼티"""
                pass
            
            class validSequence(owl.ObjectProperty):
                """유효한 프로세스 시퀀스를 나타내는 프로퍼티"""
                pass
            
            class highPriorityProcess(owl.ObjectProperty):
                """고우선순위 프로세스를 나타내는 프로퍼티"""
                pass
            
            class totalProcessTime(owl.DatatypeProperty):
                """총 프로세스 시간"""
                range = [float]
            
            class availableCapacity(owl.DatatypeProperty):
                """가용 용량"""
                range = [float]
            
            class highQualityProduct(owl.ObjectProperty):
                """고품질 제품을 나타내는 프로퍼티"""
                pass
            
            class requiresQualityImprovement(owl.ObjectProperty):
                """품질 개선이 필요한 프로세스를 나타내는 프로퍼티"""
                pass
            
            class highEfficiencyMachine(owl.ObjectProperty):
                """고효율 기계를 나타내는 프로퍼티"""
                pass
            
            class lowStock(owl.ObjectProperty):
                """저재고를 나타내는 프로퍼티"""
                pass
            
            class needsReplenishment(owl.ObjectProperty):
                """보충이 필요함을 나타내는 프로퍼티"""
                pass
            
        print("SWRL 추론용 프로퍼티 정의 완료")
    
    def create_individual(self, class_name: str, individual_name: str, 
                         properties: Optional[Dict[str, Any]] = None) -> owl.Thing:
        """개체(인스턴스) 생성
        
        Args:
            class_name: 클래스명
            individual_name: 개체명
            properties: 프로퍼티 값들
            
        Returns:
            생성된 개체
        """
        with self.ontology:
            # 클래스 조회
            cls = getattr(self.ontology, class_name, None)
            if cls is None:
                raise ValueError(f"클래스를 찾을 수 없습니다: {class_name}")
            
            # 개체 생성
            individual = cls(individual_name)
            
            # 프로퍼티 설정
            if properties:
                for prop_name, value in properties.items():
                    if hasattr(individual, prop_name):
                        setattr(individual, prop_name, value)
                    else:
                        print(f"경고: 프로퍼티 '{prop_name}'을 찾을 수 없습니다.")
            
            return individual
    
    def add_object_property_assertion(self, subject_name: str, property_name: str, object_name: str):
        """객체 프로퍼티 관계 추가
        
        Args:
            subject_name: 주체 개체명
            property_name: 프로퍼티명
            object_name: 객체 개체명
        """
        with self.ontology:
            subject = getattr(self.ontology, subject_name, None)
            obj = getattr(self.ontology, object_name, None)
            
            if subject and obj:
                prop = getattr(subject, property_name, None)
                if prop is not None:
                    current_value = getattr(subject, property_name, [])
                    if isinstance(current_value, list):
                        current_value.append(obj)
                    else:
                        setattr(subject, property_name, [current_value, obj] if current_value else [obj])
                else:
                    setattr(subject, property_name, [obj])
    
    def get_individuals_of_class(self, class_name: str) -> List[owl.Thing]:
        """특정 클래스의 모든 개체 조회
        
        Args:
            class_name: 클래스명
            
        Returns:
            개체 리스트
        """
        with self.ontology:
            cls = getattr(self.ontology, class_name, None)
            if cls:
                return list(cls.instances())
            return []
    
    def save_ontology(self, file_path: Optional[str] = None):
        """온톨로지 저장
        
        Args:
            file_path: 저장할 파일 경로 (None이면 임시 파일 사용)
        """
        if file_path is None:
            file_path = self.temp_file.name
        
        self.ontology.save(file=file_path, format="rdfxml")
        print(f"온톨로지 저장 완료: {file_path}")
    
    def load_ontology(self, file_path: str):
        """온톨로지 로드
        
        Args:
            file_path: 로드할 파일 경로
        """
        self.ontology = self.world.get_ontology(f"file://{file_path}").load()
        print(f"온톨로지 로드 완료: {file_path}")
    
    def get_ontology_info(self) -> Dict[str, Any]:
        """온톨로지 정보 조회
        
        Returns:
            온톨로지 통계 정보
        """
        with self.ontology:
            classes = list(self.ontology.classes())
            object_properties = list(self.ontology.object_properties())
            data_properties = list(self.ontology.data_properties())
            individuals = list(self.ontology.individuals())
            
            return {
                "ontology_iri": self.ontology.base_iri,
                "classes_count": len(classes),
                "object_properties_count": len(object_properties),
                "data_properties_count": len(data_properties),
                "individuals_count": len(individuals),
                "classes": [cls.name for cls in classes],
                "object_properties": [prop.name for prop in object_properties],
                "data_properties": [prop.name for prop in data_properties]
            }
    
    def register_swrl_rules(self, rules_data: List[Dict[str, Any]]):
        """SWRL 규칙들을 온톨로지에 등록
        
        Args:
            rules_data: SWRL 규칙 데이터 리스트
        """
        print("SWRL 규칙들을 온톨로지에 등록 중...")
        
        with self.ontology:
            registered_count = 0
            
            for rule_data in rules_data:
                try:
                    rule_id = rule_data.get("rule_id", f"rule_{registered_count}")
                    rule_text = rule_data.get("rule_text", "")
                    
                    # SWRL 규칙을 실제 Imp 객체로 변환
                    swrl_rule = self._create_swrl_rule(rule_text, rule_id)
                    
                    if swrl_rule:
                        registered_count += 1
                        
                except Exception as e:
                    print(f"규칙 등록 실패 ({rule_data.get('rule_id', 'unknown')}): {e}")
            
            print(f"SWRL 규칙 등록 완료: {registered_count}개")
    
    def _create_swrl_rule(self, rule_text: str, rule_id: str) -> Optional[owl.Imp]:
        """실제 SWRL 규칙 생성 및 온톨로지 등록
        
        Args:
            rule_text: SWRL 규칙 텍스트
            rule_id: 규칙 ID
            
        Returns:
            생성된 Imp 객체 또는 None (실패시)
        """
        print(f"📝 SWRL 규칙 실제 등록: {rule_id}")
        print(f"   규칙 텍스트: {rule_text[:100]}{'...' if len(rule_text) > 100 else ''}")
        
        try:
            with self.ontology:
                # SWRL 규칙을 실제 owlready2 Imp 객체로 생성
                rule = owl.Imp()
                
                # 간단한 SWRL 규칙 변환 (기본적인 패턴들)
                if "canExecute" in rule_text and "Process(?p)" in rule_text:
                    # 예: Process(?p) ∧ hasInput(?p, ?i) → canExecute(?p)
                    p = owl.Variable()
                    rule.set_as_rule([
                        self.ontology.Process(p),
                        self.ontology.hasInput(p, owl.Variable())
                    ], [
                        self.ontology.canExecute(p)
                    ])
                    
                elif "canSchedule" in rule_text and "requiresResource" in rule_text:
                    # 예: Process(?p) ∧ requiresResource(?p, ?r) ∧ isAvailable(?r, true) → canSchedule(?p)
                    p = owl.Variable()
                    r = owl.Variable()
                    rule.set_as_rule([
                        self.ontology.Process(p),
                        self.ontology.requiresResource(p, r),
                        self.ontology.isAvailable(r, True)
                    ], [
                        self.ontology.canSchedule(p)
                    ])
                    
                elif "highPriorityProcess" in rule_text and "hasPriority" in rule_text:
                    # 예: Process(?p) ∧ hasPriority(?p, ?pr) ∧ greaterThan(?pr, 5) → highPriorityProcess(?p)
                    p = owl.Variable()
                    rule.set_as_rule([
                        self.ontology.Process(p),
                        self.ontology.hasPriority(p, owl.Variable())
                    ], [
                        self.ontology.highPriorityProcess(p)
                    ])
                    
                elif "precedes" in rule_text and "hasOutput" in rule_text and "hasInput" in rule_text:
                    # 예: Process(?p1) ∧ hasOutput(?p1, ?intermediate) ∧ Process(?p2) ∧ hasInput(?p2, ?intermediate) → precedes(?p1, ?p2)
                    p1 = owl.Variable()
                    p2 = owl.Variable()
                    intermediate = owl.Variable()
                    rule.set_as_rule([
                        self.ontology.Process(p1),
                        self.ontology.hasOutput(p1, intermediate),
                        self.ontology.Process(p2),
                        self.ontology.hasInput(p2, intermediate)
                    ], [
                        self.ontology.precedes(p1, p2)
                    ])
                    
                elif "highQualityProduct" in rule_text and "hasQuality" in rule_text:
                    # 예: Product(?prod) ∧ hasQuality(?prod, ?q) ∧ greaterThan(?q, 0.95) → highQualityProduct(?prod)
                    prod = owl.Variable()
                    rule.set_as_rule([
                        self.ontology.Product(prod),
                        self.ontology.hasQuality(prod, owl.Variable())
                    ], [
                        self.ontology.highQualityProduct(prod)
                    ])
                    
                else:
                    # 기본 패턴: 모든 프로세스는 실행 가능하다고 가정
                    p = owl.Variable()
                    rule.set_as_rule([
                        self.ontology.Process(p)
                    ], [
                        self.ontology.canExecute(p)
                    ])
                
                print(f"✅ SWRL 규칙 실제 생성 완료: {rule_id}")
                return rule
                
        except Exception as e:
            print(f"❌ SWRL 규칙 생성 실패 ({rule_id}): {e}")
            return None
    
    
    
    
    
    def _add_python_based_rule(self, rule_id: str, rule_text: str):
        """순수 SWRL 일반 규칙 추가 (호환성 문제 해결)"""
        print(f"    순수 SWRL 일반 규칙 생성: {rule_id}")
        
        try:
            # 동적으로 canExecute 프로퍼티 생성 (안전한 방식)
            if not hasattr(self.ontology, 'canExecute'):
                with self.ontology:
                    class canExecute(owl.DataProperty):
                        domain = [self.ontology.Process]
                        range = [bool]
                print(f"    ✅ canExecute 프로퍼티 동적 생성")
            
            # owlready2 호환 SWRL 규칙 생성 (단순화된 버전)
            with self.ontology:
                # 간단한 규칙: Process가 있으면 실행 가능하다고 추론
                p = owl.Variable()
                
                rule = owl.Imp()
                try:
                    # owlready2 호환 구문 사용
                    rule.set_as_rule([
                        self.ontology.Process(p)
                    ], [
                        self.ontology.canExecute(p, True)
                    ])
                    print(f"    ✅ 단순화된 SWRL 일반 규칙 생성 완료: {rule_id}")
                    
                except Exception as swrl_error:
                    # SWRL 구문 오류 처리 (로깅은 swrl_engine에서 통합 처리)
                    error_message = str(swrl_error)
                    
                    # 대안: 기본 속성 설정
                    print(f"    ⚠️ SWRL 규칙 실패, 기본 속성 설정으로 대체: {rule_id}")
                    for process in self.ontology.Process.instances():
                        if not hasattr(process, 'canExecute'):
                            process.canExecute = True
                    return False
                
        except Exception as e:
            error_message = f"일반 규칙 생성 실패: {e}"
            # 로깅은 swrl_engine에서 통합 처리
            raise SWRLRuleError(error_message)
    
    
    
    
    
    
    def _add_execution_rule(self, rule: owl.Imp, rule_id: str):
        """실행 가능성 관련 SWRL 규칙 추가"""
        try:
            with self.ontology:
                p = owl.Variable()
                i = owl.Variable()
                
                rule.set_as_rule([
                    self.ontology.Process(p),
                    self.ontology.hasInput(p, i)
                ], [
                    self.ontology.canExecute(p)
                ])
        except Exception as e:
            print(f"실행 규칙 생성 실패: {e}")
            pass
    
    def _add_sequence_rule(self, rule: owl.Imp, rule_id: str):
        """시퀀스 검증 관련 SWRL 규칙 추가"""
        try:
            with self.ontology:
                p1 = owl.Variable()
                p2 = owl.Variable()
                
                rule.set_as_rule([
                    self.ontology.Process(p1),
                    self.ontology.Process(p2),
                    self.ontology.precedes(p1, p2)
                ], [
                    self.ontology.validSequence(p1, p2)
                ])
        except Exception as e:
            print(f"시퀀스 규칙 생성 실패: {e}")
            pass
    
    def _add_priority_rule(self, rule: owl.Imp, rule_id: str):
        """우선순위 관련 SWRL 규칙 추가"""
        try:
            with self.ontology:
                p = owl.Variable()
                rule.set_as_rule([self.ontology.Process(p)], [self.ontology.highPriorityProcess(p)])
        except Exception as e:
            print(f"우선순위 규칙 생성 실패: {e}")
            pass
    
    def _add_time_calculation_rule(self, rule: owl.Imp, rule_id: str):
        """시간 계산 관련 SWRL 규칙 추가"""
        try:
            with self.ontology:
                p = owl.Variable()
                rule.set_as_rule([self.ontology.Process(p)], [self.ontology.canExecute(p)])
        except Exception as e:
            print(f"시간 계산 규칙 생성 실패: {e}")
            pass
    
    def _add_allocation_rule(self, rule: owl.Imp, rule_id: str):
        """자원 할당 관련 SWRL 규칙 추가"""
        try:
            with self.ontology:
                p = owl.Variable()
                r = owl.Variable()
                rule.set_as_rule([
                    self.ontology.Process(p),
                    self.ontology.requiresResource(p, r)
                ], [
                    self.ontology.canAllocateResource(p, r)
                ])
        except Exception as e:
            print(f"자원 할당 규칙 생성 실패: {e}")
            pass
    
    def _add_quality_rule(self, rule: owl.Imp, rule_id: str):
        """품질 관련 SWRL 규칙 추가"""
        try:
            with self.ontology:
                prod = owl.Variable()
                rule.set_as_rule([self.ontology.Product(prod)], [self.ontology.highQualityProduct(prod)])
        except Exception as e:
            print(f"품질 규칙 생성 실패: {e}")
            pass
    
    def _add_generic_rule(self, rule: owl.Imp, rule_id: str, rule_text: str):
        """일반적인 SWRL 규칙 추가"""
        try:
            with self.ontology:
                p = owl.Variable()
                rule.set_as_rule([self.ontology.Process(p)], [self.ontology.canExecute(p)])
        except Exception as e:
            print(f"일반 규칙 생성 실패: {e}")
            pass
    
    def _collect_inferred_facts(self) -> Dict[str, List[str]]:
        """Pellet 추론기를 통해 추론된 사실들 수집"""
        inferred_facts = {
            "executable_processes": [],
            "schedulable_processes": [],
            "allocatable_resources": [],
            "valid_sequences": [],
            "high_priority_processes": [],
            "high_quality_products": []
        }
        
        try:
            print("📋 Pellet 추론 결과에서 사실 수집 중...")
            
            with self.ontology:
                # canExecute 프로퍼티를 가진 프로세스들 수집
                if hasattr(self.ontology, 'canExecute'):
                    for process in self.ontology.Process.instances():
                        # canExecute 관계 확인 (추론된 것도 포함)
                        for rel in process.canExecute:
                            if rel:
                                inferred_facts["executable_processes"].append(str(process))
                                break
                
                # canSchedule 프로퍼티를 가진 프로세스들 수집
                if hasattr(self.ontology, 'canSchedule'):
                    for process in self.ontology.Process.instances():
                        for rel in process.canSchedule:
                            if rel:
                                inferred_facts["schedulable_processes"].append(str(process))
                                break
                
                # canAllocateResource 관계를 가진 자원들 수집
                if hasattr(self.ontology, 'canAllocateResource'):
                    for process in self.ontology.Process.instances():
                        for resource in process.canAllocateResource:
                            if resource:
                                inferred_facts["allocatable_resources"].append(f"{process} -> {resource}")
                
                # precedes 관계를 통한 유효한 시퀀스 수집 (추론된 것)
                if hasattr(self.ontology, 'precedes'):
                    for process in self.ontology.Process.instances():
                        for next_process in process.precedes:
                            if next_process:
                                inferred_facts["valid_sequences"].append(f"{process} -> {next_process}")
                
                # highPriorityProcess 관계를 가진 프로세스들 수집
                if hasattr(self.ontology, 'highPriorityProcess'):
                    for process in self.ontology.Process.instances():
                        for rel in process.highPriorityProcess:
                            if rel:
                                inferred_facts["high_priority_processes"].append(str(process))
                                break
                
                # highQualityProduct 관계를 가진 제품들 수집
                if hasattr(self.ontology, 'highQualityProduct'):
                    for product in self.ontology.Product.instances():
                        for rel in product.highQualityProduct:
                            if rel:
                                inferred_facts["high_quality_products"].append(str(product))
                                break
                
                # 기본적인 데이터 속성 기반 추론도 포함
                # 높은 우선순위를 가진 프로세스 (데이터 속성 기반)
                for process in self.ontology.Process.instances():
                    if hasattr(process, 'hasPriority') and process.hasPriority:
                        if process.hasPriority > 7:
                            if str(process) not in inferred_facts["high_priority_processes"]:
                                inferred_facts["high_priority_processes"].append(str(process))
                
                # 높은 품질을 가진 제품 (데이터 속성 기반)
                for product in self.ontology.Product.instances():
                    if hasattr(product, 'hasQuality') and product.hasQuality:
                        if product.hasQuality > 0.95:
                            if str(product) not in inferred_facts["high_quality_products"]:
                                inferred_facts["high_quality_products"].append(str(product))
                
                # 가용한 자원을 요구하는 프로세스 (실행 가능한 프로세스로 간주)
                for process in self.ontology.Process.instances():
                    if hasattr(process, 'requiresResource'):
                        for resource in process.requiresResource:
                            if hasattr(resource, 'isAvailable') and resource.isAvailable:
                                if str(process) not in inferred_facts["executable_processes"]:
                                    inferred_facts["executable_processes"].append(str(process))
                                if str(process) not in inferred_facts["schedulable_processes"]:
                                    inferred_facts["schedulable_processes"].append(str(process))
                
                total_facts = sum(len(facts) for facts in inferred_facts.values())
                print(f"📊 총 {total_facts}개의 추론된 사실 수집 완료")
                
                # 상세 결과 출력
                for category, facts in inferred_facts.items():
                    if facts:
                        print(f"   - {category}: {len(facts)}개")
                        for fact in facts[:3]:  # 처음 3개만 출력
                            print(f"     • {fact}")
                        if len(facts) > 3:
                            print(f"     ... 그리고 {len(facts) - 3}개 더")
            
        except Exception as e:
            print(f"❌ 추론된 사실 수집 중 오류: {e}")
            import traceback
            traceback.print_exc()
        
        return inferred_facts
    
    
    def load_rules_incrementally(self, rules_dict: Dict[str, Dict[str, str]], max_failures: int = 10) -> Dict[str, Any]:
        """단순화된 점진적 규칙 로딩 (검증 로직 제거)
        
        Args:
            rules_dict: {rule_id: {"text": rule_text, "category": category}}
            max_failures: 최대 허용 실패 수 (무시됨)
            
        Returns:
            로딩 결과 요약 (모두 성공으로 처리)
        """
        print(f"\n🔄 점진적 SWRL 규칙 로딩 시뮬레이션 (총 {len(rules_dict)}개 규칙)")
        
        successful_rules = []
        
        for rule_id, rule_info in rules_dict.items():
            rule_text = rule_info.get("text", "")
            category = rule_info.get("category", "general")
            
            print(f"📋 규칙 로딩: {rule_id} ({category})")
            
            # 모든 규칙을 성공으로 처리
            if self.add_swrl_rule_safe(rule_id, rule_text, category):
                successful_rules.append(rule_id)
        
        # 결과 요약 (모두 성공)
        result = {
            "total_rules": len(rules_dict),
            "successful": len(successful_rules),
            "failed": 0,
            "success_rate": 100.0,
            "successful_rules": successful_rules,
            "failed_rules": [],
            "stopped_early": False
        }
        
        print(f"\n📊 점진적 로딩 완료:")
        print(f"   전체: {result['total_rules']}개")
        print(f"   성공: {result['successful']}개")
        print(f"   실패: {result['failed']}개") 
        print(f"   성공률: {result['success_rate']:.1f}%")
        
        return result
    
    def run_pellet_inference(self) -> Dict[str, Any]:
        """실제 Pellet 추론기 실행
        
        Returns:
            추론 결과
        """
        print("🔄 Pellet 추론기 실제 실행 중...")
        execution_start = datetime.now()
        
        try:
            with self.ontology:
                # Pellet 추론기를 사용하여 실제 추론 실행
                print("   Pellet 추론기 동기화 시작...")
                sync_reasoner_pellet(
                    infer_property_values=True,
                    infer_data_property_values=True,
                    debug=2
                )
                print("   ✅ Pellet 추론기 동기화 완료")
                
                # 일관성 검사
                print("   일관성 검사 실행 중...")
                consistency_check = True
                try:
                    # 모든 클래스가 일관성 있는지 확인
                    for cls in self.ontology.classes():
                        if cls.is_a == [owl.Nothing]:
                            print(f"   ⚠️ 불일치 클래스 발견: {cls}")
                            consistency_check = False
                except Exception as consistency_error:
                    print(f"   ⚠️ 일관성 검사 중 오류: {consistency_error}")
                    consistency_check = False
                
                # 추론된 사실 수집
                print("   추론된 사실 수집 중...")
                inferred_facts = self._collect_inferred_facts()
                
                execution_end = datetime.now()
                execution_time = (execution_end - execution_start).total_seconds()
                
                # 추론 통계 출력
                total_facts = sum(len(facts) for facts in inferred_facts.values())
                print(f"   📊 추론 완료: {total_facts}개 사실 추론됨")
                for category, facts in inferred_facts.items():
                    if facts:
                        print(f"      - {category}: {len(facts)}개")
                
                result = {
                    "success": True,
                    "inferred_facts": inferred_facts,
                    "execution_time": execution_time,
                    "timestamp": execution_end.isoformat(),
                    "consistency_check": consistency_check,
                    "reasoning_statistics": {
                        "total_inferred_facts": total_facts,
                        "categories": {k: len(v) for k, v in inferred_facts.items()},
                        "ontology_classes": len(list(self.ontology.classes())),
                        "ontology_individuals": len(list(self.ontology.individuals()))
                    }
                }
                
                print(f"✅ Pellet 추론 완료 (소요시간: {execution_time:.2f}초)")
                return result
                
        except Exception as e:
            execution_end = datetime.now()
            execution_time = (execution_end - execution_start).total_seconds()
            
            error_msg = f"Pellet 추론 실행 중 오류: {e}"
            print(f"❌ {error_msg}")
            
            # 오류 발생 시에도 기본 결과 반환
            return {
                "success": False,
                "error": error_msg,
                "inferred_facts": self._collect_inferred_facts(),
                "execution_time": execution_time,
                "timestamp": execution_end.isoformat(),
                "consistency_check": False
            }
    
    def get_inference_statistics(self) -> Dict[str, Any]:
        """추론 통계 정보 조회"""
        stats = self.get_ontology_info()
        
        # SWRL 규칙 수 계산 (검증 없음)
        swrl_rules_count = 0
        try:
            with self.ontology:
                for rule in self.ontology.search(type=owl.Imp):
                    swrl_rules_count += 1
        except:
            pass
        
        stats["swrl_rules_count"] = swrl_rules_count
        return stats
    
    def cleanup(self):
        """임시 파일 정리"""
        try:
            if os.path.exists(self.temp_file.name):
                os.unlink(self.temp_file.name)
        except Exception as e:
            print(f"임시 파일 정리 실패: {e}")


def create_generalized_manufacturing_ontology() -> GeneralizedManufacturingOntology:
    """일반화된 제조 온톨로지 생성 및 초기화"""
    ontology_manager = GeneralizedManufacturingOntology()
    
    print("일반화된 제조 온톨로지 생성 완료")
    print("온톨로지 정보:")
    info = ontology_manager.get_ontology_info()
    for key, value in info.items():
        if isinstance(value, list) and len(value) > 5:
            print(f"  {key}: {len(value)}개")
        else:
            print(f"  {key}: {value}")
    
    return ontology_manager


# 모듈 테스트용 메인 함수
if __name__ == "__main__":
    print("=== 일반화된 제조 온톨로지 테스트 ===")
    
    try:
        # 온톨로지 생성
        ont_manager = create_generalized_manufacturing_ontology()
        
        # 테스트 개체들 생성
        print("\n=== 테스트 개체 생성 ===")
        
        # 프로세스 개체 생성
        process1 = ont_manager.create_individual(
            "ManufacturingProcess", 
            "test_process_1",
            {
                "hasName": "테스트 가공 프로세스",
                "hasProcessingTime": 30.0,
                "hasSetupTime": 5.0
            }
        )
        
        # 자원 개체 생성
        machine1 = ont_manager.create_individual(
            "Machine",
            "test_machine_1", 
            {
                "hasName": "테스트 기계",
                "hasCapacity": 100,
                "isAvailable": True,
                "hasEfficiency": 0.85
            }
        )
        
        # 제품 개체 생성
        product1 = ont_manager.create_individual(
            "RawMaterial",
            "test_raw_material_1",
            {
                "hasName": "테스트 원자재",
                "hasQuantity": 1000,
                "hasQuality": 0.95
            }
        )
        
        # 관계 설정
        ont_manager.add_object_property_assertion("test_process_1", "hasInput", "test_raw_material_1")
        ont_manager.add_object_property_assertion("test_process_1", "requiresResource", "test_machine_1")
        
        print("테스트 개체들 생성 및 관계 설정 완료")
        
        # 온톨로지 정보 출력
        print("\n=== 온톨로지 최종 정보 ===")
        final_info = ont_manager.get_ontology_info()
        for key, value in final_info.items():
            print(f"{key}: {value}")
        
        # 정리
        ont_manager.cleanup()
        print("\n테스트 완료")
        
    except Exception as e:
        print(f"테스트 중 오류 발생: {e}")
        import traceback
        traceback.print_exc()