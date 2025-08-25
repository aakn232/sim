# -*- coding: utf-8 -*-
"""
제조 온톨로지 정의 및 관리 모듈

이 모듈은 제조 도메인의 온톨로지를 정의하고 관리하는 기능을 제공합니다.
OWL 기반의 클래스 계층구조, 프로퍼티, 개체 정의를 통해 제조 지식을 체계화합니다.

온톨로지 구성요소:
- Classes: Process, Resource, Product, Material 등의 클래스 계층구조
- ObjectProperties: hasInput, hasOutput, hasResource, precedes 등의 관계
- DataProperties: processingTime, capacity, quality 등의 데이터 프로퍼티
- Individuals: 구체적인 공정, 자원, 제품 인스턴스
"""

from typing import Dict, List, Set, Optional, Any, Union
from dataclasses import dataclass, field
from enum import Enum
import json
from datetime import datetime


class OntologyEntityType(Enum):
    """온톨로지 엔티티 타입"""
    CLASS = "Class"
    OBJECT_PROPERTY = "ObjectProperty"  
    DATA_PROPERTY = "DataProperty"
    INDIVIDUAL = "Individual"


@dataclass
class OntologyClass:
    """온톨로지 클래스 정의"""
    name: str
    parent_classes: List[str] = field(default_factory=list)
    description: str = ""
    properties: Set[str] = field(default_factory=set)
    
    def add_parent(self, parent_class: str):
        """상위 클래스 추가"""
        if parent_class not in self.parent_classes:
            self.parent_classes.append(parent_class)
    
    def add_property(self, property_name: str):
        """프로퍼티 추가"""
        self.properties.add(property_name)


@dataclass 
class OntologyProperty:
    """온톨로지 프로퍼티 정의"""
    name: str
    property_type: str  # "object" 또는 "data"
    domain: List[str] = field(default_factory=list)  # 정의역
    range: List[str] = field(default_factory=list)   # 치역
    description: str = ""
    functional: bool = False  # 함수형 프로퍼티 여부
    inverse_of: Optional[str] = None  # 역 프로퍼티
    
    def add_domain(self, domain_class: str):
        """정의역 클래스 추가"""
        if domain_class not in self.domain:
            self.domain.append(domain_class)
    
    def add_range(self, range_class: str):
        """치역 클래스 또는 데이터타입 추가"""
        if range_class not in self.range:
            self.range.append(range_class)


@dataclass
class OntologyIndividual:
    """온톨로지 개체(인스턴스) 정의"""
    name: str
    class_types: List[str] = field(default_factory=list)
    properties: Dict[str, Any] = field(default_factory=dict)
    relations: Dict[str, List[str]] = field(default_factory=dict)  # 관계 정보 추가
    description: str = ""
    
    def add_class_type(self, class_name: str):
        """클래스 타입 추가"""
        if class_name not in self.class_types:
            self.class_types.append(class_name)
    
    def set_property(self, property_name: str, value: Any):
        """프로퍼티 값 설정"""
        self.properties[property_name] = value
    
    def get_property(self, property_name: str, default=None):
        """프로퍼티 값 조회"""
        return self.properties.get(property_name, default)
    
    def add_relation(self, relation_name: str, target_object: str):
        """다른 객체와의 관계 추가"""
        if relation_name not in self.relations:
            self.relations[relation_name] = []
        if target_object not in self.relations[relation_name]:
            self.relations[relation_name].append(target_object)
    
    def get_relations(self, relation_name: str) -> List[str]:
        """특정 관계의 모든 대상 객체들 조회"""
        return self.relations.get(relation_name, [])


