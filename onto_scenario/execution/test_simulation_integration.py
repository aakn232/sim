"""
시뮬레이션 객체 통합 테스트 모듈

Task 6.2의 테스트 전략에 따라 모의 시뮬레이션 객체들을 사용하여
SimPy 환경에 올바르게 등록되는지 검증합니다.
"""

import unittest
import simpy
from unittest.mock import Mock, MagicMock, patch
import sys
import os

# 프로젝트 루트를 모듈 경로에 추가
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, project_root)

from simulation_environment import SimulationEnvironment, create_simulation_environment
from simulation_integration import SimulationIntegrator, integrate_objects_to_environment


class TestSimulationIntegrator(unittest.TestCase):
    """SimulationIntegrator 클래스에 대한 단위 테스트"""
    
    def setUp(self):
        """각 테스트 전에 실행되는 설정"""
        # 시뮬레이션 환경 생성
        self.sim_env = create_simulation_environment(simulation_end_time=100.0)
        self.integrator = SimulationIntegrator(self.sim_env)
    
    def test_integrator_initialization_with_valid_environment(self):
        """초기화된 환경으로 통합기 생성 테스트"""
        # Then: 통합기가 올바르게 초기화되었는지 확인
        self.assertIsNotNone(self.integrator.simulation_env)
        self.assertIsNotNone(self.integrator.env)
        self.assertEqual(len(self.integrator.registered_processes), 0)
        self.assertEqual(len(self.integrator.registered_flows), 0)
        self.assertEqual(len(self.integrator.resource_registry), 0)
    
    def test_integrator_initialization_with_uninitialized_environment(self):
        """초기화되지 않은 환경으로 통합기 생성 테스트"""
        # Given: 초기화되지 않은 환경
        uninitialized_env = SimulationEnvironment()
        
        # When & Then: 초기화되지 않은 환경으로 통합기 생성 시 오류 발생
        with self.assertRaises(ValueError):
            SimulationIntegrator(uninitialized_env)
    
    def test_register_resources(self):
        """리소스 등록 테스트"""
        # Given: 모의 리소스 객체들
        mock_resources = {
            'machine_1': Mock(name='Machine1'),
            'worker_1': Mock(name='Worker1'),
            'buffer_1': Mock(name='Buffer1')
        }
        
        # When: 리소스들을 등록
        result = self.integrator._register_resources(mock_resources)
        
        # Then: 리소스가 올바르게 등록되었는지 확인
        self.assertEqual(result, 3)
        self.assertEqual(len(self.integrator.resource_registry), 3)
        self.assertIn('machine_1', self.integrator.resource_registry)
        self.assertIn('worker_1', self.integrator.resource_registry)
        self.assertIn('buffer_1', self.integrator.resource_registry)
    
    def test_register_processes_with_mock_objects(self):
        """모의 프로세스 객체 등록 테스트"""
        # Given: 모의 프로세스 객체들
        mock_process_1 = Mock()
        mock_process_1.process_id = 'manufacturing_1'
        mock_process_1.execute.return_value = iter([])  # 빈 생성기
        
        mock_process_2 = Mock()
        mock_process_2.process_id = 'assembly_1'
        mock_process_2.processing_time = 2.0
        # execute 메소드가 없는 경우를 시뮬레이션
        delattr(mock_process_2, 'execute')
        
        mock_processes = {
            'manufacturing_1': mock_process_1,
            'assembly_1': mock_process_2
        }
        
        # When: 프로세스들을 등록
        result = self.integrator._register_processes(mock_processes)
        
        # Then: 프로세스가 올바르게 등록되었는지 확인
        self.assertEqual(result, 2)
        self.assertEqual(len(self.integrator.registered_processes), 2)
        self.assertIn('manufacturing_1', self.integrator.registered_processes)
        self.assertIn('assembly_1', self.integrator.registered_processes)
        
        # SimPy 프로세스로 등록되었는지 확인
        for process_id, simpy_process in self.integrator.registered_processes.items():
            self.assertIsInstance(simpy_process, simpy.Process)
    
    def test_register_flows_with_mock_objects(self):
        """모의 플로우 객체 등록 테스트"""
        # Given: 모의 플로우 객체들
        mock_flow_1 = Mock()
        mock_flow_1.flow_id = 'chain_1'
        mock_flow_1.execute.return_value = iter([])  # 빈 생성기
        
        mock_flow_2 = Mock()
        mock_flow_2.flow_id = 'parallel_1'
        # execute 메소드가 없는 경우를 시뮬레이션
        delattr(mock_flow_2, 'execute')
        
        mock_flows = {
            'chain_1': mock_flow_1,
            'parallel_1': mock_flow_2
        }
        
        # When: 플로우들을 등록
        result = self.integrator._register_flows(mock_flows)
        
        # Then: 플로우가 올바르게 등록되었는지 확인
        self.assertEqual(result, 2)
        self.assertEqual(len(self.integrator.registered_flows), 2)
        self.assertIn('chain_1', self.integrator.registered_flows)
        self.assertIn('parallel_1', self.integrator.registered_flows)
        
        # SimPy 프로세스로 등록되었는지 확인
        for flow_id, simpy_process in self.integrator.registered_flows.items():
            self.assertIsInstance(simpy_process, simpy.Process)
    
    def test_integrate_simulation_objects_complete(self):
        """완전한 시뮬레이션 객체 통합 테스트"""
        # Given: 모든 타입의 시뮬레이션 객체들
        simulation_objects = {
            'resources': {
                'machine_1': Mock(name='Machine1'),
                'worker_1': Mock(name='Worker1')
            },
            'processes': {
                'manufacturing_1': Mock(process_id='manufacturing_1'),
                'assembly_1': Mock(process_id='assembly_1')
            },
            'flows': {
                'chain_1': Mock(flow_id='chain_1'),
                'parallel_1': Mock(flow_id='parallel_1')
            }
        }
        
        # execute 메소드를 빈 생성기로 설정
        for process in simulation_objects['processes'].values():
            process.execute.return_value = iter([])
        for flow in simulation_objects['flows'].values():
            flow.execute.return_value = iter([])
        
        # When: 모든 객체를 통합
        result = self.integrator.integrate_simulation_objects(simulation_objects)
        
        # Then: 통합 결과 확인
        self.assertEqual(result['resources_registered'], 2)
        self.assertEqual(result['processes_registered'], 2)
        self.assertEqual(result['flows_registered'], 2)
        self.assertEqual(len(result['errors']), 0)
        
        # 실제 등록 확인
        self.assertEqual(len(self.integrator.resource_registry), 2)
        self.assertEqual(len(self.integrator.registered_processes), 2)
        self.assertEqual(len(self.integrator.registered_flows), 2)
    
    def test_integrate_empty_objects(self):
        """빈 객체들로 통합 테스트"""
        # Given: 빈 시뮬레이션 객체들
        empty_objects = {
            'resources': {},
            'processes': {},
            'flows': {}
        }
        
        # When: 빈 객체들을 통합
        result = self.integrator.integrate_simulation_objects(empty_objects)
        
        # Then: 통합 결과 확인
        self.assertEqual(result['resources_registered'], 0)
        self.assertEqual(result['processes_registered'], 0)
        self.assertEqual(result['flows_registered'], 0)
        self.assertEqual(len(result['errors']), 0)
    
    def test_get_integration_summary(self):
        """통합 상태 요약 정보 테스트"""
        # Given: 일부 객체들이 통합된 상태
        mock_resources = {'machine_1': Mock(name='Machine1')}
        mock_processes = {'manufacturing_1': Mock(process_id='manufacturing_1')}
        mock_processes['manufacturing_1'].execute.return_value = iter([])
        
        self.integrator._register_resources(mock_resources)
        self.integrator._register_processes(mock_processes)
        
        # When: 통합 상태 요약 조회
        summary = self.integrator.get_integration_summary()
        
        # Then: 요약 정보가 올바른지 확인
        self.assertIn('simulation_environment', summary)
        self.assertIn('registered_objects', summary)
        self.assertIn('object_counts', summary)
        
        self.assertTrue(summary['simulation_environment']['is_initialized'])
        self.assertEqual(summary['object_counts']['total_resources'], 1)
        self.assertEqual(summary['object_counts']['total_processes'], 1)
        self.assertEqual(summary['object_counts']['total_flows'], 0)
    
    def test_add_custom_process(self):
        """사용자 정의 프로세스 추가 테스트"""
        # Given: 사용자 정의 프로세스 생성기
        def custom_process_generator(env):
            yield env.timeout(1.0)
            print("사용자 정의 프로세스 완료")
        
        # When: 사용자 정의 프로세스 추가
        result = self.integrator.add_custom_process('custom_1', custom_process_generator)
        
        # Then: 프로세스가 올바르게 추가되었는지 확인
        self.assertTrue(result)
        self.assertIn('custom_1', self.integrator.registered_processes)
        self.assertIsInstance(self.integrator.registered_processes['custom_1'], simpy.Process)
    
    def test_is_all_integrated(self):
        """통합 완료 여부 확인 테스트"""
        # Given: 초기 상태 (아무것도 통합되지 않음)
        self.assertFalse(self.integrator.is_all_integrated())
        
        # When: 리소스 하나 추가
        mock_resources = {'machine_1': Mock(name='Machine1')}
        self.integrator._register_resources(mock_resources)
        
        # Then: 통합 완료로 인식
        self.assertTrue(self.integrator.is_all_integrated())
    
    def test_process_generator_creation(self):
        """프로세스 생성기 생성 테스트"""
        # Given: 모의 프로세스 객체
        mock_process = Mock()
        mock_process.process_id = 'test_process'
        mock_process.execute.return_value = iter([])
        
        # When: 프로세스 생성기 생성
        generator = self.integrator._create_process_generator(mock_process)
        
        # Then: 생성기가 올바르게 생성되었는지 확인
        self.assertTrue(callable(generator))
        
        # 생성기 실행 테스트
        gen_instance = generator(self.integrator.env)
        self.assertIsNotNone(gen_instance)
    
    def test_flow_generator_creation(self):
        """플로우 생성기 생성 테스트"""
        # Given: 모의 플로우 객체
        mock_flow = Mock()
        mock_flow.flow_id = 'test_flow'
        mock_flow.execute.return_value = iter([])
        
        # When: 플로우 생성기 생성
        generator = self.integrator._create_flow_generator(mock_flow)
        
        # Then: 생성기가 올바르게 생성되었는지 확인
        self.assertTrue(callable(generator))
        
        # 생성기 실행 테스트
        gen_instance = generator(self.integrator.env)
        self.assertIsNotNone(gen_instance)


