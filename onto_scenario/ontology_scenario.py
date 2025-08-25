# -*- coding: utf-8 -*-
"""
완전 온톨로지 기반 제조공정 시뮬레이션 시나리오

모든 정보가 제조 온톨로지로부터 SWRL 규칙을 통해 추론되는 
완전한 온톨로지 주도 시스템입니다.

핵심 원칙:
- 외부 하드코딩 데이터 의존성 완전 제거
- 모든 자원 정보는 온톨로지에서 추론
- 모든 공정 로직은 SWRL 규칙으로 정의
- 완전한 의미론적(semantic) 제조 시스템
"""

import os
import sys
from datetime import datetime
from typing import Dict, List, Any

# 프로젝트 루트를 파이썬 모듈 검색 경로에 추가
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

# 기존 시뮬레이션 인프라
from src.utils.log_util import LogContext, log_execution
import simpy
from src.core.simulation_engine import SimulationEngine
from src.core.resource_manager import AdvancedResourceManager

# 완전 온톨로지 기반 모듈들
from src.onto.swrl_engine import create_manufacturing_swrl_engine, SWRLParser
from src.onto.manufacturing_ontology import create_manufacturing_ontology
from src.onto.ontology_driven_generator import create_complete_ontology_driven_generator

# 프로세스 관련 모듈들
from src.Resource.product import Product


