# -*- coding: utf-8 -*-
"""
동적 공정 생성기 (Dynamic Process Generator)

이 모듈은 SWRL 추론 결과와 제조 온톨로지를 기반으로 실제 SimPy 프로세스 객체들을 
동적으로 생성하는 기능을 제공합니다.

주요 기능:
- SWRL 추론 결과를 SimPy 프로세스로 변환
- 온톨로지 기반 자원 매핑 및 할당
- 동적 공정 체인 구성
- 기존 BaseProcess 계층구조와의 통합
"""

import os
import sys
from typing import Dict, List, Optional, Any, Type, Union
from dataclasses import dataclass
from enum import Enum

# 프로젝트 루트를 파이썬 모듈 검색 경로에 추가
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, project_root)

# 필요한 모듈 임포트
from src.onto.swrl_engine import SWRLInferenceEngine, SWRLRule
from src.onto.manufacturing_ontology import ManufacturingOntology, OntologyIndividual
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


class ProcessType(Enum):
    """동적 생성 가능한 프로세스 타입"""
    MANUFACTURING = "manufacturing"
    ASSEMBLY = "assembly"
    QUALITY_CONTROL = "quality_control"
    TRANSPORT = "transport"


@dataclass
class ProcessSpecification:
    """동적 생성할 프로세스의 명세서"""
    process_id: str
    process_name: str
    process_type: ProcessType
    inputs: Dict[str, int] = None  # {제품명: 수량}
    outputs: Dict[str, int] = None  # {제품명: 수량}
    required_machines: List[str] = None
    required_workers: List[str] = None
    required_transports: List[str] = None
    processing_time: float = 10.0
    setup_time: float = 0.0
    buffer_mappings: List[Dict[str, Any]] = None
    description: str = ""
    
    def __post_init__(self):
        """초기화 후 기본값 설정"""
        if self.inputs is None:
            self.inputs = {}
        if self.outputs is None:
            self.outputs = {}
        if self.required_machines is None:
            self.required_machines = []
        if self.required_workers is None:
            self.required_workers = []
        if self.required_transports is None:
            self.required_transports = []
        if self.buffer_mappings is None:
            self.buffer_mappings = []


