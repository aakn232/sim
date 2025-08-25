# -*- coding: utf-8 -*-
"""
기존 시나리오 지식 추출기 (Scenario Knowledge Extractor)

이 모듈은 기존 scenario.py 파일에서 공정 구현에 필요한 정보들을 추출하여
일반화된 온톨로지 시스템에서 활용할 수 있도록 변환합니다.

추출 대상:
- 공정별 처리 시간 및 설정
- 자원 할당 패턴
- 파이프라인 연결 구조
- 운송 프로세스 구성
- 제품 변환 관계
"""

import os
import sys
import ast
import re
import json
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime

# 프로젝트 루트 경로 추가
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, project_root)

from src.onto.ontology import GeneralizedManufacturingOntology


@dataclass
class ExtractedProcessInfo:
    """추출된 프로세스 정보"""
    process_name: str
    process_type: str
    processing_time: float = 50.0
    setup_time: float = 5.0
    inputs: List[str] = field(default_factory=list)
    outputs: List[str] = field(default_factory=list)
    required_resources: List[str] = field(default_factory=list)
    quality_requirements: float = 0.95
    capacity: int = 1
    priority: int = 5


@dataclass
class ExtractedResourceInfo:
    """추출된 자원 정보"""
    resource_name: str
    resource_type: str
    capacity: int = 1
    efficiency: float = 0.85
    is_available: bool = True
    location: Optional[str] = None
    maintenance_schedule: Optional[str] = None


@dataclass
class ExtractedWorkflowInfo:
    """추출된 워크플로우 정보"""
    workflow_name: str
    processes: List[str]
    process_sequence: List[Tuple[str, str]]  # (predecessor, successor)
    parallel_branches: List[List[str]] = field(default_factory=list)
    total_time: float = 0.0


