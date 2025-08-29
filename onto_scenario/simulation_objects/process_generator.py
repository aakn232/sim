# -*- coding: utf-8 -*-
"""
프로세스 객체 생성기

파싱된 프로세스 정보를 바탕으로 시뮬레이션에서 사용할 프로세스 객체들을 자동 생성합니다.
"""

import sys
import os
from typing import Dict, List, Any, Optional

# 프로젝트 루트를 모듈 경로에 추가
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, project_root)

import simpy
from src.Processes.manufacturing_process import ManufacturingProcess
from src.Processes.assembly_process import AssemblyProcess
from src.Processes.transport_process import TransportProcess
from src.Processes.quality_control_process import QualityControlProcess
from src.Processes.base_process import BaseProcess
from src.Resource.resource_base import ResourceRequirement, ResourceType
from src.Flow.process_chain import ProcessChain
from src.Flow.multi_group_flow import MultiProcessGroup


class ProcessObjectGenerator:
    """
    파싱된 프로세스 데이터를 기반으로 시뮬레이션 프로세스 객체를 자동 생성하는 클래스
    """
    
    def __init__(self, env: simpy.Environment, resource_objects: Dict[str, Any]):
        """
        생성기 초기화
        
        Args:
            env: SimPy 시뮬레이션 환경
            resource_objects: 이미 생성된 리소스 객체들 (resource_id -> resource_object 매핑)
        """
        self.env = env
        self.resource_objects = resource_objects
        self.process_factory = ProcessFactory()
        self.created_processes = {}  # process_id -> process_object 매핑
        
    def generate_all_processes(self, processes_data: List[Dict[str, Any]]) -> Dict[str, BaseProcess]:
        """
        모든 프로세스 데이터를 처리하여 시뮬레이션 객체로 변환
        
        Args:
            processes_data: 파싱된 프로세스 데이터 리스트
            
        Returns:
            Dict[str, BaseProcess]: 생성된 프로세스 객체들 (process_id -> process_object)
        """
        self.created_processes = {}
        
        print(f"⚙️ 프로세스 객체 생성 시작: {len(processes_data)}개 프로세스")
        
        for process_data in processes_data:
            try:
                process_obj = self.generate_single_process(process_data)
                if process_obj:
                    self.created_processes[process_data['process_id']] = process_obj
                    print(f"✓ 프로세스 생성 완료: {process_data['process_id']} ({process_data['process_type']})")
                    
            except Exception as e:
                print(f"❌ 프로세스 생성 실패 - {process_data.get('process_id', 'Unknown')}: {e}")
                continue
        
        print(f"🎯 프로세스 객체 생성 완료: {len(self.created_processes)}개 생성")
        return self.created_processes
        
    def generate_single_process(self, process_data: Dict[str, Any]) -> Optional[BaseProcess]:
        """
        단일 프로세스 데이터를 시뮬레이션 객체로 변환
        
        Args:
            process_data: 단일 프로세스 데이터
            
        Returns:
            BaseProcess: 생성된 프로세스 객체 또는 None
        """
        process_type = process_data.get('process_type')
        if not process_type:
            raise ValueError("process_type이 지정되지 않았습니다.")
            
        return self.process_factory.create_process(self.env, process_type, process_data, self.resource_objects)
    
    def get_process(self, process_id: str) -> Optional[BaseProcess]:
        """
        생성된 프로세스를 ID로 조회
        
        Args:
            process_id: 조회할 프로세스 ID
            
        Returns:
            BaseProcess: 해당 프로세스 객체 또는 None
        """
        return self.created_processes.get(process_id)
    
    def get_processes_by_type(self, process_type: str) -> List[BaseProcess]:
        """
        특정 타입의 프로세스들을 모두 조회
        
        Args:
            process_type: 조회할 프로세스 타입
            
        Returns:
            List[BaseProcess]: 해당 타입의 프로세스 객체 리스트
        """
        return [
            process for process in self.created_processes.values()
            if hasattr(process, 'process_type') and process.process_type == process_type
        ]
    
    def get_summary(self) -> Dict[str, Any]:
        """
        생성된 프로세스들의 요약 정보 반환
        
        Returns:
            Dict[str, Any]: 요약 정보
        """
        process_types = {}
        for process in self.created_processes.values():
            # process_type 속성이 있으면 사용, 없으면 클래스 이름 사용
            if hasattr(process, 'process_type'):
                ptype = process.process_type
            else:
                ptype = type(process).__name__
                
            process_types[ptype] = process_types.get(ptype, 0) + 1
        
        return {
            'total_processes': len(self.created_processes),
            'process_types': process_types,
            'process_ids': list(self.created_processes.keys())
        }