class ProcessFactory:
    """프로세스 팩토리 클래스 - 명세서에 따라 실제 프로세스 객체 생성"""
    
    def __init__(self, env, resource_manager: AdvancedResourceManager, 
                 all_resources: Dict[str, Any]):
        """
        Args:
            env: SimPy 환경
            resource_manager: 자원 관리자
            all_resources: scenario_resources에서 생성된 모든 자원 딕셔너리
        """
        self.env = env
        self.resource_manager = resource_manager
        self.all_resources = all_resources
        
        # 프로세스 타입별 생성 함수 매핑
        self.process_creators = {
            ProcessType.MANUFACTURING: self._create_manufacturing_process,
            ProcessType.ASSEMBLY: self._create_assembly_process,
            ProcessType.QUALITY_CONTROL: self._create_quality_control_process,
            ProcessType.TRANSPORT: self._create_transport_process
        }
    
    def create_process(self, spec: ProcessSpecification) -> BaseProcess:
        """프로세스 명세서에 따라 실제 프로세스 객체 생성
        
        Args:
            spec: 프로세스 명세서
            
        Returns:
            BaseProcess: 생성된 프로세스 객체
        """
        creator_func = self.process_creators.get(spec.process_type)
        if not creator_func:
            raise ValueError(f"지원되지 않는 프로세스 타입: {spec.process_type}")
        
        print(f"동적 프로세스 생성 중: {spec.process_name} ({spec.process_type.value})")
        
        process = creator_func(spec)
        
        # 공통 설정 적용 - 물리적 자원 체크 활성화
        if hasattr(process, 'enable_physical_resource_checking'):
            process.enable_physical_resource_checking(True)
        
        return process
    
    def _create_manufacturing_process(self, spec: ProcessSpecification) -> ManufacturingProcess:
        """제조 공정 생성"""
        # 필요한 기계들 찾기
        machines = self._resolve_machines(spec.required_machines)
        workers = self._resolve_workers(spec.required_workers)
        
        process = ManufacturingProcess(
            env=self.env,
            id=spec.process_id,
            name=spec.process_name,
            machines=machines,
            workers=workers,
            input_map=spec.inputs,
            output_map=spec.outputs,
            buffer_mappings=[],
            processing_time=spec.processing_time,
            resource_manager=self.resource_manager
        )
        
        # 버퍼 매핑 적용
        self._apply_buffer_mappings(process, spec)
        
        return process
    
    def _create_assembly_process(self, spec: ProcessSpecification) -> AssemblyProcess:
        """조립 공정 생성"""
        machines = self._resolve_machines(spec.required_machines)
        workers = self._resolve_workers(spec.required_workers)
        
        process = AssemblyProcess(
            env=self.env,
            id=spec.process_id,
            name=spec.process_name,
            machines=machines,
            workers=workers,
            input_map=spec.inputs,
            output_map=spec.outputs,
            buffer_mappings=[],
            processing_time=spec.processing_time,
            resource_manager=self.resource_manager
        )
        
        self._apply_buffer_mappings(process, spec)
        return process
    
    def _create_quality_control_process(self, spec: ProcessSpecification) -> QualityControlProcess:
        """품질관리 공정 생성"""
        machines = self._resolve_machines(spec.required_machines)
        workers = self._resolve_workers(spec.required_workers)
        
        process = QualityControlProcess(
            env=self.env,
            id=spec.process_id,
            name=spec.process_name,
            machines=machines,
            workers=workers,
            input_map=spec.inputs,
            output_map=spec.outputs,
            buffer_mappings=[],
            processing_time=spec.processing_time
        )
        
        self._apply_buffer_mappings(process, spec)
        return process
    
    def _create_transport_process(self, spec: ProcessSpecification) -> TransportProcess:
        """운송 공정 생성"""
        transports = self._resolve_transports(spec.required_transports)
        
        process = TransportProcess(
            env=self.env,
            id=spec.process_id,
            name=spec.process_name,
            transports=transports,
            required_resources=[],
            input_map=spec.inputs,
            output_map=spec.outputs,
            buffer_mappings=[],
            loading_time=1.0,
            transport_time=spec.processing_time,
            unloading_time=1.0,
            cooldown_time=0.5
        )
        
        return process
    
    def _resolve_machines(self, machine_names: List[str]) -> List[Machine]:
        """기계 이름 목록을 실제 Machine 객체로 변환"""
        machines = []
        machine_resources = self.all_resources.get('machines', {})
        
        for name in machine_names:
            # 다양한 카테고리에서 기계 찾기
            machine = None
            for category, machine_dict in machine_resources.items():
                if isinstance(machine_dict, dict):
                    machine = machine_dict.get(name)
                    if machine:
                        break
                elif isinstance(machine_dict, list):
                    # 리스트에서 찾기
                    for m in machine_dict:
                        if hasattr(m, 'name') and m.name == name:
                            machine = m
                            break
                    if machine:
                        break
            
            if machine:
                machines.append(machine)
            else:
                print(f"경고: 기계 '{name}'을 찾을 수 없습니다. 기본 기계로 대체합니다.")
                # 기본 기계 생성
                default_machine = Machine(name, f"동적생성_{name}", 1)
                machines.append(default_machine)
        
        return machines
    
    def _resolve_workers(self, worker_names: List[str]) -> List[Worker]:
        """작업자 이름 목록을 실제 Worker 객체로 변환"""
        workers = []
        # 현재 시나리오에는 작업자가 없으므로 빈 리스트 반환
        # 필요시 all_resources에서 작업자 정보를 찾는 로직 추가
        return workers
    
    def _resolve_transports(self, transport_names: List[str]) -> List[Transport]:
        """운송장비 이름 목록을 실제 Transport 객체로 변환"""
        transports = []
        transport_resources = self.all_resources.get('transports', {})
        
        for name in transport_names:
            # 다양한 카테고리에서 운송장비 찾기
            transport = None
            for category, transport_dict in transport_resources.items():
                if isinstance(transport_dict, dict):
                    transport = transport_dict.get(name)
                    if transport:
                        break
                elif isinstance(transport_dict, list):
                    for t in transport_dict:
                        if hasattr(t, 'name') and t.name == name:
                            transport = t
                            break
                    if transport:
                        break
            
            if transport:
                transports.append(transport)
            else:
                print(f"경고: 운송장비 '{name}'을 찾을 수 없습니다.")
        
        return transports
    
    def _apply_buffer_mappings(self, process: BaseProcess, spec: ProcessSpecification):
        """버퍼 매핑 적용"""
        # 입력 버퍼 매핑
        buffers = self.all_resources.get('buffers', {})
        intermediate_buffers = buffers.get('intermediate_buffers', {})
        
        # 기본적으로 입력/출력에 따라 버퍼 매핑 시도
        for input_product, quantity in spec.inputs.items():
            # 해당 제품을 위한 버퍼 찾기 (임시 로직)
            if hasattr(process, 'add_input_buffer_mapping'):
                # 간단한 매핑 로직 - 실제로는 더 정교한 로직 필요
                pass
        
        for output_product, quantity in spec.outputs.items():
            # 해당 제품을 위한 출력 버퍼 찾기 (임시 로직)  
            if hasattr(process, 'add_output_buffer_mapping'):
                pass


