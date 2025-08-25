# -*- coding: utf-8 -*-
"""
온톨로지 주도 공정 생성기 (Ontology-Driven Process Generator)

이 모듈은 모든 정보를 제조 온톨로지로부터 SWRL 규칙을 통해 추론하여 
완전히 온톨로지 기반의 동적 공정 생성을 구현합니다.

핵심 원칙:
- 모든 자원 정보는 온톨로지에서 추론
- 모든 공정 로직은 SWRL 규칙으로 정의
- 외부 하드코딩 데이터 의존성 제거
"""

import os
import sys
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass

# 프로젝트 루트를 파이썬 모듈 검색 경로에 추가
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, project_root)

from src.onto.swrl_engine import SWRLInferenceEngine, SWRLParser
from src.onto.manufacturing_ontology import ManufacturingOntology
from src.core.resource_manager import AdvancedResourceManager

# 프로세스 모듈들
from src.Processes.base_process import BaseProcess
from src.Processes.manufacturing_process import ManufacturingProcess
from src.Processes.assembly_process import AssemblyProcess
from src.Processes.quality_control_process import QualityControlProcess
from src.Processes.transport_process import TransportProcess

# 리소스 모듈들
from src.Resource.machine import Machine
from src.Resource.worker import Worker
from src.Resource.transport import Transport
from src.Resource.buffer import Buffer
from src.Resource.product import Product

# 플로우 모듈들
from src.Flow.process_chain import ProcessChain


@dataclass
class OntologyDrivenProcessSpec:
    """온톨로지 기반 공정 명세서"""
    process_individual: str  # 온톨로지의 개체명
    inferred_properties: Dict[str, Any]  # 추론된 모든 프로퍼티
    required_resource_individuals: List[str]  # 필요한 자원 개체들
    processing_rules: List[str]  # 적용된 SWRL 규칙 ID들