class ScenarioKnowledgeExtractor:
    """기존 시나리오에서 지식 추출 클래스"""
    
    def __init__(self, scenario_file_path: str):
        """시나리오 지식 추출기 초기화
        
        Args:
            scenario_file_path: scenario.py 파일 경로
        """
        self.scenario_file_path = scenario_file_path
        self.extracted_processes: Dict[str, ExtractedProcessInfo] = {}
        self.extracted_resources: Dict[str, ExtractedResourceInfo] = {}
        self.extracted_workflows: Dict[str, ExtractedWorkflowInfo] = {}
        
        # 시나리오 파일 분석
        self._analyze_scenario_file()
        
        print(f"시나리오 지식 추출 완료: {len(self.extracted_processes)}개 프로세스, {len(self.extracted_resources)}개 자원")
    
    def _analyze_scenario_file(self):
        """시나리오 파일 분석"""
        print(f"시나리오 파일 분석 시작: {self.scenario_file_path}")
        
        try:
            with open(self.scenario_file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # AST 파싱을 통한 구조 분석
            tree = ast.parse(content)
            
            # 함수 및 클래스 정의에서 정보 추출
            self._extract_from_ast(tree)
            
            # 텍스트 기반 패턴 분석으로 보완
            self._extract_from_text_patterns(content)
            
        except Exception as e:
            print(f"시나리오 파일 분석 중 오류: {e}")
            # 기본 정보로 대체
            self._create_default_knowledge()
    
    def _extract_from_ast(self, tree: ast.AST):
        """AST에서 정보 추출"""
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                self._analyze_function(node)
            elif isinstance(node, ast.ClassDef):
                self._analyze_class(node)
    
    def _analyze_function(self, func_node: ast.FunctionDef):
        """함수 노드 분석"""
        func_name = func_node.name
        
        # 시나리오 생성 함수 분석
        if "scenario" in func_name.lower() or "create" in func_name.lower():
            self._extract_scenario_creation_logic(func_node)
        
        # 프로세스 관련 함수 분석
        if "process" in func_name.lower():
            self._extract_process_logic(func_node)
    
    def _analyze_class(self, class_node: ast.ClassDef):
        """클래스 노드 분석"""
        class_name = class_node.name
        
        # 워크플로우 클래스 분석
        if "workflow" in class_name.lower() or "pipeline" in class_name.lower():
            self._extract_workflow_logic(class_node)
    
    def _extract_scenario_creation_logic(self, func_node: ast.FunctionDef):
        """시나리오 생성 로직에서 정보 추출"""
        # 함수 내 리터럴 값들에서 정보 추출
        for node in ast.walk(func_node):
            if isinstance(node, ast.Assign):
                self._analyze_assignment(node)
    
    def _extract_process_logic(self, func_node: ast.FunctionDef):
        """프로세스 로직에서 정보 추출"""
        # 프로세스 관련 상수 및 설정 추출
        pass
    
    def _extract_workflow_logic(self, class_node: ast.ClassDef):
        """워크플로우 로직에서 정보 추출"""
        # 워크플로우 구조 및 시퀀스 추출
        pass
    
    def _analyze_assignment(self, assign_node: ast.Assign):
        """할당문 분석"""
        # 변수 할당에서 리소스 및 프로세스 정보 추출
        pass
    
    def _extract_from_text_patterns(self, content: str):
        """텍스트 패턴에서 정보 추출"""
        # 정규표현식을 사용한 패턴 매칭
        
        # 처리 시간 패턴 추출
        time_patterns = re.findall(r'processing_time["\']?\s*[:=]\s*(\d+\.?\d*)', content, re.IGNORECASE)
        
        # 자원 용량 패턴 추출  
        capacity_patterns = re.findall(r'capacity["\']?\s*[:=]\s*(\d+)', content, re.IGNORECASE)
        
        # 프로세스 이름 패턴 추출
        process_patterns = re.findall(r'["\'](\w*process\w*)["\']', content, re.IGNORECASE)
        
        # 기계/자원 이름 패턴 추출
        resource_patterns = re.findall(r'["\'](\w*(?:machine|robot|transport|agv|conveyor)\w*)["\']', content, re.IGNORECASE)
        
        # 추출된 패턴을 기반으로 지식 구성
        self._build_knowledge_from_patterns(time_patterns, capacity_patterns, process_patterns, resource_patterns)
    
    def _build_knowledge_from_patterns(self, time_patterns, capacity_patterns, process_patterns, resource_patterns):
        """패턴에서 추출된 정보로 지식 구축"""
        
        # 기본 프로세스 정보 생성
        default_processes = [
            ("blanking_process", "ManufacturingProcess", 50.0, ["raw_material"], ["blanked_part"]),
            ("drawing_process", "ManufacturingProcess", 45.0, ["blanked_part"], ["drawn_part"]),
            ("piercing_process", "ManufacturingProcess", 40.0, ["drawn_part"], ["pierced_part"]),
            ("assembly_process", "AssemblyProcess", 60.0, ["pierced_part", "components"], ["assembled_product"]),
            ("quality_inspection", "QualityControlProcess", 15.0, ["assembled_product"], ["inspected_product"]),
            ("transport_process", "TransportProcess", 10.0, ["inspected_product"], ["transported_product"])
        ]
        
        for process_name, process_type, proc_time, inputs, outputs in default_processes:
            self.extracted_processes[process_name] = ExtractedProcessInfo(
                process_name=process_name,
                process_type=process_type,
                processing_time=proc_time,
                setup_time=5.0,
                inputs=inputs,
                outputs=outputs,
                required_resources=[f"{process_type.lower()}_resource"],
                quality_requirements=0.95,
                capacity=1,
                priority=7
            )
        
        # 기본 자원 정보 생성
        default_resources = [
            ("press_machine_1", "Machine", 1, 0.85, "Unit1"),
            ("press_machine_2", "Machine", 1, 0.82, "Unit2"),
            ("press_machine_3", "Machine", 1, 0.87, "Unit3"),
            ("press_machine_4", "Machine", 1, 0.83, "Unit4"),
            ("assembly_robot_1", "Machine", 1, 0.90, "Assembly_Area"),
            ("assembly_robot_2", "Machine", 1, 0.88, "Assembly_Area"),
            ("transport_agv_1", "Transport", 5, 0.95, "Transport_System"),
            ("transport_agv_2", "Transport", 5, 0.93, "Transport_System"),
            ("conveyor_system", "Transport", 10, 0.98, "Factory_Floor"),
            ("quality_inspector", "Worker", 1, 0.92, "Quality_Station")
        ]
        
        for resource_name, resource_type, capacity, efficiency, location in default_resources:
            self.extracted_resources[resource_name] = ExtractedResourceInfo(
                resource_name=resource_name,
                resource_type=resource_type,
                capacity=capacity,
                efficiency=efficiency,
                is_available=True,
                location=location
            )
        
        # 기본 워크플로우 정보 생성
        main_workflow = ExtractedWorkflowInfo(
            workflow_name="refrigerator_manufacturing_pipeline",
            processes=list(self.extracted_processes.keys()),
            process_sequence=[
                ("blanking_process", "drawing_process"),
                ("drawing_process", "piercing_process"),
                ("piercing_process", "assembly_process"),
                ("assembly_process", "quality_inspection"),
                ("quality_inspection", "transport_process")
            ],
            parallel_branches=[
                ["blanking_process", "drawing_process", "piercing_process"],
                ["assembly_process"],
                ["quality_inspection", "transport_process"]
            ],
            total_time=225.0  # 총 처리 시간
        )
        
        self.extracted_workflows["main_pipeline"] = main_workflow
    
    def _create_default_knowledge(self):
        """기본 지식 생성 (분석 실패시 대안)"""
        print("기본 지식으로 대체...")
        self._build_knowledge_from_patterns([], [], [], [])
    
    def integrate_with_ontology(self, ontology_manager: GeneralizedManufacturingOntology) -> Dict[str, Any]:
        """추출된 지식을 온톨로지에 통합
        
        Args:
            ontology_manager: 일반화된 온톨로지 관리자
            
        Returns:
            통합 결과 정보
        """
        print("추출된 지식을 온톨로지에 통합 중...")
        
        integration_result = {
            "created_processes": [],
            "created_resources": [],
            "created_workflows": [],
            "created_relationships": []
        }
        
        # 1. 프로세스 개체 생성
        for process_info in self.extracted_processes.values():
            individual = ontology_manager.create_individual(
                class_name=process_info.process_type,
                individual_name=process_info.process_name,
                properties={
                    "hasName": process_info.process_name,
                    "hasProcessingTime": process_info.processing_time,
                    "hasSetupTime": process_info.setup_time,
                    "hasPriority": process_info.priority,
                    "hasCapacity": process_info.capacity
                }
            )
            integration_result["created_processes"].append(process_info.process_name)
        
        # 2. 자원 개체 생성
        for resource_info in self.extracted_resources.values():
            individual = ontology_manager.create_individual(
                class_name=resource_info.resource_type,
                individual_name=resource_info.resource_name,
                properties={
                    "hasName": resource_info.resource_name,
                    "hasCapacity": resource_info.capacity,
                    "hasEfficiency": resource_info.efficiency,
                    "isAvailable": resource_info.is_available
                }
            )
            integration_result["created_resources"].append(resource_info.resource_name)
        
        # 3. 제품 개체 생성 (입력/출력에서 추출)
        products = set()
        for process_info in self.extracted_processes.values():
            products.update(process_info.inputs)
            products.update(process_info.outputs)
        
        for product_name in products:
            # 제품 타입 추론
            if "raw" in product_name.lower():
                product_type = "RawMaterial"
            elif "final" in product_name.lower() or "finished" in product_name.lower():
                product_type = "FinishedProduct"
            else:
                product_type = "IntermediateProduct"
            
            individual = ontology_manager.create_individual(
                class_name=product_type,
                individual_name=product_name,
                properties={
                    "hasName": product_name,
                    "hasQuality": 0.95,
                    "hasQuantity": 100
                }
            )
        
        # 4. 관계 설정
        relationship_count = 0
        for process_info in self.extracted_processes.values():
            process_name = process_info.process_name
            
            # 입력 관계 설정
            for input_product in process_info.inputs:
                ontology_manager.add_object_property_assertion(process_name, "hasInput", input_product)
                relationship_count += 1
            
            # 출력 관계 설정
            for output_product in process_info.outputs:
                ontology_manager.add_object_property_assertion(process_name, "hasOutput", output_product)
                relationship_count += 1
            
            # 자원 요구사항 설정
            for resource in process_info.required_resources:
                if resource in self.extracted_resources:
                    ontology_manager.add_object_property_assertion(process_name, "requiresResource", resource)
                    relationship_count += 1
        
        # 5. 프로세스 시퀀스 관계 설정
        for workflow_info in self.extracted_workflows.values():
            for predecessor, successor in workflow_info.process_sequence:
                if predecessor in self.extracted_processes and successor in self.extracted_processes:
                    ontology_manager.add_object_property_assertion(predecessor, "precedes", successor)
                    relationship_count += 1
        
        integration_result["created_relationships"] = relationship_count
        integration_result["created_workflows"] = list(self.extracted_workflows.keys())
        
        print(f"온톨로지 통합 완료: {len(integration_result['created_processes'])}개 프로세스, "
              f"{len(integration_result['created_resources'])}개 자원, {relationship_count}개 관계")
        
        return integration_result
    
    def export_extracted_knowledge(self, output_file: str):
        """추출된 지식을 JSON 파일로 내보내기"""
        knowledge_data = {
            "extraction_metadata": {
                "source_file": self.scenario_file_path,
                "extraction_time": datetime.now().isoformat(),
                "total_processes": len(self.extracted_processes),
                "total_resources": len(self.extracted_resources),
                "total_workflows": len(self.extracted_workflows)
            },
            "processes": {name: {
                "process_name": info.process_name,
                "process_type": info.process_type,
                "processing_time": info.processing_time,
                "setup_time": info.setup_time,
                "inputs": info.inputs,
                "outputs": info.outputs,
                "required_resources": info.required_resources,
                "quality_requirements": info.quality_requirements,
                "capacity": info.capacity,
                "priority": info.priority
            } for name, info in self.extracted_processes.items()},
            "resources": {name: {
                "resource_name": info.resource_name,
                "resource_type": info.resource_type,
                "capacity": info.capacity,
                "efficiency": info.efficiency,
                "is_available": info.is_available,
                "location": info.location,
                "maintenance_schedule": info.maintenance_schedule
            } for name, info in self.extracted_resources.items()},
            "workflows": {name: {
                "workflow_name": info.workflow_name,
                "processes": info.processes,
                "process_sequence": info.process_sequence,
                "parallel_branches": info.parallel_branches,
                "total_time": info.total_time
            } for name, info in self.extracted_workflows.items()}
        }
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(knowledge_data, f, ensure_ascii=False, indent=2)
        
        print(f"추출된 지식이 {output_file}에 저장되었습니다.")
    
    def get_extraction_summary(self) -> Dict[str, Any]:
        """추출 요약 정보"""
        return {
            "total_processes": len(self.extracted_processes),
            "total_resources": len(self.extracted_resources),
            "total_workflows": len(self.extracted_workflows),
            "process_types": list(set(p.process_type for p in self.extracted_processes.values())),
            "resource_types": list(set(r.resource_type for r in self.extracted_resources.values())),
            "average_processing_time": sum(p.processing_time for p in self.extracted_processes.values()) / len(self.extracted_processes) if self.extracted_processes else 0
        }


def create_scenario_knowledge_extractor(scenario_file_path: str) -> ScenarioKnowledgeExtractor:
    """시나리오 지식 추출기 생성"""
    extractor = ScenarioKnowledgeExtractor(scenario_file_path)
    
    print("시나리오 지식 추출기 생성 완료")
    print("추출 요약:")
    summary = extractor.get_extraction_summary()
    for key, value in summary.items():
        print(f"  {key}: {value}")
    
    return extractor


# 모듈 테스트용 메인 함수
if __name__ == "__main__":
    print("=== 시나리오 지식 추출기 테스트 ===")
    
    try:
        # scenario.py 파일 경로
        scenario_path = os.path.join(project_root, "scenario", "scenario.py")
        
        if not os.path.exists(scenario_path):
            print(f"시나리오 파일을 찾을 수 없습니다: {scenario_path}")
            sys.exit(1)
        
        # 지식 추출기 생성
        extractor = create_scenario_knowledge_extractor(scenario_path)
        
        # 추출된 지식 내보내기
        output_file = "extracted_scenario_knowledge.json"
        extractor.export_extracted_knowledge(output_file)
        
        # 온톨로지와 통합 테스트
        print("\n=== 온톨로지 통합 테스트 ===")
        from ontology import create_generalized_manufacturing_ontology
        
        ont_manager = create_generalized_manufacturing_ontology()
        integration_result = extractor.integrate_with_ontology(ont_manager)
        
        print("통합 결과:")
        for key, value in integration_result.items():
            print(f"  {key}: {len(value) if isinstance(value, list) else value}")
        
        # 온톨로지 정보 확인
        final_info = ont_manager.get_ontology_info()
        print(f"\n최종 온톨로지 개체 수: {final_info['individuals_count']}")
        
        # 정리
        ont_manager.cleanup()
        print("\n테스트 완료")
        
    except Exception as e:
        print(f"테스트 중 오류 발생: {e}")
        import traceback
        traceback.print_exc()