class ProcessFactory:
    """
    프로세스 타입에 따라 적절한 프로세스 객체를 생성하는 팩토리 클래스
    """
    
    def __init__(self):
        """팩토리 초기화"""
        self.builders = {
            'manufacturing': self._build_manufacturing_process,
            'assembly': self._build_assembly_process,
            'transport': self._build_transport_process,
            'quality_control': self._build_quality_control_process
        }
    
    def create_process(self, env: simpy.Environment, process_type: str, 
                      process_data: Dict[str, Any], resource_objects: Dict[str, Any]) -> BaseProcess:
        """
        프로세스 타입에 맞는 객체를 생성
        
        Args:
            env: SimPy 환경
            process_type: 프로세스 타입
            process_data: 프로세스 데이터
            resource_objects: 리소스 객체들
            
        Returns:
            BaseProcess: 생성된 프로세스 객체
            
        Raises:
            ValueError: 지원하지 않는 프로세스 타입인 경우
        """
        builder = self.builders.get(process_type.lower())
        if not builder:
            raise ValueError(f"지원하지 않는 프로세스 타입입니다: {process_type}")
            
        return builder(env, process_data, resource_objects)
    
    def _extract_machines_and_workers(self, process_data: Dict[str, Any], 
                                     resource_objects: Dict[str, Any]) -> tuple:
        """
        프로세스 데이터에서 기계와 작업자를 추출
        
        Args:
            process_data: 프로세스 데이터
            resource_objects: 리소스 객체들
            
        Returns:
            tuple: (machines, workers)
        """
        machines = []
        workers = []
        
        # required_machines에서 기계 추출
        required_machines = process_data.get('required_machines', [])
        for machine_id in required_machines:
            if machine_id in resource_objects:
                machines.append(resource_objects[machine_id])
        
        # required_workers에서 작업자 추출
        required_workers = process_data.get('required_workers', [])
        for worker_id in required_workers:
            if worker_id in resource_objects:
                workers.append(resource_objects[worker_id])
        
        return machines, workers
    
    def _create_resource_requirements(self, process_data: Dict[str, Any]) -> List[ResourceRequirement]:
        """
        프로세스 데이터에서 ResourceRequirement 생성
        
        Args:
            process_data: 프로세스 데이터
            
        Returns:
            List[ResourceRequirement]: 리소스 요구사항 리스트
        """
        requirements = []
        
        # 기계 요구사항
        for machine_id in process_data.get('required_machines', []):
            requirements.append(ResourceRequirement(
                resource_type=ResourceType.MACHINE,
                name=machine_id,
                required_quantity=1
            ))
        
        # 작업자 요구사항
        for worker_id in process_data.get('required_workers', []):
            requirements.append(ResourceRequirement(
                resource_type=ResourceType.WORKER,
                name=worker_id,
                required_quantity=1
            ))
        
        return requirements
    
    def _build_manufacturing_process(self, env: simpy.Environment, data: Dict[str, Any], 
                                   resource_objects: Dict[str, Any]) -> ManufacturingProcess:
        """ManufacturingProcess 객체 생성"""
        machines, workers = self._extract_machines_and_workers(data, resource_objects)
        resource_requirements = self._create_resource_requirements(data)
        
        return ManufacturingProcess(
            env=env,
            process_id=data['process_id'],
            process_name=data['process_name'],
            machines=machines,
            workers=workers,
            input_resources=data.get('input_resources', {}),
            output_resources=data.get('output_resources', {}),
            resource_requirements=resource_requirements,
            processing_time=data.get('processing_time', 2.0),
            products_per_cycle=data.get('batch_size', 1)
        )
    
    def _build_assembly_process(self, env: simpy.Environment, data: Dict[str, Any], 
                               resource_objects: Dict[str, Any]) -> AssemblyProcess:
        """AssemblyProcess 객체 생성"""
        machines, workers = self._extract_machines_and_workers(data, resource_objects)
        resource_requirements = self._create_resource_requirements(data)
        
        return AssemblyProcess(
            env=env,
            process_id=data['process_id'],
            process_name=data['process_name'],
            machines=machines,
            workers=workers,
            input_resources=data.get('input_resources', {}),
            output_resources=data.get('output_resources', {}),
            resource_requirements=resource_requirements,
            assembly_time=data.get('processing_time', 3.0),
            products_per_cycle=data.get('batch_size', 1)
        )
    
    def _build_transport_process(self, env: simpy.Environment, data: Dict[str, Any], 
                                resource_objects: Dict[str, Any]) -> TransportProcess:
        """TransportProcess 객체 생성"""
        machines, workers = self._extract_machines_and_workers(data, resource_objects)
        resource_requirements = self._create_resource_requirements(data)
        
        return TransportProcess(
            env=env,
            process_id=data['process_id'],
            process_name=data['process_name'],
            machines=machines,
            workers=workers,
            input_resources=data.get('input_resources', {}),
            output_resources=data.get('output_resources', {}),
            resource_requirements=resource_requirements,
            loading_time=data.get('loading_time', 1.0),
            transport_time=data.get('transport_time', 2.0),
            unloading_time=data.get('unloading_time', 1.0),
            cooldown_time=data.get('cooldown_time', 0.0),
            from_location=data.get('from_location', ''),
            to_location=data.get('to_location', '')
        )
    
    def _build_quality_control_process(self, env: simpy.Environment, data: Dict[str, Any], 
                                      resource_objects: Dict[str, Any]) -> QualityControlProcess:
        """QualityControlProcess 객체 생성"""
        machines, workers = self._extract_machines_and_workers(data, resource_objects)
        resource_requirements = self._create_resource_requirements(data)
        
        return QualityControlProcess(
            env=env,
            process_id=data['process_id'],
            process_name=data['process_name'],
            machines=machines,
            workers=workers,
            input_resources=data.get('input_resources', {}),
            output_resources=data.get('output_resources', {}),
            resource_requirements=resource_requirements,
            inspection_time=data.get('processing_time', 1.5),
            products_per_cycle=data.get('batch_size', 1)
        )