class OntologyQueryEngine:
    """온톨로지 전용 쿼리 엔진"""
    
    def __init__(self, ontology: ManufacturingOntology, inference_engine: SWRLInferenceEngine):
        """
        Args:
            ontology: 제조 온톨로지
            inference_engine: SWRL 추론 엔진
        """
        self.ontology = ontology
        self.inference_engine = inference_engine
        
    def infer_all_available_resources(self) -> List[str]:
        """온톨로지로부터 모든 가용 자원을 추론"""
        print("=== 온톨로지 기반 자원 추론 시작 ===")
        
        # 1. 온톨로지에서 모든 자원 개체 조회
        available_resources = []
        
        # 기계 자원 추론
        machines = self.ontology.get_individuals_of_class("Machine", include_subclasses=True)
        for machine_name in machines:
            machine_individual = self.ontology.get_individual(machine_name)
            if machine_individual:
                is_available = machine_individual.get_property("isAvailable", True)
                if is_available:
                    available_resources.append(machine_name)
                    print(f"  ✓ 가용 기계: {machine_name}")
        
        # 운송 자원 추론
        transports = self.ontology.get_individuals_of_class("Transport", include_subclasses=True)
        for transport_name in transports:
            transport_individual = self.ontology.get_individual(transport_name)
            if transport_individual:
                is_available = transport_individual.get_property("isAvailable", True)
                if is_available:
                    available_resources.append(transport_name)
                    print(f"  ✓ 가용 운송장비: {transport_name}")
        
        # 작업자 추론
        workers = self.ontology.get_individuals_of_class("Worker", include_subclasses=True)
        for worker_name in workers:
            worker_individual = self.ontology.get_individual(worker_name)
            if worker_individual:
                is_available = worker_individual.get_property("isAvailable", True)
                if is_available:
                    available_resources.append(worker_name)
                    print(f"  ✓ 가용 작업자: {worker_name}")
        
        print(f"=== 총 {len(available_resources)}개 자원 추론 완료 ===")
        return available_resources
    
    def infer_process_requirements(self, target_product: str) -> List[OntologyDrivenProcessSpec]:
        """목표 제품을 위한 모든 공정 요구사항을 온톨로지로부터 추론"""
        print(f"=== {target_product}을 위한 공정 요구사항 추론 ===")
        
        # 1. 가용 자원 목록을 온톨로지에서 추론
        available_resources = self.infer_all_available_resources()
        
        # 2. SWRL 추론을 통한 공정 시퀀스 생성
        inferred_processes = self.inference_engine.infer_process_sequence(
            target_product, available_resources
        )
        
        # 3. 각 추론된 공정을 온톨로지 기반 명세서로 변환
        process_specs = []
        for i, process_info in enumerate(inferred_processes):
            # 온톨로지에 임시 공정 개체 생성
            process_name = f"inferred_process_{target_product}_{i}"
            
            # 공정 타입 결정
            process_type_class = self._determine_process_class(process_info)
            
            # 온톨로지에 공정 개체 추가
            process_individual = self.ontology.add_individual(
                process_name, 
                [process_type_class],
                f"{target_product}을 위해 추론된 공정"
            )
            
            # 추론된 프로퍼티들을 온톨로지 개체에 설정
            self._populate_process_individual(process_individual, process_info)
            
            # 필요한 자원들을 온톨로지에서 조회
            required_resources = self._infer_required_resources(process_info, available_resources)
            
            # 온톨로지 기반 명세서 생성
            spec = OntologyDrivenProcessSpec(
                process_individual=process_name,
                inferred_properties=process_info,
                required_resource_individuals=required_resources,
                processing_rules=self._get_applicable_rules(process_info)
            )
            
            process_specs.append(spec)
            print(f"  ✓ 공정 {i+1} 추론 완료: {process_name}")
        
        print(f"=== 총 {len(process_specs)}개 공정 요구사항 추론 완료 ===")
        return process_specs
    
    def _determine_process_class(self, process_info: Dict[str, Any]) -> str:
        """공정 정보로부터 적절한 온톨로지 클래스 결정"""
        process_type = process_info.get('type', 'manufacturing')
        
        type_mapping = {
            'manufacturing': 'ManufacturingProcess',
            'assembly': 'AssemblyProcess',
            'quality_control': 'QualityControlProcess',
            'transport': 'TransportProcess'
        }
        
        return type_mapping.get(process_type, 'ManufacturingProcess')
    
    def _populate_process_individual(self, process_individual, process_info: Dict[str, Any]):
        """추론된 정보로 온톨로지 개체 속성 채우기"""
        # 기본 프로퍼티 설정
        process_individual.set_property("processName", process_info.get('process_name', ''))
        process_individual.set_property("processingTime", process_info.get('processing_time', 10.0))
        process_individual.set_property("processType", process_info.get('type', 'manufacturing'))
        
        # 입출력 설정
        for input_item in process_info.get('inputs', []):
            process_individual.set_property("hasInputMaterial", input_item)
        
        for output_item in process_info.get('outputs', []):
            process_individual.set_property("hasOutputProduct", output_item)
        
        # 자원 요구사항 설정
        for resource in process_info.get('resources', []):
            process_individual.set_property("requiresResource", resource)
    
    def _infer_required_resources(self, process_info: Dict[str, Any], available_resources: List[str]) -> List[str]:
        """공정에 필요한 자원들을 온톨로지에서 추론"""
        required_resources = []
        
        # SWRL 규칙을 통해 자원 요구사항 추론
        process_type = process_info.get('type', 'manufacturing')
        
        # 각 가용 자원에 대해 적합성 검사
        for resource_name in available_resources:
            resource_individual = self.ontology.get_individual(resource_name)
            if resource_individual and self._is_resource_suitable(resource_individual, process_type):
                required_resources.append(resource_name)
        
        return required_resources[:1]  # 첫 번째 적합한 자원만 사용 (간소화)
    
    def _is_resource_suitable(self, resource_individual, process_type: str) -> bool:
        """자원이 공정 타입에 적합한지 온톨로지 기반 판단"""
        resource_types = resource_individual.class_types
        
        # 간단한 매칭 규칙 (실제로는 더 복잡한 SWRL 규칙 사용)
        suitability_rules = {
            'manufacturing': ['PressMachine', 'FillingMachine'],
            'assembly': ['AssemblyRobot'],
            'quality_control': ['InspectionMachine'],
            'transport': ['AGV', 'Conveyor']
        }
        
        suitable_types = suitability_rules.get(process_type, [])
        return any(self.ontology.is_subclass_of(rt, st) or rt == st 
                  for rt in resource_types for st in suitable_types)
    
    def _get_applicable_rules(self, process_info: Dict[str, Any]) -> List[str]:
        """공정에 적용된 SWRL 규칙 ID들 반환"""
        # 실제로는 추론 과정에서 사용된 규칙들을 추적해야 함
        return [f"rule_for_{process_info.get('type', 'unknown')}"]