class TestIntegrateObjectsToEnvironmentFunction(unittest.TestCase):
    """integrate_objects_to_environment 편의 함수 테스트"""
    
    def test_integrate_objects_to_environment(self):
        """환경에 객체 통합 편의 함수 테스트"""
        # Given: 시뮬레이션 환경과 객체들
        sim_env = create_simulation_environment(simulation_end_time=50.0)
        simulation_objects = {
            'resources': {'machine_1': Mock(name='Machine1')},
            'processes': {'manufacturing_1': Mock(process_id='manufacturing_1')},
            'flows': {'chain_1': Mock(flow_id='chain_1')}
        }
        
        # execute 메소드 설정
        simulation_objects['processes']['manufacturing_1'].execute.return_value = iter([])
        simulation_objects['flows']['chain_1'].execute.return_value = iter([])
        
        # When: 편의 함수로 통합
        integrator = integrate_objects_to_environment(sim_env, simulation_objects)
        
        # Then: 통합기가 올바르게 생성되고 통합되었는지 확인
        self.assertIsInstance(integrator, SimulationIntegrator)
        self.assertEqual(len(integrator.resource_registry), 1)
        self.assertEqual(len(integrator.registered_processes), 1)
        self.assertEqual(len(integrator.registered_flows), 1)


class TestSimulationIntegrationWithProcessChain(unittest.TestCase):
    """ProcessChain과 MultiProcessGroup에 대한 통합 테스트"""
    
    def setUp(self):
        """설정"""
        self.sim_env = create_simulation_environment(simulation_end_time=100.0)
        self.integrator = SimulationIntegrator(self.sim_env)
    
    @patch('simulation_integration.ProcessChain')
    def test_process_chain_execution(self, mock_process_chain):
        """ProcessChain 실행 테스트"""
        # Given: 모의 ProcessChain
        mock_chain = mock_process_chain.return_value
        mock_chain.flow_id = 'test_chain'
        mock_chain.processes = [Mock(process_id='p1'), Mock(process_id='p2')]
        
        # execute 메소드 설정
        for process in mock_chain.processes:
            process.execute.return_value = iter([])
        
        # When: ProcessChain 생성기 생성 및 실행 테스트
        generator = self.integrator._create_flow_generator(mock_chain)
        
        # Then: 생성기가 올바르게 생성되었는지 확인
        self.assertTrue(callable(generator))
    
    @patch('simulation_integration.MultiProcessGroup')
    def test_parallel_group_execution(self, mock_parallel_group):
        """MultiProcessGroup 실행 테스트"""
        # Given: 모의 MultiProcessGroup
        mock_group = mock_parallel_group.return_value
        mock_group.flow_id = 'test_parallel'
        
        # 병렬 프로세스 그룹 설정
        process1 = Mock(process_id='p1')
        process2 = Mock(process_id='p2')
        process1.execute.return_value = iter([])
        process2.execute.return_value = iter([])
        
        mock_group.process_groups = [[process1, process2]]
        
        # When: MultiProcessGroup 생성기 생성 및 실행 테스트
        generator = self.integrator._create_flow_generator(mock_group)
        
        # Then: 생성기가 올바르게 생성되었는지 확인
        self.assertTrue(callable(generator))


if __name__ == '__main__':
    # 테스트 실행
    print("시뮬레이션 객체 통합 테스트를 시작합니다...")
    unittest.main(verbosity=2)