class FlowObjectGenerator:
    """
    파싱된 플로우 데이터를 기반으로 시뮬레이션 플로우 객체를 자동 생성하는 클래스
    """
    
    def __init__(self, created_processes: Dict[str, BaseProcess]):
        """
        생성기 초기화
        
        Args:
            created_processes: 이미 생성된 프로세스 객체들 (process_id -> process_object 매핑)
        """
        self.created_processes = created_processes
        self.created_flows = {}  # flow_id -> flow_object 매핑
        
    def generate_all_flows(self, flows_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        모든 플로우 데이터를 처리하여 시뮬레이션 객체로 변환
        
        Args:
            flows_data: 파싱된 플로우 데이터 리스트
            
        Returns:
            Dict[str, Any]: 생성된 플로우 객체들 (flow_id -> flow_object)
        """
        self.created_flows = {}
        
        print(f"🔄 플로우 객체 생성 시작: {len(flows_data)}개 플로우")
        
        for flow_data in flows_data:
            try:
                flow_obj = self.generate_single_flow(flow_data)
                if flow_obj:
                    self.created_flows[flow_data['flow_id']] = flow_obj
                    print(f"✓ 플로우 생성 완료: {flow_data['flow_id']} ({flow_data['flow_type']})")
                    
            except Exception as e:
                print(f"❌ 플로우 생성 실패 - {flow_data.get('flow_id', 'Unknown')}: {e}")
                continue
        
        print(f"🎯 플로우 객체 생성 완료: {len(self.created_flows)}개 생성")
        return self.created_flows
    
    def generate_single_flow(self, flow_data: Dict[str, Any]) -> Optional[Any]:
        """
        단일 플로우 데이터를 시뮬레이션 객체로 변환
        
        Args:
            flow_data: 단일 플로우 데이터
            
        Returns:
            Any: 생성된 플로우 객체 또는 None
        """
        flow_type = flow_data.get('flow_type')
        
        if flow_type == 'process_chain':
            return self._build_process_chain(flow_data)
        elif flow_type == 'parallel_group':
            return self._build_parallel_group(flow_data)
        elif flow_type == 'pipeline':
            return self._build_pipeline(flow_data)
        else:
            print(f"⚠️ 지원하지 않는 플로우 타입: {flow_type}")
            return None
    
    def _build_process_chain(self, flow_data: Dict[str, Any]) -> ProcessChain:
        """ProcessChain 객체 생성"""
        process_sequence = flow_data.get('process_sequence', [])
        processes = []
        
        for process_id in process_sequence:
            if process_id in self.created_processes:
                processes.append(self.created_processes[process_id])
            else:
                print(f"⚠️ 프로세스를 찾을 수 없음: {process_id}")
        
        chain = ProcessChain(processes)
        chain.flow_id = flow_data['flow_id']
        chain.flow_name = flow_data.get('flow_name', '')
        
        return chain
    
    def _build_parallel_group(self, flow_data: Dict[str, Any]) -> MultiProcessGroup:
        """병렬 그룹 플로우 생성 (MultiGroupFlow 사용)"""
        parallel_processes = flow_data.get('parallel_processes', [])
        processes = []
        
        for process_id in parallel_processes:
            if process_id in self.created_processes:
                processes.append(self.created_processes[process_id])
            else:
                print(f"⚠️ 프로세스를 찾을 수 없음: {process_id}")
        
        # MultiProcessGroup는 여러 프로세스 그룹을 병렬로 실행
        group = MultiProcessGroup([processes])  # 단일 그룹으로 생성
        group.flow_id = flow_data['flow_id']
        group.flow_name = flow_data.get('flow_name', '')
        
        return group
    
    def _build_pipeline(self, flow_data: Dict[str, Any]) -> ProcessChain:
        """파이프라인 플로우 생성 (ProcessChain의 확장)"""
        pipeline_stages = flow_data.get('pipeline_stages', [])
        
        # 스테이지 순서에 따라 정렬
        sorted_stages = sorted(pipeline_stages, key=lambda x: x.get('stage_order', 0))
        
        processes = []
        for stage in sorted_stages:
            stage_process_id = stage.get('process_id')
            if stage_process_id in self.created_processes:
                processes.append(self.created_processes[stage_process_id])
            elif stage_process_id in self.created_flows:
                # 이미 생성된 다른 플로우를 참조하는 경우
                processes.append(self.created_flows[stage_process_id])
            else:
                print(f"⚠️ 파이프라인 스테이지 프로세스를 찾을 수 없음: {stage_process_id}")
        
        pipeline = ProcessChain(processes)
        pipeline.flow_id = flow_data['flow_id']
        pipeline.flow_name = flow_data.get('flow_name', '')
        pipeline.flow_type = 'pipeline'
        
        return pipeline
    
    def get_flow(self, flow_id: str) -> Optional[Any]:
        """
        생성된 플로우를 ID로 조회
        
        Args:
            flow_id: 조회할 플로우 ID
            
        Returns:
            Any: 해당 플로우 객체 또는 None
        """
        return self.created_flows.get(flow_id)
    
    def get_summary(self) -> Dict[str, Any]:
        """
        생성된 플로우들의 요약 정보 반환
        
        Returns:
            Dict[str, Any]: 요약 정보
        """
        flow_types = {}
        for flow in self.created_flows.values():
            ftype = getattr(flow, 'flow_type', type(flow).__name__)
            flow_types[ftype] = flow_types.get(ftype, 0) + 1
        
        return {
            'total_flows': len(self.created_flows),
            'flow_types': flow_types,
            'flow_ids': list(self.created_flows.keys())
        }


if __name__ == "__main__":
    """테스트용 코드"""
    import json
    from resource_generator import ResourceObjectGenerator
    
    # SimPy 환경 생성
    env = simpy.Environment()
    
    # 샘플 데이터 로드 및 테스트
    sample_data_path = os.path.join(
        os.path.dirname(__file__), 
        '..', 'input_data', 'refrigerator_manufacturing_sample.json'
    )
    
    try:
        if os.path.exists(sample_data_path):
            with open(sample_data_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # 먼저 리소스 생성
            resource_generator = ResourceObjectGenerator(env)
            resources_data = data.get('resources', [])
            resource_objects = resource_generator.generate_all_resources(resources_data)
            
            # 프로세스 생성 테스트
            process_generator = ProcessObjectGenerator(env, resource_objects)
            processes_data = data.get('processes', [])
            created_processes = process_generator.generate_all_processes(processes_data)
            
            # 프로세스 결과 출력
            print(f"\n📊 프로세스 생성 결과:")
            process_summary = process_generator.get_summary()
            for key, value in process_summary.items():
                print(f"  {key}: {value}")
            
            # 플로우 생성 테스트
            flow_generator = FlowObjectGenerator(created_processes)
            flows_data = data.get('flows', [])
            created_flows = flow_generator.generate_all_flows(flows_data)
            
            # 플로우 결과 출력
            print(f"\n📊 플로우 생성 결과:")
            flow_summary = flow_generator.get_summary()
            for key, value in flow_summary.items():
                print(f"  {key}: {value}")
                
        else:
            print(f"❌ 샘플 데이터 파일을 찾을 수 없습니다: {sample_data_path}")
            
    except Exception as e:
        print(f"❌ 테스트 실패: {e}")
        import traceback
        traceback.print_exc()