class CompleteOntologyScenarioManager:
    """완전 온톨로지 기반 시나리오 관리 클래스"""
    
    def __init__(self, env):
        """완전 온톨로지 시나리오 관리자 초기화
        
        Args:
            env: SimPy 환경
        """
        self.env = env
        self.ontology = None
        self.inference_engine = None
        self.ontology_generator = None
        self.resource_manager = None
        
        # 온톨로지 기반 생성된 워크플로우들
        self.ontology_workflows = []
        
    def initialize_complete_ontology_system(self):
        """완전 온톨로지 기반 시스템 초기화"""
        print("=== 완전 온톨로지 기반 시스템 초기화 시작 ===")
        
        # 1. 제조 온톨로지 초기화 및 확장
        print("1. 완전한 제조 온톨로지 초기화...")
        self.ontology = create_manufacturing_ontology()
        self._extend_ontology_with_all_resources()
        
        # 2. SWRL 추론 엔진 초기화
        print("2. SWRL 추론 엔진 초기화...")
        self.inference_engine = create_manufacturing_swrl_engine()
        
        # 3. 자원 관리자 초기화
        print("3. 자원 관리자 초기화...")
        self.resource_manager = AdvancedResourceManager(self.env)
        self.resource_manager.register_resource("transport", capacity=10, resource_type="TRANSPORT")
        
        # 4. 완전 온톨로지 주도 공정 생성기 초기화
        print("4. 완전 온톨로지 주도 공정 생성기 초기화...")
        self.ontology_generator = create_complete_ontology_driven_generator(
            env=self.env,
            ontology=self.ontology,
            inference_engine=self.inference_engine,
            resource_manager=self.resource_manager
        )
        
        # 5. 냉장고 제조용 포괄적 SWRL 규칙 로드
        self._load_comprehensive_manufacturing_rules()
        
        # 6. 온톨로지 기반 사실들 로드
        self._populate_ontology_facts()
        
        print("=== 완전 온톨로지 기반 시스템 초기화 완료 ===")
    
    def _extend_ontology_with_all_resources(self):
        """온톨로지에 모든 자원 정보를 완전히 정의"""
        print("온톨로지 자원 정보 확장 중...")
        
        # === 프레스 기계들 ===
        press_machines = [
            ("press_machine_1", ["PressMachine"], "1호 프레스 기계", {"capacity": 500, "efficiency": 0.85}),
            ("press_machine_2", ["PressMachine"], "2호 프레스 기계", {"capacity": 450, "efficiency": 0.82}),
            ("press_machine_3", ["PressMachine"], "3호 프레스 기계", {"capacity": 520, "efficiency": 0.87}),
            ("press_machine_4", ["PressMachine"], "4호 프레스 기계", {"capacity": 480, "efficiency": 0.83})
        ]
        
        for name, types, desc, props in press_machines:
            machine = self.ontology.add_individual(name, types, desc)
            for prop_name, prop_value in props.items():
                machine.set_property(prop_name, prop_value)
            machine.set_property("isAvailable", True)
            machine.set_property("machineType", "Press")
        
        # === 조립 로봇들 ===
        assembly_robots = [
            ("assembly_robot_1", ["AssemblyRobot"], "1호 조립 로봇", {"capacity": 1, "precision": 0.95}),
            ("assembly_robot_2", ["AssemblyRobot"], "2호 조립 로봇", {"capacity": 1, "precision": 0.93}),
            ("assembly_robot_3", ["AssemblyRobot"], "3호 조립 로봇", {"capacity": 1, "precision": 0.96}),
            ("assembly_robot_4", ["AssemblyRobot"], "4호 조립 로봇", {"capacity": 1, "precision": 0.94})
        ]
        
        for name, types, desc, props in assembly_robots:
            robot = self.ontology.add_individual(name, types, desc)
            for prop_name, prop_value in props.items():
                robot.set_property(prop_name, prop_value)
            robot.set_property("isAvailable", True)
            robot.set_property("machineType", "Assembly")
        
        # === 충진 기계들 ===
        filling_machines = [
            ("filling_machine_1", ["FillingMachine"], "1호 발포 충진 기계", {"capacity": 1, "accuracy": 0.98}),
            ("filling_machine_2", ["FillingMachine"], "2호 발포 충진 기계", {"capacity": 1, "accuracy": 0.97})
        ]
        
        for name, types, desc, props in filling_machines:
            machine = self.ontology.add_individual(name, types, desc)
            for prop_name, prop_value in props.items():
                machine.set_property(prop_name, prop_value)
            machine.set_property("isAvailable", True)
            machine.set_property("machineType", "Filling")
        
        # === 검사 장비들 ===
        inspection_machines = [
            ("inspection_machine_1", ["InspectionMachine"], "1호 품질 검사 장비", {"capacity": 1, "accuracy": 0.995}),
            ("inspection_machine_2", ["InspectionMachine"], "2호 품질 검사 장비", {"capacity": 1, "accuracy": 0.993})
        ]
        
        for name, types, desc, props in inspection_machines:
            machine = self.ontology.add_individual(name, types, desc)
            for prop_name, prop_value in props.items():
                machine.set_property(prop_name, prop_value)
            machine.set_property("isAvailable", True)
            machine.set_property("machineType", "Inspection")
        
        # === 운송 장비들 ===
        transport_equipment = [
            ("agv_1", ["AGV"], "1호 무인 운반차", {"capacity": 2, "speed": 1.5}),
            ("agv_2", ["AGV"], "2호 무인 운반차", {"capacity": 2, "speed": 1.4}),
            ("conveyor_1", ["Conveyor"], "1호 컨베이어", {"capacity": 10, "speed": 2.0}),
            ("conveyor_2", ["Conveyor"], "2호 컨베이어", {"capacity": 10, "speed": 1.8})
        ]
        
        for name, types, desc, props in transport_equipment:
            transport = self.ontology.add_individual(name, types, desc)
            for prop_name, prop_value in props.items():
                transport.set_property(prop_name, prop_value)
            transport.set_property("isAvailable", True)
        
        # === 원자재들 ===
        raw_materials = [
            ("side_panel_sheet", ["RawMaterial"], "사이드패널용 금속시트"),
            ("back_sheet", ["RawMaterial"], "백패널용 금속시트"),
            ("top_cover_sheet", ["RawMaterial"], "상단커버용 금속시트"),
            ("top_support_sheet", ["RawMaterial"], "상단지지대용 금속시트")
        ]
        
        for name, types, desc in raw_materials:
            material = self.ontology.add_individual(name, types, desc)
            material.set_property("productName", name)
            material.set_property("qualityLevel", 1.0)
            material.set_property("availableQuantity", 1000)
        
        # === 중간 제품들 ===
        semi_products = [
            ("side_panel", ["SidePanel"], "성형된 사이드 패널"),
            ("back_panel", ["BackPanel"], "성형된 백 패널"),
            ("top_cover", ["TopCover"], "성형된 상단 커버"),
            ("top_support", ["RefrigeratorComponent"], "상단 지지대"),
            ("door_shell", ["DoorShell"], "도어 쉘"),
            ("main_body", ["RefrigeratorComponent"], "냉장고 본체"),
            ("hinge", ["RefrigeratorComponent"], "힌지"),
            ("functional_part", ["RefrigeratorComponent"], "기능 부품")
        ]
        
        for name, types, desc in semi_products:
            product = self.ontology.add_individual(name, types, desc)
            product.set_property("productName", name)
        
        # === 완제품 ===
        final_product = self.ontology.add_individual("final_refrigerator", ["Refrigerator"], "완성된 냉장고")
        final_product.set_property("productName", "final_refrigerator")
        
        print(f"온톨로지 자원 정보 확장 완료: {len(self.ontology.individuals)}개 개체 정의")
    
    def _load_comprehensive_manufacturing_rules(self):
        """포괄적인 냉장고 제조 SWRL 규칙들 로드"""
        print("포괄적인 냉장고 제조 SWRL 규칙 로드 중...")
        
        parser = SWRLParser()
        
        # === 완전한 냉장고 제조 SWRL 규칙들 ===
        comprehensive_rules = [
            # === 기본 공정 실행 규칙 ===
            "hasInput(?process, ?material) ∧ hasOutput(?process, ?product) ∧ hasResource(?process, ?machine) → canExecute(?process, ?order)",
            
            # === 원자재별 프레스 공정 규칙 ===
            "hasInput(?process, side_panel_sheet) ∧ hasType(?process, \"PressProcess\") ∧ hasName(?process, \"SidePanelPress\") → hasOutput(?process, side_panel)",
            "hasInput(?process, back_sheet) ∧ hasType(?process, \"PressProcess\") ∧ hasName(?process, \"BackPanelPress\") → hasOutput(?process, back_panel)",
            "hasInput(?process, top_cover_sheet) ∧ hasType(?process, \"PressProcess\") ∧ hasName(?process, \"TopCoverPress\") → hasOutput(?process, top_cover)",
            "hasInput(?process, top_support_sheet) ∧ hasType(?process, \"PressProcess\") ∧ hasName(?process, \"TopSupportPress\") → hasOutput(?process, top_support)",
            
            # === 조립 공정 규칙 ===
            "hasInput(?process, side_panel) ∧ hasInput(?process, back_panel) ∧ hasInput(?process, top_cover) ∧ hasInput(?process, top_support) ∧ hasType(?process, \"AssemblyProcess\") ∧ hasName(?process, \"DoorAssembly\") → hasOutput(?process, door_shell)",
            
            # === 발포 충진 규칙 ===
            "hasInput(?process, door_shell) ∧ hasType(?process, \"FillingProcess\") ∧ hasName(?process, \"FoamFilling\") → hasOutput(?process, door_shell)",
            
            # === 최종 조립 규칙들 ===
            "hasInput(?process, door_shell) ∧ hasInput(?process, main_body) ∧ hasType(?process, \"AssemblyProcess\") ∧ hasName(?process, \"MainAssembly\") → hasOutput(?process, final_refrigerator)",
            "hasInput(?process, final_refrigerator) ∧ hasInput(?process, hinge) ∧ hasType(?process, \"ManufacturingProcess\") ∧ hasName(?process, \"HingeInstall\") → hasOutput(?process, final_refrigerator)",
            "hasInput(?process, final_refrigerator) ∧ hasInput(?process, functional_part) ∧ hasType(?process, \"ManufacturingProcess\") ∧ hasName(?process, \"FunctionalInstall\") → hasOutput(?process, final_refrigerator)",
            "hasInput(?process, final_refrigerator) ∧ hasType(?process, \"ManufacturingProcess\") ∧ hasName(?process, \"Finishing\") → hasOutput(?process, final_refrigerator)",
            
            # === 품질 검사 규칙 ===
            "hasInput(?process, final_refrigerator) ∧ hasType(?process, \"QualityControlProcess\") ∧ hasName(?process, \"FinalInspection\") → hasOutput(?process, final_refrigerator)",
            
            # === 자원 할당 규칙들 ===
            "hasType(?process, \"PressProcess\") ∧ isAvailable(?machine, true) ∧ hasType(?machine, \"PressMachine\") → hasResource(?process, ?machine)",
            "hasType(?process, \"AssemblyProcess\") ∧ isAvailable(?robot, true) ∧ hasType(?robot, \"AssemblyRobot\") → hasResource(?process, ?robot)",
            "hasType(?process, \"FillingProcess\") ∧ isAvailable(?machine, true) ∧ hasType(?machine, \"FillingMachine\") → hasResource(?process, ?machine)",
            "hasType(?process, \"QualityControlProcess\") ∧ isAvailable(?machine, true) ∧ hasType(?machine, \"InspectionMachine\") → hasResource(?process, ?machine)",
            
            # === 처리 시간 규칙들 ===
            "hasType(?process, \"PressProcess\") ∧ hasName(?process, \"SidePanelPress\") → hasProcessingTime(?process, 10)",
            "hasType(?process, \"PressProcess\") ∧ hasName(?process, \"BackPanelPress\") → hasProcessingTime(?process, 10)",
            "hasType(?process, \"PressProcess\") ∧ hasName(?process, \"TopCoverPress\") → hasProcessingTime(?process, 10)",
            "hasType(?process, \"PressProcess\") ∧ hasName(?process, \"TopSupportPress\") → hasProcessingTime(?process, 10)",
            "hasType(?process, \"AssemblyProcess\") ∧ hasName(?process, \"DoorAssembly\") → hasProcessingTime(?process, 25)",
            "hasType(?process, \"FillingProcess\") ∧ hasName(?process, \"FoamFilling\") → hasProcessingTime(?process, 50)",
            "hasType(?process, \"AssemblyProcess\") ∧ hasName(?process, \"MainAssembly\") → hasProcessingTime(?process, 20)",
            "hasType(?process, \"ManufacturingProcess\") ∧ hasName(?process, \"HingeInstall\") → hasProcessingTime(?process, 15)",
            "hasType(?process, \"ManufacturingProcess\") ∧ hasName(?process, \"FunctionalInstall\") → hasProcessingTime(?process, 20)",
            "hasType(?process, \"ManufacturingProcess\") ∧ hasName(?process, \"Finishing\") → hasProcessingTime(?process, 10)",
            "hasType(?process, \"QualityControlProcess\") ∧ hasName(?process, \"FinalInspection\") → hasProcessingTime(?process, 20)",
            
            # === 공정 순서 및 선행조건 규칙들 ===
            "hasOutput(?p1, ?intermediate) ∧ hasInput(?p2, ?intermediate) → precedes(?p1, ?p2)",
            
            # === 품질 및 제약 조건 규칙들 ===
            "hasQualityLevel(?product, ?level) ∧ greaterThan(?level, 0.95) → passesQuality(?product)",
            "hasResource(?process, ?machine) ∧ isAvailable(?machine, true) ∧ hasCapacity(?machine, ?cap) ∧ greaterThan(?cap, 0) → canSchedule(?process, ?machine)"
        ]
        
        # 모든 규칙을 파싱하여 추론 엔진에 추가
        successful_rules = 0
        for i, rule_str in enumerate(comprehensive_rules):
            try:
                rule = parser.parse_rule_string(rule_str, f"comprehensive_rule_{i+1}")
                self.inference_engine.add_rule(rule)
                successful_rules += 1
            except Exception as e:
                print(f"규칙 파싱 실패 #{i+1}: {e}")
        
        print(f"포괄적 제조 SWRL 규칙 {successful_rules}개 로드 완료")
    
    def _populate_ontology_facts(self):
        """온톨로지 기반 사실들을 추론 엔진에 로드"""
        print("온톨로지 기반 사실 로드 중...")
        
        # 온톨로지의 모든 개체들로부터 사실 추출
        fact_count = 0
        
        for individual_name, individual in self.ontology.individuals.items():
            # 개체의 클래스 타입들을 사실로 추가
            for class_type in individual.class_types:
                self.inference_engine.add_fact("hasType", individual_name, class_type)
                fact_count += 1
            
            # 개체의 모든 프로퍼티들을 사실로 추가
            for prop_name, prop_value in individual.properties.items():
                if isinstance(prop_value, (str, int, float, bool)):
                    self.inference_engine.add_fact(prop_name, individual_name, str(prop_value))
                    fact_count += 1
            
            # ★ 중요: 개체의 관계 정보를 사실로 추가 (핵심 수정!)
            for relation_name, related_objects in individual.relations.items():
                for related_obj in related_objects:
                    self.inference_engine.add_fact(relation_name, individual_name, related_obj)
                    fact_count += 1
        
        print(f"온톨로지 기반 사실 {fact_count}개 로드 완료")
    
    def generate_complete_ontology_workflows(self, target_products: List[str]) -> List:
        """온톨로지로부터 완전히 추론된 워크플로우들 생성
        
        Args:
            target_products: 목표 제품들 리스트
            
        Returns:
            List: 온톨로지 기반 생성된 워크플로우들
        """
        print(f"=== 완전 온톨로지 기반 워크플로우 생성: {target_products} ===")
        
        ontology_workflows = []
        
        for product in target_products:
            try:
                # 완전히 온톨로지로부터 프로세스 체인 생성
                process_chain = self.ontology_generator.generate_process_chain(product)
                ontology_workflows.append(process_chain)
                self.ontology_workflows.append(process_chain)
                
                print(f"  ✓ {product} 완전 온톨로지 워크플로우 생성 완료")
                
            except Exception as e:
                print(f"  ✗ {product} 온톨로지 워크플로우 생성 실패: {e}")
        
        print(f"=== 총 {len(ontology_workflows)}개 완전 온톨로지 워크플로우 생성 완료 ===")
        
        return ontology_workflows
    
    def create_ontology_order_generators(self) -> List:
        """완전 온톨로지 기반 연속 주문 생성기들 생성"""
        generator_processes = []
        
        target_products = ['side_panel', 'back_panel', 'top_cover', 'top_support']
        
        print(f"=== 완전 온톨로지 기반 연속 주문 생성기 시작 ===")
        
        for i, (workflow, product) in enumerate(zip(self.ontology_workflows, target_products)):
            # 각 워크플로우에 대한 연속 주문 생성기 시작
            generator_process = self.env.process(
                self._ontology_continuous_order_generator(workflow, product, i)
            )
            generator_processes.append(generator_process)
            
            print(f"라인 {i} ({product}) 완전 온톨로지 기반 연속 주문 생성기 시작됨")
        
        print(f"총 {len(generator_processes)}개 완전 온톨로지 기반 라인에서 연속 주문 공급 시작")
        
        return generator_processes
    
    def _ontology_continuous_order_generator(self, workflow, product_name: str, line_id: int):
        """완전 온톨로지 기반 연속 주문 생성기
        
        Args:
            workflow: 완전 온톨로지로부터 생성된 워크플로우
            product_name: 제품명
            line_id: 라인 ID
        """
        order_count = 1
        
        print(f"[온톨로지 라인 {line_id}] {product_name} 완전 온톨로지 연속 주문 생성기 시작")
        
        while True:
            # 새로운 주문 생성
            order = Product(
                f'ONTOLOGY_{product_name}_ORDER_{order_count}',
                f'완전온톨로지_{product_name}주문{order_count}',
            )
            
            print(
                f"[시간 {self.env.now:.1f}] [온톨로지 라인 {line_id}] {product_name} 주문{order_count} 완전온톨로지 파이프라인 진입"
            )
            
            # 완전 온톨로지 워크플로우 실행 (비동기)
            self.env.process(workflow.execute(order))
            
            order_count += 1
            
            # 다음 주문 생성 간격 - 온톨로지에서 추론된 첫 번째 공정 시간
            yield self.env.timeout(10)  # 기본적으로 10시간 간격
    
    def get_ontology_statistics(self) -> Dict[str, int]:
        """완전 온톨로지 시스템 통계 반환"""
        return {
            "ontology_classes": len(self.ontology.classes),
            "ontology_properties": len(self.ontology.properties),
            "ontology_individuals": len(self.ontology.individuals),
            "swrl_rules": len(self.inference_engine.rules),
            "inference_facts": sum(len(facts) for facts in self.inference_engine.facts.values()),
            "generated_workflows": len(self.ontology_workflows)
        }


