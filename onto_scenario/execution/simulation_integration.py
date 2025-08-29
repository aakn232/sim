"""
시뮬레이션 객체 통합 모듈

생성된 시뮬레이션 객체들(프로세스, 리소스, 플로우)을 SimPy 환경에 통합하고
시뮬레이션 프로세스로 등록하는 기능을 제공합니다.
"""

import simpy
from typing import Dict, List, Any, Optional, Callable, Union
from simulation_environment import SimulationEnvironment
import sys
import os

# 프로젝트 루트를 모듈 경로에 추가
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, project_root)

from src.Processes.base_process import BaseProcess
from src.Flow.process_chain import ProcessChain
from src.Flow.multi_group_flow import MultiProcessGroup
from src.Resource.resource_base import Resource


class SimulationIntegrator:
    """
    생성된 시뮬레이션 객체들을 SimPy 환경에 통합하는 클래스
    
    Task 6.2의 요구사항에 따라 Task 5에서 생성된 프로세스와 플로우 객체들을
    SimPy 환경에 프로세스로 등록하는 기능을 제공합니다.
    """
    
    def __init__(self, simulation_env: SimulationEnvironment):
        """
        초기화
        
        Args:
            simulation_env: 초기화된 시뮬레이션 환경
        """
        if not simulation_env.is_initialized():
            raise ValueError("시뮬레이션 환경이 초기화되지 않았습니다.")
        
        self.simulation_env = simulation_env
        self.env = simulation_env.get_environment()
        self.registered_processes = {}  # process_id -> simpy.Process 매핑
        self.registered_flows = {}      # flow_id -> simpy.Process 매핑
        self.resource_registry = {}     # resource_id -> resource_object 매핑
        
        print("시뮬레이션 객체 통합기가 초기화되었습니다.")
    
    def integrate_simulation_objects(self, simulation_objects: Dict[str, Any]) -> Dict[str, Any]:
        """
        모든 시뮬레이션 객체들을 SimPy 환경에 통합
        
        Args:
            simulation_objects: SimulationObjectGenerator에서 생성된 객체들
                              {'resources': {...}, 'processes': {...}, 'flows': {...}}
        
        Returns:
            Dict[str, Any]: 통합 결과 정보
        """
        print("📥 시뮬레이션 객체 통합 시작")
        
        results = {
            'resources_registered': 0,
            'processes_registered': 0,
            'flows_registered': 0,
            'errors': []
        }
        
        try:
            # 1단계: 리소스 등록
            resources = simulation_objects.get('resources', {})
            results['resources_registered'] = self._register_resources(resources)
            
            # 2단계: 프로세스 등록 (SimPy 프로세스로 등록)
            processes = simulation_objects.get('processes', {})
            results['processes_registered'] = self._register_processes(processes)
            
            # 3단계: 플로우 등록 (SimPy 프로세스로 등록)
            flows = simulation_objects.get('flows', {})
            results['flows_registered'] = self._register_flows(flows)
            
            print(f"✅ 시뮬레이션 객체 통합 완료!")
            print(f"   - 리소스: {results['resources_registered']}개")
            print(f"   - 프로세스: {results['processes_registered']}개")
            print(f"   - 플로우: {results['flows_registered']}개")
            
        except Exception as e:
            error_msg = f"시뮬레이션 객체 통합 실패: {e}"
            results['errors'].append(error_msg)
            print(f"❌ {error_msg}")
        
        return results
    
    def _register_resources(self, resources: Dict[str, Any]) -> int:
        """
        리소스들을 등록
        
        Args:
            resources: 생성된 리소스 객체들
        
        Returns:
            int: 등록된 리소스 수
        """
        if not resources:
            return 0
        
        print(f"📦 리소스 등록 중: {len(resources)}개")
        
        registered_count = 0
        for resource_id, resource_obj in resources.items():
            try:
                self.resource_registry[resource_id] = resource_obj
                registered_count += 1
                print(f"  ✓ 리소스 등록: {resource_id}")
                
            except Exception as e:
                print(f"  ❌ 리소스 등록 실패 {resource_id}: {e}")
                continue
        
        return registered_count
    
    def _register_processes(self, processes: Dict[str, BaseProcess]) -> int:
        """
        프로세스들을 SimPy 프로세스로 등록
        
        Args:
            processes: 생성된 프로세스 객체들
        
        Returns:
            int: 등록된 프로세스 수
        """
        if not processes:
            return 0
        
        print(f"⚙️ 프로세스 등록 중: {len(processes)}개")
        
        registered_count = 0
        for process_id, process_obj in processes.items():
            try:
                # BaseProcess 객체를 SimPy 프로세스로 등록
                process_generator = self._create_process_generator(process_obj)
                simpy_process = self.env.process(process_generator(self.env))
                self.registered_processes[process_id] = simpy_process
                registered_count += 1
                print(f"  ✓ 프로세스 등록: {process_id} ({type(process_obj).__name__})")
                
            except Exception as e:
                print(f"  ❌ 프로세스 등록 실패 {process_id}: {e}")
                continue
        
        return registered_count
    
    def _register_flows(self, flows: Dict[str, Any]) -> int:
        """
        플로우들을 SimPy 프로세스로 등록
        
        Args:
            flows: 생성된 플로우 객체들
        
        Returns:
            int: 등록된 플로우 수
        """
        if not flows:
            return 0
        
        print(f"🔄 플로우 등록 중: {len(flows)}개")
        
        registered_count = 0
        for flow_id, flow_obj in flows.items():
            try:
                # 플로우 객체를 SimPy 프로세스로 등록
                flow_generator = self._create_flow_generator(flow_obj)
                simpy_process = self.env.process(flow_generator(self.env))
                self.registered_flows[flow_id] = simpy_process
                registered_count += 1
                print(f"  ✓ 플로우 등록: {flow_id} ({type(flow_obj).__name__})")
                
            except Exception as e:
                print(f"  ❌ 플로우 등록 실패 {flow_id}: {e}")
                continue
        
        return registered_count
    
    def _create_process_generator(self, process_obj: BaseProcess) -> Callable:
        """
        BaseProcess 객체를 위한 SimPy 프로세스 생성기 생성
        
        Args:
            process_obj: 프로세스 객체
        
        Returns:
            Callable: SimPy 프로세스 생성기
        """
        def process_generator(env):
            """SimPy 프로세스 생성기"""
            try:
                # BaseProcess의 execute 메소드 호출
                if hasattr(process_obj, 'execute') and callable(process_obj.execute):
                    yield from process_obj.execute()
                else:
                    # execute 메소드가 없으면 기본적인 처리 시뮬레이션
                    processing_time = getattr(process_obj, 'processing_time', 1.0)
                    yield env.timeout(processing_time)
                    print(f"프로세스 완료: {process_obj.process_id}")
                
            except Exception as e:
                print(f"프로세스 실행 오류 {process_obj.process_id}: {e}")
        
        return process_generator
    
    def _create_flow_generator(self, flow_obj: Any) -> Callable:
        """
        플로우 객체를 위한 SimPy 프로세스 생성기 생성
        
        Args:
            flow_obj: 플로우 객체
        
        Returns:
            Callable: SimPy 프로세스 생성기
        """
        def flow_generator(env):
            """SimPy 플로우 프로세스 생성기"""
            try:
                if isinstance(flow_obj, ProcessChain):
                    # ProcessChain 실행
                    yield from self._execute_process_chain(env, flow_obj)
                    
                elif isinstance(flow_obj, MultiProcessGroup):
                    # MultiProcessGroup 실행
                    yield from self._execute_parallel_group(env, flow_obj)
                    
                else:
                    # 기본 플로우 처리
                    if hasattr(flow_obj, 'execute') and callable(flow_obj.execute):
                        yield from flow_obj.execute()
                    else:
                        # execute 메소드가 없으면 기본 시간 지연
                        yield env.timeout(1.0)
                        print(f"플로우 완료: {getattr(flow_obj, 'flow_id', 'Unknown')}")
                
            except Exception as e:
                flow_id = getattr(flow_obj, 'flow_id', 'Unknown')
                print(f"플로우 실행 오류 {flow_id}: {e}")
        
        return flow_generator
    
    def _execute_process_chain(self, env, process_chain: ProcessChain):
        """
        ProcessChain을 순차적으로 실행
        
        Args:
            env: SimPy 환경
            process_chain: ProcessChain 객체
        """
        print(f"순차 실행 시작: {getattr(process_chain, 'flow_id', 'Chain')}")
        
        for i, process in enumerate(process_chain.processes):
            try:
                # 각 프로세스를 순차 실행
                if hasattr(process, 'execute') and callable(process.execute):
                    yield from process.execute()
                else:
                    # execute 메소드가 없으면 기본 처리
                    processing_time = getattr(process, 'processing_time', 1.0)
                    yield env.timeout(processing_time)
                
                print(f"  ✓ 체인의 프로세스 {i+1} 완료: {getattr(process, 'process_id', f'Process-{i+1}')}")
                
            except Exception as e:
                process_id = getattr(process, 'process_id', f'Process-{i+1}')
                print(f"  ❌ 체인 프로세스 실행 오류 {process_id}: {e}")
        
        print(f"순차 실행 완료: {getattr(process_chain, 'flow_id', 'Chain')}")
    
    def _execute_parallel_group(self, env, parallel_group: MultiProcessGroup):
        """
        MultiProcessGroup을 병렬로 실행
        
        Args:
            env: SimPy 환경
            parallel_group: MultiProcessGroup 객체
        """
        print(f"병렬 실행 시작: {getattr(parallel_group, 'flow_id', 'ParallelGroup')}")
        
        # 병렬 프로세스들을 시작
        parallel_processes = []
        
        for group_index, process_group in enumerate(parallel_group.process_groups):
            for process in process_group:
                try:
                    if hasattr(process, 'execute') and callable(process.execute):
                        proc = env.process(process.execute())
                    else:
                        # execute 메소드가 없으면 기본 처리
                        processing_time = getattr(process, 'processing_time', 1.0)
                        proc = env.process(self._default_process_execution(env, process, processing_time))
                    
                    parallel_processes.append(proc)
                    process_id = getattr(process, 'process_id', f'Process-{len(parallel_processes)}')
                    print(f"  ▶ 병렬 프로세스 시작: {process_id}")
                    
                except Exception as e:
                    process_id = getattr(process, 'process_id', f'Process-{len(parallel_processes)+1}')
                    print(f"  ❌ 병렬 프로세스 시작 오류 {process_id}: {e}")
        
        # 모든 병렬 프로세스가 완료될 때까지 대기
        if parallel_processes:
            yield env.all_of(parallel_processes)
        
        print(f"병렬 실행 완료: {getattr(parallel_group, 'flow_id', 'ParallelGroup')}")
    
    def _default_process_execution(self, env, process, processing_time):
        """기본 프로세스 실행 생성기"""
        yield env.timeout(processing_time)
        process_id = getattr(process, 'process_id', 'Unknown')
        print(f"    ✓ 프로세스 완료: {process_id}")
    
    def get_registered_processes(self) -> Dict[str, simpy.Process]:
        """
        등록된 SimPy 프로세스들을 반환
        
        Returns:
            Dict[str, simpy.Process]: 등록된 프로세스들
        """
        return self.registered_processes.copy()
    
    def get_registered_flows(self) -> Dict[str, simpy.Process]:
        """
        등록된 SimPy 플로우들을 반환
        
        Returns:
            Dict[str, simpy.Process]: 등록된 플로우들
        """
        return self.registered_flows.copy()
    
    def get_resource_registry(self) -> Dict[str, Any]:
        """
        등록된 리소스들을 반환
        
        Returns:
            Dict[str, Any]: 등록된 리소스들
        """
        return self.resource_registry.copy()
    
    def get_integration_summary(self) -> Dict[str, Any]:
        """
        통합 상태 요약 정보를 반환
        
        Returns:
            Dict[str, Any]: 통합 상태 요약
        """
        return {
            'simulation_environment': {
                'is_initialized': self.simulation_env.is_initialized(),
                'current_time': self.simulation_env.get_current_time(),
                'configuration': self.simulation_env.get_config()
            },
            'registered_objects': {
                'processes': list(self.registered_processes.keys()),
                'flows': list(self.registered_flows.keys()),
                'resources': list(self.resource_registry.keys())
            },
            'object_counts': {
                'total_processes': len(self.registered_processes),
                'total_flows': len(self.registered_flows),
                'total_resources': len(self.resource_registry)
            }
        }
    
    def add_custom_process(self, process_id: str, process_generator: Callable) -> bool:
        """
        사용자 정의 프로세스를 직접 등록
        
        Args:
            process_id: 프로세스 ID
            process_generator: SimPy 프로세스 생성기
        
        Returns:
            bool: 등록 성공 여부
        """
        try:
            simpy_process = self.env.process(process_generator(self.env))
            self.registered_processes[process_id] = simpy_process
            print(f"✓ 사용자 정의 프로세스 등록: {process_id}")
            return True
        except Exception as e:
            print(f"❌ 사용자 정의 프로세스 등록 실패 {process_id}: {e}")
            return False
    
    def is_all_integrated(self) -> bool:
        """
        모든 객체가 통합되었는지 확인
        
        Returns:
            bool: 통합 완료 여부
        """
        return (len(self.registered_processes) > 0 or 
                len(self.registered_flows) > 0 or 
                len(self.resource_registry) > 0)


def integrate_objects_to_environment(
    simulation_env: SimulationEnvironment,
    simulation_objects: Dict[str, Any]
) -> SimulationIntegrator:
    """
    시뮬레이션 객체들을 환경에 통합하는 편의 함수
    
    Args:
        simulation_env: 초기화된 시뮬레이션 환경
        simulation_objects: 생성된 시뮬레이션 객체들
    
    Returns:
        SimulationIntegrator: 통합된 시뮬레이션 통합기
    """
    integrator = SimulationIntegrator(simulation_env)
    integrator.integrate_simulation_objects(simulation_objects)
    return integrator