class DynamicProcessGenerator:
    """동적 공정 생성기 메인 클래스"""
    
    def __init__(self, env, ontology: ManufacturingOntology, 
                 inference_engine: SWRLInferenceEngine,
                 resource_manager: AdvancedResourceManager,
                 all_resources: Dict[str, Any]):
        """
        Args:
            env: SimPy 환경
            ontology: 제조 온톨로지
            inference_engine: SWRL 추론 엔진
            resource_manager: 자원 관리자
            all_resources: 모든 시나리오 자원
        """
        self.env = env
        self.ontology = ontology
        self.inference_engine = inference_engine
        self.resource_manager = resource_manager
        self.all_resources = all_resources
        
        # 프로세스 팩토리 초기화
        self.process_factory = ProcessFactory(env, resource_manager, all_resources)
        
        # 생성된 프로세스들 추적
        self.generated_processes: Dict[str, BaseProcess] = {}
        
    def generate_process_sequence(self, target_product: str, 
                                available_resources: List[str]) -> List[BaseProcess]:
        """목표 제품을 위한 공정 시퀀스 동적 생성
        
        Args:
            target_product: 목표 제품명
            available_resources: 가용 자원 목록
            
        Returns:
            List[BaseProcess]: 생성된 공정 시퀀스
        """
        print(f"=== 동적 공정 생성 시작: {target_product} ===")
        
        # 1. SWRL 추론을 통해 공정 정보 추출
        inferred_processes = self.inference_engine.infer_process_sequence(
            target_product, available_resources
        )
        
        # 2. 추론 결과를 프로세스 명세서로 변환
        process_specs = self._convert_to_specifications(inferred_processes)
        
        # 3. 온톨로지를 참조하여 명세서 보완
        enhanced_specs = self._enhance_specifications_with_ontology(process_specs)
        
        # 4. 실제 SimPy 프로세스 객체들 생성
        generated_processes = []
        for spec in enhanced_specs:
            try:
                process = self.process_factory.create_process(spec)
                generated_processes.append(process)
                self.generated_processes[spec.process_id] = process
                
                print(f"  ✓ {spec.process_name} 생성 완료")
                
            except Exception as e:
                print(f"  ✗ {spec.process_name} 생성 실패: {e}")
        
        print(f"=== 총 {len(generated_processes)}개 공정 생성 완료 ===")
        
        return generated_processes
    
    def generate_process_chain(self, target_product: str, 
                              available_resources: List[str]) -> ProcessChain:
        """동적 공정 체인 생성
        
        Args:
            target_product: 목표 제품명
            available_resources: 가용 자원 목록
            
        Returns:
            ProcessChain: 생성된 프로세스 체인
        """
        processes = self.generate_process_sequence(target_product, available_resources)
        
        if not processes:
            raise ValueError(f"{target_product}을 위한 공정을 생성할 수 없습니다.")
        
        # 프로세스들을 체인으로 연결
        process_chain = processes[0]
        for next_process in processes[1:]:
            process_chain = process_chain >> next_process
        
        print(f"동적 프로세스 체인 생성 완료: {len(processes)}개 공정 연결")
        
        return process_chain
    
    def _convert_to_specifications(self, inferred_processes: List[Dict[str, Any]]) -> List[ProcessSpecification]:
        """SWRL 추론 결과를 프로세스 명세서로 변환"""
        specifications = []
        
        for process_info in inferred_processes:
            # 프로세스 타입 결정
            process_type_str = process_info.get('type', 'manufacturing')
            try:
                process_type = ProcessType(process_type_str)
            except ValueError:
                process_type = ProcessType.MANUFACTURING
            
            # 입출력 정보 변환
            inputs = {}
            for input_item in process_info.get('inputs', []):
                inputs[input_item] = 1  # 기본 수량 1
            
            outputs = {}
            for output_item in process_info.get('outputs', []):
                outputs[output_item] = 1  # 기본 수량 1
            
            # 명세서 생성
            spec = ProcessSpecification(
                process_id=f"DYNAMIC_P_{process_info.get('sequence_id', 0)}",
                process_name=process_info.get('process_name', f"동적공정_{process_info.get('sequence_id', 0)}"),
                process_type=process_type,
                inputs=inputs,
                outputs=outputs,
                required_machines=process_info.get('resources', []),
                processing_time=process_info.get('processing_time', 10.0),
                description=process_info.get('description', "동적 생성된 공정")
            )
            
            specifications.append(spec)
        
        return specifications
    
    def _enhance_specifications_with_ontology(self, specs: List[ProcessSpecification]) -> List[ProcessSpecification]:
        """온톨로지 정보를 사용하여 명세서 보완"""
        enhanced_specs = []
        
        for spec in specs:
            enhanced_spec = self._enhance_single_specification(spec)
            enhanced_specs.append(enhanced_spec)
        
        return enhanced_specs
    
    def _enhance_single_specification(self, spec: ProcessSpecification) -> ProcessSpecification:
        """단일 명세서를 온톨로지 정보로 보완"""
        # 프로세스 타입에 따른 적절한 자원 매핑
        if spec.process_type == ProcessType.MANUFACTURING:
            # 제조 공정에 적합한 기계 찾기
            if not spec.required_machines:
                # 입력 제품에 따라 적절한 기계 추론
                for input_product in spec.inputs.keys():
                    suitable_machines = self._find_suitable_machines_for_product(input_product)
                    spec.required_machines.extend(suitable_machines)
        
        elif spec.process_type == ProcessType.ASSEMBLY:
            # 조립 공정에는 조립 로봇 할당
            if not spec.required_machines:
                assembly_robots = self._find_assembly_robots()
                spec.required_machines.extend(assembly_robots[:1])  # 첫 번째 로봇 사용
        
        # 온톨로지에서 추가 정보 조회하여 보완
        # (현재는 기본적인 매핑만 구현, 향후 온톨로지 쿼리로 확장 가능)
        
        return spec
    
    def _find_suitable_machines_for_product(self, product_name: str) -> List[str]:
        """제품에 적합한 기계들 찾기"""
        # 제품명에 따른 기계 매핑 (간단한 룰 기반)
        machine_mapping = {
            'side_panel': ['press_machine_1'],
            'back_panel': ['press_machine_2'], 
            'top_cover': ['press_machine_3'],
            'top_support': ['press_machine_4'],
            'door_shell': ['assembly_robot_1', 'filling_machine_1'],
            'final_refrigerator': ['assembly_robot_1', 'inspection_machine_1']
        }
        
        return machine_mapping.get(product_name, ['press_machine_1'])
    
    def _find_assembly_robots(self) -> List[str]:
        """조립 로봇들 찾기"""
        # all_resources에서 조립 로봇들 찾기
        machines = self.all_resources.get('machines', {})
        assembly_robots = machines.get('assembly_robots', [])
        
        robot_names = []
        for robot in assembly_robots:
            if hasattr(robot, 'name'):
                robot_names.append(robot.name)
        
        return robot_names if robot_names else ['assembly_robot_1']
    
    def create_swrl_based_scenario_processes(self, target_products: List[str],
                                           available_resources: List[str]) -> Dict[str, List[BaseProcess]]:
        """SWRL 기반으로 여러 제품에 대한 공정들 생성
        
        Args:
            target_products: 목표 제품들 리스트
            available_resources: 가용 자원들
            
        Returns:
            Dict[str, List[BaseProcess]]: 제품별 공정 시퀀스들
        """
        scenario_processes = {}
        
        print(f"=== SWRL 기반 시나리오 공정 생성 시작 ===")
        print(f"목표 제품들: {target_products}")
        print(f"가용 자원들: {len(available_resources)}개")
        
        for product in target_products:
            try:
                processes = self.generate_process_sequence(product, available_resources)
                scenario_processes[product] = processes
                print(f"  ✓ {product}: {len(processes)}개 공정 생성")
            except Exception as e:
                print(f"  ✗ {product}: 공정 생성 실패 - {e}")
                scenario_processes[product] = []
        
        print(f"=== SWRL 기반 시나리오 공정 생성 완료 ===")
        
        return scenario_processes
    
    def get_generated_process(self, process_id: str) -> Optional[BaseProcess]:
        """생성된 프로세스 조회"""
        return self.generated_processes.get(process_id)
    
    def get_all_generated_processes(self) -> Dict[str, BaseProcess]:
        """생성된 모든 프로세스들 조회"""
        return self.generated_processes.copy()