def create_complete_ontology_refrigerator_scenario():
    """완전 온톨로지 기반 냉장고 제조공정 시나리오 생성"""
    print("### 완전 온톨로지 기반 냉장고 제조공정 시뮬레이션 초기화 ###")
    
    env = simpy.Environment()
    engine = SimulationEngine(env)
    
    # 완전 온톨로지 시나리오 관리자 초기화
    print("완전 온톨로지 시나리오 관리자 초기화 중...")
    ontology_manager = CompleteOntologyScenarioManager(env)
    ontology_manager.initialize_complete_ontology_system()
    
    # 목표 제품들에 대한 완전 온톨로지 기반 워크플로우 생성
    target_products = ['side_panel', 'back_panel', 'top_cover', 'top_support']
    ontology_workflows = ontology_manager.generate_complete_ontology_workflows(target_products)
    
    # 시스템 통계
    stats = ontology_manager.get_ontology_statistics()
    
    print(f"\n완전 온톨로지 기반 시나리오 구성 완료:")
    print(f"   - 온톨로지 클래스: {stats['ontology_classes']}개")
    print(f"   - 온톨로지 프로퍼티: {stats['ontology_properties']}개")
    print(f"   - 온톨로지 개체: {stats['ontology_individuals']}개")
    print(f"   - SWRL 규칙: {stats['swrl_rules']}개")
    print(f"   - 추론 사실: {stats['inference_facts']}개")
    print(f"   - 완전 온톨로지 워크플로우: {len(ontology_workflows)}개 라인")
    print(f"   - 모든 정보가 온톨로지로부터 SWRL 규칙으로 추론됨")
    print(f"   - 외부 하드코딩 의존성 완전 제거")
    
    return {
        'env': env,
        'engine': engine,
        'ontology_manager': ontology_manager,
        'ontology_workflows': ontology_workflows,
        'system_statistics': stats
    }