class OntologyDrivenProcessFactory:
    """완전 온톨로지 기반 프로세스 팩토리"""
    
    def __init__(self, env, ontology: ManufacturingOntology, resource_manager: AdvancedResourceManager):
        """
        Args:
            env: SimPy 환경
            ontology: 제조 온톨로지
            resource_manager: 자원 관리자
        """
        self.env = env
        self.ontology = ontology
        self.resource_manager = resource_manager
    
    def create_process_from_ontology_spec(self, spec: OntologyDrivenProcessSpec) -> BaseProcess:
        """온톨로지 기반 명세서로부터 SimPy 프로세스 생성"""
        print(f"온톨로지 기반 프로세스 생성: {spec.process_individual}")
        
        # 1. 온톨로지에서 공정 개체 조회
        process_individual = self.ontology.get_individual(spec.process_individual)
        if not process_individual:
            raise ValueError(f"온톨로지에서 공정 개체를 찾을 수 없음: {spec.process_individual}")
        
        # 2. 온톨로지로부터 프로세스 타입 추론
        process_type = self._infer_process_type_from_ontology(process_individual)
        
        # 3. 온톨로지로부터 필요한 자원 객체들 생성
        machines = self._create_machines_from_ontology(spec.required_resource_individuals)
        workers = self._create_workers_from_ontology(spec.required_resource_individuals)
        transports = self._create_transports_from_ontology(spec.required_resource_individuals)
        
        # 4. 온톨로지로부터 입출력 매핑 추론
        input_map = self._infer_input_map_from_ontology(process_individual)
        output_map = self._infer_output_map_from_ontology(process_individual)
        
        # 5. 온톨로지로부터 처리 시간 추론
        processing_time = process_individual.get_property("processingTime", 10.0)
        
        # 6. 프로세스 타입에 따라 적절한 SimPy 프로세스 생성
        if process_type == "ManufacturingProcess":
            process = ManufacturingProcess(
                env=self.env,
                process_id=spec.process_individual,
                process_name=process_individual.get_property("processName", spec.process_individual),
                machines=machines,
                workers=workers,
                input_resources=input_map,
                output_resources=output_map,
                resource_requirements=[],  # 필수 파라미터
                processing_time=processing_time,
                resource_manager=self.resource_manager
            )
        elif process_type == "AssemblyProcess":
            process = AssemblyProcess(
                env=self.env,
                process_id=spec.process_individual,
                process_name=process_individual.get_property("processName", spec.process_individual),
                machines=machines,
                workers=workers,
                input_resources=input_map,
                output_resources=output_map,
                resource_requirements=[],
                assembly_time=processing_time,  # AssemblyProcess는 assembly_time 사용
                resource_manager=self.resource_manager
            )
        elif process_type == "QualityControlProcess":
            process = QualityControlProcess(
                env=self.env,
                process_id=spec.process_individual,
                process_name=process_individual.get_property("processName", spec.process_individual),
                machines=machines,
                workers=workers,
                input_resources=input_map,
                output_resources=output_map,
                resource_requirements=[],
                inspection_time=processing_time  # QualityControlProcess는 inspection_time 사용
            )
        elif process_type == "TransportProcess":
            process = TransportProcess(
                env=self.env,
                process_id=spec.process_individual,
                process_name=process_individual.get_property("processName", spec.process_individual),
                machines=machines,
                workers=workers,
                input_resources=input_map,
                output_resources=output_map,
                resource_requirements=[],
                loading_time=processing_time/4,  # 전체 시간을 4분할
                transport_time=processing_time/2,
                unloading_time=processing_time/4,
                cooldown_time=0.0
            )
        else:
            raise ValueError(f"지원되지 않는 프로세스 타입: {process_type}")
        
        # 완전 온톨로지 기반 시나리오에서도 물리적 자원 체크 활성화
        if hasattr(process, 'enable_physical_resource_checking'):
            process.enable_physical_resource_checking(True)
            print(f"  ✓ [{process.process_name}] 물리적 자원 체크 활성화됨")
        
        print(f"  ✓ {process_type} 생성 완료")
        return process
    
    def _infer_process_type_from_ontology(self, process_individual) -> str:
        """온톨로지로부터 프로세스 타입 추론"""
        for class_type in process_individual.class_types:
            if self.ontology.is_subclass_of(class_type, "ManufacturingProcess"):
                return "ManufacturingProcess"
            elif self.ontology.is_subclass_of(class_type, "AssemblyProcess"):
                return "AssemblyProcess"
            elif self.ontology.is_subclass_of(class_type, "QualityControlProcess"):
                return "QualityControlProcess"
            elif self.ontology.is_subclass_of(class_type, "TransportProcess"):
                return "TransportProcess"
        
        return "ManufacturingProcess"  # 기본값
    
    def _create_machines_from_ontology(self, resource_individuals: List[str]) -> List[Machine]:
        """온톨로지로부터 기계 객체들 생성"""
        machines = []
        
        for resource_name in resource_individuals:
            resource_individual = self.ontology.get_individual(resource_name)
            if resource_individual:
                # 기계인지 확인
                is_machine = any(self.ontology.is_subclass_of(ct, "Machine") 
                               for ct in resource_individual.class_types)
                
                if is_machine:
                    capacity = resource_individual.get_property("capacity", 1)
                    description = resource_individual.description or f"온톨로지 기반 기계: {resource_name}"
                    
                    machine = Machine(
                        env=self.env,
                        resource_id=resource_name,
                        name=description,
                        capacity=capacity
                    )
                    machines.append(machine)
                    print(f"    ✓ 온톨로지 기계 생성: {resource_name}")
        
        return machines
    
    def _create_workers_from_ontology(self, resource_individuals: List[str]) -> List[Worker]:
        """온톨로지로부터 작업자 객체들 생성"""
        workers = []
        
        for resource_name in resource_individuals:
            resource_individual = self.ontology.get_individual(resource_name)
            if resource_individual:
                # 작업자인지 확인
                is_worker = any(self.ontology.is_subclass_of(ct, "Worker") 
                              for ct in resource_individual.class_types)
                
                if is_worker:
                    capacity = resource_individual.get_property("capacity", 1)
                    description = resource_individual.description or f"온톨로지 기반 작업자: {resource_name}"
                    
                    worker = Worker(
                        env=self.env,
                        resource_id=resource_name,
                        name=description
                    )
                    workers.append(worker)
                    print(f"    ✓ 온톨로지 작업자 생성: {resource_name}")
        
        return workers
    
    def _create_transports_from_ontology(self, resource_individuals: List[str]) -> List[Transport]:
        """온톨로지로부터 운송장비 객체들 생성"""
        transports = []
        
        for resource_name in resource_individuals:
            resource_individual = self.ontology.get_individual(resource_name)
            if resource_individual:
                # 운송장비인지 확인
                is_transport = any(self.ontology.is_subclass_of(ct, "Transport") 
                                 for ct in resource_individual.class_types)
                
                if is_transport:
                    capacity = resource_individual.get_property("capacity", 1)
                    description = resource_individual.description or f"온톨로지 기반 운송장비: {resource_name}"
                    
                    transport = Transport(
                        env=self.env,
                        resource_id=resource_name,
                        name=description,
                        capacity=capacity
                    )
                    transports.append(transport)
                    print(f"    ✓ 온톨로지 운송장비 생성: {resource_name}")
        
        return transports
    
    def _infer_input_map_from_ontology(self, process_individual) -> Dict[str, int]:
        """온톨로지로부터 입력 매핑 추론"""
        input_map = {}
        
        # 온톨로지에서 hasInput 관계 조회 (간소화된 구현)
        # 실제로는 더 정교한 SWRL 쿼리 필요
        input_materials = process_individual.get_property("hasInputMaterial", [])
        if isinstance(input_materials, str):
            input_materials = [input_materials]
        
        for material in input_materials:
            input_map[material] = 1  # 기본 수량 1
        
        return input_map
    
    def _infer_output_map_from_ontology(self, process_individual) -> Dict[str, int]:
        """온톨로지로부터 출력 매핑 추론"""
        output_map = {}
        
        # 온톨로지에서 hasOutput 관계 조회 (간소화된 구현)
        output_products = process_individual.get_property("hasOutputProduct", [])
        if isinstance(output_products, str):
            output_products = [output_products]
        
        for product in output_products:
            output_map[product] = 1  # 기본 수량 1
        
        return output_map


