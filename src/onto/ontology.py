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
from typing import Dict, List, Set, Optional, Any, Union
import tempfile
import os
from datetime import datetime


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