def create_dynamic_process_generator(env, ontology: ManufacturingOntology,
                                   inference_engine: SWRLInferenceEngine,
                                   resource_manager: AdvancedResourceManager,
                                   all_resources: Dict[str, Any]) -> DynamicProcessGenerator:
    """동적 공정 생성기 생성 및 초기화"""
    generator = DynamicProcessGenerator(
        env=env,
        ontology=ontology,
        inference_engine=inference_engine,
        resource_manager=resource_manager,
        all_resources=all_resources
    )
    
    print("동적 공정 생성기 초기화 완료")
    
    return generator


# 모듈 테스트용 메인 함수
if __name__ == "__main__":
    print("=== 동적 공정 생성기 테스트 ===")
    
    # 시뮬레이션 환경 생성
    import simpy
    env = simpy.Environment()
    
    # 기본 자원들 생성 (테스트용)
    test_resources = {
        'machines': {
            'press_machines': [Machine('press_machine_1', '프레스1', 1)],
            'assembly_robots': [Machine('assembly_robot_1', '조립로봇1', 1)]
        },
        'transports': {
            'agvs': [Transport('agv_1', 'AGV1', 1)]
        },
        'buffers': {
            'intermediate_buffers': {}
        }
    }
    
    # 테스트용 프로세스 명세서 생성
    test_spec = ProcessSpecification(
        process_id="TEST_P_1",
        process_name="테스트_제조공정",
        process_type=ProcessType.MANUFACTURING,
        inputs={"raw_material": 1},
        outputs={"semi_product": 1},
        required_machines=["press_machine_1"],
        processing_time=15.0
    )
    
    # 자원 관리자 생성 (테스트용)
    from src.core.resource_manager import AdvancedResourceManager
    resource_manager = AdvancedResourceManager(env)
    
    # 프로세스 팩토리 테스트
    try:
        factory = ProcessFactory(env, resource_manager, test_resources)
        process = factory.create_process(test_spec)
        print(f"테스트 프로세스 생성 성공: {process.process_name}")
    except Exception as e:
        print(f"테스트 프로세스 생성 실패: {e}")