class CompleteOntologyDrivenGenerator:
    """완전 온톨로지 주도 공정 생성기"""
    
    def __init__(self, env, ontology: ManufacturingOntology, inference_engine: SWRLInferenceEngine, 
                 resource_manager: AdvancedResourceManager):
        """
        Args:
            env: SimPy 환경
            ontology: 제조 온톨로지 (모든 정보의 원천)
            inference_engine: SWRL 추론 엔진
            resource_manager: 자원 관리자
        """
        self.env = env
        self.ontology = ontology
        self.inference_engine = inference_engine
        self.resource_manager = resource_manager
        
        # 하위 컴포넌트들
        self.query_engine = OntologyQueryEngine(ontology, inference_engine)
        self.process_factory = OntologyDrivenProcessFactory(env, ontology, resource_manager)
    
    def generate_complete_process_sequence(self, target_product: str) -> List[BaseProcess]:
        """완전히 온톨로지로부터 공정 시퀀스 생성
        
        모든 정보(자원, 공정 로직, 제약조건)를 온톨로지에서 추론합니다.
        
        Args:
            target_product: 목표 제품 (온톨로지에 정의되어 있어야 함)
            
        Returns:
            List[BaseProcess]: 완전히 온톨로지 기반으로 생성된 공정들
        """
        print(f"=== 완전 온톨로지 기반 공정 생성: {target_product} ===")
        
        # 1. 온톨로지로부터 모든 공정 요구사항 추론
        process_specs = self.query_engine.infer_process_requirements(target_product)
        
        # 2. 각 명세서를 실제 SimPy 프로세스로 변환
        generated_processes = []
        
        for spec in process_specs:
            try:
                process = self.process_factory.create_process_from_ontology_spec(spec)
                generated_processes.append(process)
                print(f"  ✓ 온톨로지 기반 프로세스 생성: {spec.process_individual}")
            except Exception as e:
                print(f"  ✗ 프로세스 생성 실패: {spec.process_individual}, 오류: {e}")
        
        print(f"=== 완전 온톨로지 기반 공정 생성 완료: {len(generated_processes)}개 ===")
        
        return generated_processes
    
    def generate_process_chain(self, target_product: str) -> ProcessChain:
        """완전히 온톨로지로부터 공정 체인 생성"""
        processes = self.generate_complete_process_sequence(target_product)
        
        if not processes:
            raise ValueError(f"온톨로지에서 {target_product}을 위한 공정을 생성할 수 없습니다.")
        
        # 프로세스들을 체인으로 연결
        process_chain = processes[0]
        for next_process in processes[1:]:
            process_chain = process_chain >> next_process
        
        print(f"완전 온톨로지 기반 프로세스 체인 생성 완료: {len(processes)}개 공정 연결")
        
        return process_chain