class ManufacturingOntology:
    """제조 온톨로지 관리 클래스"""
    
    def __init__(self):
        """제조 온톨로지 초기화"""
        self.classes: Dict[str, OntologyClass] = {}
        self.properties: Dict[str, OntologyProperty] = {}
        self.individuals: Dict[str, OntologyIndividual] = {}
        self.namespaces = {
            'mfg': 'http://example.org/manufacturing#',
            'owl': 'http://www.w3.org/2002/07/owl#',
            'rdfs': 'http://www.w3.org/2000/01/rdf-schema#'
        }
        
        # 기본 제조 온톨로지 구조 초기화
        self._initialize_core_ontology()
    
    def _initialize_core_ontology(self):
        """핵심 제조 온톨로지 구조 초기화"""
        print("제조 온톨로지 핵심 구조 초기화 중...")
        
        # === 핵심 클래스 정의 ===
        self._define_core_classes()
        
        # === 핵심 프로퍼티 정의 ===
        self._define_core_properties()
        
        print(f"클래스 {len(self.classes)}개, 프로퍼티 {len(self.properties)}개 정의 완료")
    
    def _define_core_classes(self):
        """핵심 클래스들 정의"""
        # 최상위 클래스들
        self.add_class("Thing", [], "모든 것의 최상위 클래스")
        
        # 제조 관련 최상위 클래스들
        self.add_class("ManufacturingEntity", ["Thing"], "제조 관련 모든 엔티티의 상위 클래스")
        
        # Process 계층구조
        self.add_class("Process", ["ManufacturingEntity"], "제조 공정")
        self.add_class("ManufacturingProcess", ["Process"], "제조 가공 공정")
        self.add_class("AssemblyProcess", ["Process"], "조립 공정")
        self.add_class("TransportProcess", ["Process"], "운송 공정")
        self.add_class("QualityControlProcess", ["Process"], "품질관리 공정")
        
        # ManufacturingProcess 세부 클래스
        self.add_class("PressProcess", ["ManufacturingProcess"], "프레스 공정")
        self.add_class("BlankingProcess", ["PressProcess"], "블랭킹 공정")
        self.add_class("DrawingProcess", ["PressProcess"], "드로잉 공정")
        self.add_class("PiercingProcess", ["PressProcess"], "피어싱 공정")
        self.add_class("FillingProcess", ["ManufacturingProcess"], "충진 공정")
        
        # Resource 계층구조
        self.add_class("Resource", ["ManufacturingEntity"], "제조 자원")
        self.add_class("Machine", ["Resource"], "기계 장비")
        self.add_class("Worker", ["Resource"], "작업자")
        self.add_class("Transport", ["Resource"], "운송 장비")
        self.add_class("Buffer", ["Resource"], "버퍼/저장소")
        
        # Machine 세부 클래스
        self.add_class("PressMachine", ["Machine"], "프레스 기계")
        self.add_class("AssemblyRobot", ["Machine"], "조립 로봇")
        self.add_class("FillingMachine", ["Machine"], "충진 기계")
        self.add_class("InspectionMachine", ["Machine"], "검사 장비")
        
        # Transport 세부 클래스
        self.add_class("Conveyor", ["Transport"], "컨베이어")
        self.add_class("AGV", ["Transport"], "무인 운반 차량")
        
        # Product 계층구조
        self.add_class("Product", ["ManufacturingEntity"], "제품")
        self.add_class("RawMaterial", ["Product"], "원자재")
        self.add_class("SemiFinishedProduct", ["Product"], "중간 제품")
        self.add_class("FinishedProduct", ["Product"], "완제품")
        
        # 냉장고 관련 제품 클래스
        self.add_class("RefrigeratorComponent", ["SemiFinishedProduct"], "냉장고 부품")
        self.add_class("SidePanel", ["RefrigeratorComponent"], "사이드 패널")
        self.add_class("BackPanel", ["RefrigeratorComponent"], "백 패널")
        self.add_class("TopCover", ["RefrigeratorComponent"], "상단 커버")
        self.add_class("DoorShell", ["RefrigeratorComponent"], "도어 쉘")
        self.add_class("Refrigerator", ["FinishedProduct"], "냉장고")
        
        # 공정 상태 및 제약
        self.add_class("ProcessState", ["Thing"], "공정 상태")
        self.add_class("Constraint", ["Thing"], "제약 조건")
        self.add_class("QualityRequirement", ["Constraint"], "품질 요구사항")
    
    def _define_core_properties(self):
        """핵심 프로퍼티들 정의"""
        # === Object Properties (객체 간 관계) ===
        
        # 공정-제품 관계
        self.add_object_property("hasInput", ["Process"], ["Product"], 
                                "공정이 입력으로 사용하는 제품")
        self.add_object_property("hasOutput", ["Process"], ["Product"], 
                                "공정이 출력하는 제품")
        
        # 공정-자원 관계
        self.add_object_property("hasResource", ["Process"], ["Resource"], 
                                "공정이 사용하는 자원")
        self.add_object_property("requiresMachine", ["Process"], ["Machine"], 
                                "공정에 필요한 기계")
        self.add_object_property("requiresWorker", ["Process"], ["Worker"], 
                                "공정에 필요한 작업자")
        
        # 공정 순서 관계
        self.add_object_property("precedes", ["Process"], ["Process"], 
                                "공정 선후 관계")
        self.add_object_property("follows", ["Process"], ["Process"], 
                                "공정 후속 관계", inverse_of="precedes")
        
        # 자원 상태 관계
        self.add_object_property("isLocatedAt", ["Resource"], ["Resource"], 
                                "자원의 위치")
        self.add_object_property("isConnectedTo", ["Resource"], ["Resource"], 
                                "자원 간 연결 관계")
        
        # 제품 구성 관계
        self.add_object_property("hasComponent", ["Product"], ["Product"], 
                                "제품의 구성 요소")
        self.add_object_property("isComponentOf", ["Product"], ["Product"], 
                                "다른 제품의 구성요소임", inverse_of="hasComponent")
        
        # === Data Properties (데이터 값) ===
        
        # 공정 관련 데이터
        self.add_data_property("processingTime", ["Process"], ["float"], 
                              "공정 처리 시간(시간)", functional=True)
        self.add_data_property("setupTime", ["Process"], ["float"], 
                              "공정 준비 시간(시간)", functional=True)
        self.add_data_property("processName", ["Process"], ["string"], 
                              "공정 이름", functional=True)
        
        # 자원 관련 데이터
        self.add_data_property("capacity", ["Resource"], ["int"], 
                              "자원 용량", functional=True)
        self.add_data_property("isAvailable", ["Resource"], ["boolean"], 
                              "자원 가용 여부", functional=True)
        self.add_data_property("utilizationRate", ["Resource"], ["float"], 
                              "자원 이용률")
        
        # 제품 관련 데이터
        self.add_data_property("productName", ["Product"], ["string"], 
                              "제품명", functional=True)
        self.add_data_property("qualityLevel", ["Product"], ["float"], 
                              "품질 수준 (0.0-1.0)")
        self.add_data_property("quantity", ["Product"], ["int"], 
                              "수량")
        
        # 일반적인 속성
        self.add_data_property("description", ["Thing"], ["string"], 
                              "설명")
        self.add_data_property("createdAt", ["Thing"], ["datetime"], 
                              "생성 시간")
    
    def add_class(self, class_name: str, parent_classes: List[str] = None, 
                  description: str = "") -> OntologyClass:
        """온톨로지 클래스 추가"""
        if parent_classes is None:
            parent_classes = []
            
        ontology_class = OntologyClass(
            name=class_name,
            parent_classes=parent_classes,
            description=description
        )
        self.classes[class_name] = ontology_class
        return ontology_class
    
    def add_object_property(self, property_name: str, domain: List[str], 
                           range_classes: List[str], description: str = "",
                           functional: bool = False, inverse_of: str = None) -> OntologyProperty:
        """객체 프로퍼티 추가"""
        property_obj = OntologyProperty(
            name=property_name,
            property_type="object",
            domain=domain,
            range=range_classes,
            description=description,
            functional=functional,
            inverse_of=inverse_of
        )
        self.properties[property_name] = property_obj
        return property_obj
    
    def add_data_property(self, property_name: str, domain: List[str], 
                         data_types: List[str], description: str = "",
                         functional: bool = False) -> OntologyProperty:
        """데이터 프로퍼티 추가"""
        property_obj = OntologyProperty(
            name=property_name,
            property_type="data",
            domain=domain,
            range=data_types,
            description=description,
            functional=functional
        )
        self.properties[property_name] = property_obj
        return property_obj
    
    def add_individual(self, individual_name: str, class_types: List[str], 
                      description: str = "") -> OntologyIndividual:
        """온톨로지 개체(인스턴스) 추가"""
        individual = OntologyIndividual(
            name=individual_name,
            class_types=class_types,
            description=description
        )
        self.individuals[individual_name] = individual
        return individual
    
    def get_class(self, class_name: str) -> Optional[OntologyClass]:
        """클래스 조회"""
        return self.classes.get(class_name)
    
    def get_property(self, property_name: str) -> Optional[OntologyProperty]:
        """프로퍼티 조회"""  
        return self.properties.get(property_name)
    
    def get_individual(self, individual_name: str) -> Optional[OntologyIndividual]:
        """개체 조회"""
        return self.individuals.get(individual_name)
    
    def get_subclasses(self, class_name: str) -> List[str]:
        """특정 클래스의 하위 클래스들 조회"""
        subclasses = []
        for cls_name, cls_obj in self.classes.items():
            if class_name in cls_obj.parent_classes:
                subclasses.append(cls_name)
        return subclasses
    
    def get_superclasses(self, class_name: str) -> List[str]:
        """특정 클래스의 상위 클래스들 조회"""
        cls = self.get_class(class_name)
        return cls.parent_classes if cls else []
    
    def is_subclass_of(self, child_class: str, parent_class: str) -> bool:
        """상속 관계 확인 (직접 또는 간접 상속)"""
        if child_class == parent_class:
            return True
            
        child = self.get_class(child_class)
        if not child:
            return False
            
        # 직접 상속 확인
        if parent_class in child.parent_classes:
            return True
        
        # 간접 상속 확인 (재귀)
        for direct_parent in child.parent_classes:
            if self.is_subclass_of(direct_parent, parent_class):
                return True
        
        return False
    
    def get_individuals_of_class(self, class_name: str, include_subclasses: bool = True) -> List[str]:
        """특정 클래스의 개체들 조회"""
        individuals = []
        
        for ind_name, ind_obj in self.individuals.items():
            # 직접 타입 확인
            if class_name in ind_obj.class_types:
                individuals.append(ind_name)
            # 하위 클래스 포함 확인
            elif include_subclasses:
                for ind_class in ind_obj.class_types:
                    if self.is_subclass_of(ind_class, class_name):
                        individuals.append(ind_name)
                        break
        
        return individuals
    
    def create_refrigerator_ontology_instances(self):
        """냉장고 제조를 위한 구체적인 온톨로지 인스턴스들 생성"""
        print("냉장고 제조 온톨로지 인스턴스 생성 중...")
        
        # === 원자재 인스턴스 ===
        materials = [
            ("side_panel_sheet", ["RawMaterial"], "사이드패널용 금속시트"),
            ("back_sheet", ["RawMaterial"], "백패널용 금속시트"),
            ("top_cover_sheet", ["RawMaterial"], "상단커버용 금속시트"),
            ("top_support_sheet", ["RawMaterial"], "상단지지대용 금속시트")
        ]
        
        for name, types, desc in materials:
            individual = self.add_individual(name, types, desc)
            individual.set_property("productName", name)
            individual.set_property("qualityLevel", 1.0)
        
        # === 중간 제품 인스턴스 ===
        semi_products = [
            ("side_panel", ["SidePanel"], "성형된 사이드 패널"),
            ("back_panel", ["BackPanel"], "성형된 백 패널"), 
            ("top_cover", ["TopCover"], "성형된 상단 커버"),
            ("top_support", ["RefrigeratorComponent"], "상단 지지대"),
            ("door_shell", ["DoorShell"], "도어 쉘"),
            ("main_body", ["RefrigeratorComponent"], "냉장고 본체")
        ]
        
        for name, types, desc in semi_products:
            individual = self.add_individual(name, types, desc)
            individual.set_property("productName", name)
        
        # === 완제품 인스턴스 ===
        finished_product = self.add_individual("final_refrigerator", ["Refrigerator"], 
                                              "완성된 냉장고")
        finished_product.set_property("productName", "final_refrigerator")
        
        # === 기계 장비 인스턴스 ===
        machines = [
            ("press_machine_1", ["PressMachine"], "1번 프레스 기계"),
            ("press_machine_2", ["PressMachine"], "2번 프레스 기계"),
            ("press_machine_3", ["PressMachine"], "3번 프레스 기계"),
            ("press_machine_4", ["PressMachine"], "4번 프레스 기계"),
            ("assembly_robot_1", ["AssemblyRobot"], "1번 조립 로봇"),
            ("assembly_robot_2", ["AssemblyRobot"], "2번 조립 로봇"),
            ("filling_machine_1", ["FillingMachine"], "1번 충진 기계"),
            ("inspection_machine_1", ["InspectionMachine"], "1번 검사 장비")
        ]
        
        for name, types, desc in machines:
            individual = self.add_individual(name, types, desc)
            individual.set_property("isAvailable", True)
            individual.set_property("capacity", 1)
        
        # === 운송 장비 인스턴스 ===
        transports = [
            ("conveyor_u1_1", ["Conveyor"], "Unit1 1번 컨베이어"),
            ("conveyor_u1_2", ["Conveyor"], "Unit1 2번 컨베이어"),
            ("agv_warehouse_1", ["AGV"], "창고 AGV 1"),
            ("agv_inter_unit_1", ["AGV"], "유닛간 AGV 1")
        ]
        
        for name, types, desc in transports:
            individual = self.add_individual(name, types, desc)
            individual.set_property("isAvailable", True)
        
        # === 제조 공정 인스턴스 ===
        processes = [
            ("pressing_process_side", ["PressProcess"], "사이드패널 프레싱 공정"),
            ("pressing_process_back", ["PressProcess"], "백패널 프레싱 공정"),
            ("pressing_process_top_cover", ["PressProcess"], "상단커버 프레싱 공정"),
            ("pressing_process_top_support", ["PressProcess"], "상단지지대 프레싱 공정"),
            ("assembly_process_door", ["AssemblyProcess"], "도어 조립 공정"),
            ("assembly_process_body", ["AssemblyProcess"], "본체 조립 공정"),
            ("filling_process", ["FillingProcess"], "냉매 충진 공정"),
            ("inspection_process_final", ["InspectionProcess"], "최종 검사 공정")
        ]
        
        for name, types, desc in processes:
            individual = self.add_individual(name, types, desc)
            individual.set_property("processName", name)
            individual.set_property("processingTime", 50.0)
            individual.set_property("setupTime", 5.0)
        
        # === 공정-제품 연결 관계 설정 ===
        # hasInput: 공정이 필요로 하는 입력 재료
        # hasOutput: 공정이 생산하는 결과물
        process_connections = [
            # 입력 -> 공정 -> 출력
            ("pressing_process_side", "side_panel_sheet", "side_panel"),
            ("pressing_process_back", "back_sheet", "back_panel"), 
            ("pressing_process_top_cover", "top_cover_sheet", "top_cover"),
            ("pressing_process_top_support", "top_support_sheet", "top_support"),
            ("assembly_process_door", "side_panel", "door_shell"),  # 사이드패널을 사용해 도어쉘 조립
            ("assembly_process_body", "back_panel", "main_body"),   # 백패널을 사용해 본체 조립
        ]
        
        for process_name, input_material, output_product in process_connections:
            process_ind = self.get_individual(process_name)
            if process_ind:
                process_ind.add_relation("hasInput", input_material)
                process_ind.add_relation("hasOutput", output_product)
                # 필요 자원 연결 (프레싱은 프레스 기계, 조립은 로봇)
                if "pressing" in process_name:
                    process_ind.add_relation("requiresResource", "press_machine_1")
                elif "assembly" in process_name:
                    process_ind.add_relation("requiresResource", "assembly_robot_1")
        
        print(f"총 {len(self.individuals)}개 인스턴스 생성 완료")
    
    def save_to_json(self, filename: str):
        """온톨로지를 JSON 파일로 저장"""
        ontology_data = {
            'metadata': {
                'created_at': datetime.now().isoformat(),
                'namespaces': self.namespaces
            },
            'classes': {},
            'properties': {},
            'individuals': {}
        }
        
        # 클래스 정보 직렬화
        for name, cls in self.classes.items():
            ontology_data['classes'][name] = {
                'parent_classes': cls.parent_classes,
                'description': cls.description,
                'properties': list(cls.properties)
            }
        
        # 프로퍼티 정보 직렬화
        for name, prop in self.properties.items():
            ontology_data['properties'][name] = {
                'property_type': prop.property_type,
                'domain': prop.domain,
                'range': prop.range,
                'description': prop.description,
                'functional': prop.functional,
                'inverse_of': prop.inverse_of
            }
        
        # 개체 정보 직렬화
        for name, ind in self.individuals.items():
            ontology_data['individuals'][name] = {
                'class_types': ind.class_types,
                'properties': ind.properties,
                'description': ind.description
            }
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(ontology_data, f, ensure_ascii=False, indent=2)
        
        print(f"온톨로지가 {filename}에 저장되었습니다.")
    
    def load_from_json(self, filename: str):
        """JSON 파일에서 온톨로지 로드"""
        with open(filename, 'r', encoding='utf-8') as f:
            ontology_data = json.load(f)
        
        # 네임스페이스 복원
        if 'metadata' in ontology_data and 'namespaces' in ontology_data['metadata']:
            self.namespaces = ontology_data['metadata']['namespaces']
        
        # 클래스 복원
        for name, cls_data in ontology_data.get('classes', {}).items():
            cls = self.add_class(
                name, 
                cls_data.get('parent_classes', []), 
                cls_data.get('description', '')
            )
            cls.properties = set(cls_data.get('properties', []))
        
        # 프로퍼티 복원
        for name, prop_data in ontology_data.get('properties', {}).items():
            if prop_data['property_type'] == 'object':
                self.add_object_property(
                    name,
                    prop_data.get('domain', []),
                    prop_data.get('range', []),
                    prop_data.get('description', ''),
                    prop_data.get('functional', False),
                    prop_data.get('inverse_of')
                )
            else:
                self.add_data_property(
                    name,
                    prop_data.get('domain', []),
                    prop_data.get('range', []),
                    prop_data.get('description', ''),
                    prop_data.get('functional', False)
                )
        
        # 개체 복원
        for name, ind_data in ontology_data.get('individuals', {}).items():
            ind = self.add_individual(
                name,
                ind_data.get('class_types', []),
                ind_data.get('description', '')
            )
            ind.properties = ind_data.get('properties', {})
        
        print(f"온톨로지가 {filename}에서 로드되었습니다.")
    
    def get_ontology_statistics(self) -> Dict[str, int]:
        """온톨로지 통계 정보 반환"""
        return {
            'classes': len(self.classes),
            'object_properties': len([p for p in self.properties.values() 
                                    if p.property_type == 'object']),
            'data_properties': len([p for p in self.properties.values() 
                                  if p.property_type == 'data']),
            'individuals': len(self.individuals)
        }