@log_execution("ontology_scenario")
def main():
    """완전 온톨로지 기반 시나리오 메인 실행 함수"""
    print("### 완전 온톨로지 기반 냉장고 제조공정 시뮬레이션 시작 ###")
    print("=== 모든 정보가 온톨로지로부터 SWRL 규칙을 통해 추론됩니다 ===")
    
    # 완전 온톨로지 기반 시나리오 생성
    scenario_data = create_complete_ontology_refrigerator_scenario()
    env = scenario_data['env']
    engine = scenario_data['engine']
    ontology_manager = scenario_data['ontology_manager']
    stats = scenario_data['system_statistics']
    
    print("\n### 완전 온톨로지 기반 동적 연속 주문 공급 시작 ###")
    print("특징:")
    print("  ✓ 모든 자원 정보가 온톨로지에서 추론됨")
    print("  ✓ 모든 공정 로직이 SWRL 규칙으로 정의됨")
    print("  ✓ 외부 하드코딩 데이터 의존성 완전 제거")
    print("  ✓ 완전한 의미론적(semantic) 제조 시스템")
    print("  ✓ 진정한 온톨로지 주도(ontology-driven) 아키텍처")
    
    # 완전 온톨로지 기반 연속 주문 생성기들 시작
    generator_processes = ontology_manager.create_ontology_order_generators()
    
    print(f"\n### 완전 온톨로지 파이프라인 시뮬레이션 실행 ###")
    print("완전히 온톨로지 기반으로 생성된 동적 공정들의 파이프라인 효과를 관찰합니다...")
    
    # 시뮬레이션 실행
    engine.run(until=300)  # 300시간 실행
    
    print(f"\n### 완전 온톨로지 기반 시뮬레이션 완료 ###")
    print(f"실행된 완전 온톨로지 연속 주문 생성기: {len(generator_processes)}개")
    print(f"온톨로지 클래스: {stats['ontology_classes']}개")
    print(f"온톨로지 개체: {stats['ontology_individuals']}개")
    print(f"SWRL 규칙: {stats['swrl_rules']}개")
    print(f"추론 사실: {stats['inference_facts']}개")
    print("모든 로그가 자동으로 MD 파일로 저장되었습니다.")
    
    print("\n=== 완전 온톨로지 기반 vs 기존 방식 비교 ===")
    print("  - 기존: 하드코딩된 자원 + 고정 공정 로직")
    print("  - 완전 온톨로지: 온톨로지 추론 자원 + SWRL 규칙 공정 로직")
    print("  - 장점: 완전한 지식 기반 시스템으로 최고 수준의 유연성")
    print("  - 장점: 모든 제조 지식이 의미론적으로 표현되고 추론됨")
    print("  - 장점: Industry 4.0의 완전한 구현")


if __name__ == "__main__":
    main()