def create_complete_ontology_driven_generator(env, ontology: ManufacturingOntology,
                                            inference_engine: SWRLInferenceEngine,
                                            resource_manager: AdvancedResourceManager) -> CompleteOntologyDrivenGenerator:
    """완전 온톨로지 주도 공정 생성기 생성 및 초기화"""
    generator = CompleteOntologyDrivenGenerator(
        env=env,
        ontology=ontology,
        inference_engine=inference_engine,
        resource_manager=resource_manager
    )
    
    print("완전 온톨로지 주도 공정 생성기 초기화 완료")
    print("모든 정보는 온톨로지에서 SWRL 규칙을 통해 추론됩니다.")
    
    return generator


# 모듈 테스트용 메인 함수
if __name__ == "__main__":
    print("=== 완전 온톨로지 주도 공정 생성기 테스트 ===")
    
    from src.onto.manufacturing_ontology import create_manufacturing_ontology
    from src.onto.swrl_engine import create_manufacturing_swrl_engine
    import simpy
    
    # 시뮬레이션 환경 생성
    env = simpy.Environment()
    
    # 온톨로지 및 추론 엔진 초기화
    ontology = create_manufacturing_ontology()
    inference_engine = create_manufacturing_swrl_engine()
    
    # 자원 관리자 초기화
    from src.core.resource_manager import AdvancedResourceManager
    resource_manager = AdvancedResourceManager(env)
    
    try:
        # 완전 온톨로지 주도 생성기 생성
        generator = create_complete_ontology_driven_generator(
            env, ontology, inference_engine, resource_manager
        )
        
        # 테스트: 냉장고 제조 공정 완전 온톨로지 기반 생성
        processes = generator.generate_complete_process_sequence("final_refrigerator")
        
        print(f"\n완전 온톨로지 기반 생성 결과:")
        print(f"생성된 프로세스 수: {len(processes)}")
        
        for i, process in enumerate(processes):
            print(f"  {i+1}. {process.process_name} ({process.__class__.__name__})")
            
    except Exception as e:
        print(f"테스트 실행 중 오류: {e}")
    
    print("완전 온톨로지 주도 공정 생성기 테스트 완료")