def create_manufacturing_ontology() -> ManufacturingOntology:
    """제조용 온톨로지 생성 및 초기화"""
    ontology = ManufacturingOntology()
    
    # 냉장고 제조 관련 구체적인 인스턴스들 생성
    ontology.create_refrigerator_ontology_instances()
    
    print("제조 온톨로지 초기화 완료")
    print(f"온톨로지 통계: {ontology.get_ontology_statistics()}")
    
    return ontology


# 모듈 테스트용 메인 함수
if __name__ == "__main__":
    print("=== 제조 온톨로지 테스트 ===")
    
    # 온톨로지 생성 및 테스트
    ontology = create_manufacturing_ontology()
    
    # 클래스 계층구조 테스트
    print("\n=== 클래스 계층구조 테스트 ===")
    print(f"BlankingProcess의 상위 클래스: {ontology.get_superclasses('BlankingProcess')}")
    print(f"Process의 하위 클래스: {ontology.get_subclasses('Process')}")
    print(f"BlankingProcess는 Process의 하위 클래스? {ontology.is_subclass_of('BlankingProcess', 'Process')}")
    
    # 개체 조회 테스트
    print("\n=== 개체 조회 테스트 ===")
    press_machines = ontology.get_individuals_of_class('PressMachine')
    print(f"PressMachine 인스턴스들: {press_machines}")
    
    raw_materials = ontology.get_individuals_of_class('RawMaterial')
    print(f"RawMaterial 인스턴스들: {raw_materials}")
    
    # 개체 프로퍼티 테스트
    print("\n=== 개체 프로퍼티 테스트 ===")
    side_panel_sheet = ontology.get_individual('side_panel_sheet')
    if side_panel_sheet:
        print(f"side_panel_sheet 속성: {side_panel_sheet.properties}")
    
    # 온톨로지 저장 테스트
    print("\n=== 온톨로지 저장 테스트 ===")
    try:
        ontology.save_to_json('manufacturing_ontology.json')
    except Exception as e:
        print(f"저장 중 오류: {e}")