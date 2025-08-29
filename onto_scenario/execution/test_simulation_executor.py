"""
시뮬레이션 실행기 테스트 모듈

Task 6.3의 테스트 전략에 따라 간단한 완전한 시뮬레이션을 실행하고,
env.run() 명령이 실행되며 사전 정의된 출력(로그 메시지, 완료 시간)이
올바르게 캡처되는지 검증합니다.
"""

import unittest
import simpy
from unittest.mock import Mock, MagicMock
import sys
import os

# 프로젝트 루트를 모듈 경로에 추가
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, project_root)

from simulation_environment import create_simulation_environment
from simulation_integration import SimulationIntegrator
from simulation_executor import SimulationExecutor, LogCapture, SimulationResult, execute_complete_simulation


class TestSimulationResult(unittest.TestCase):
    """SimulationResult 데이터 클래스 테스트"""
    
    def test_simulation_result_initialization(self):
        """SimulationResult 초기화 테스트"""
        # When: SimulationResult 생성
        result = SimulationResult()
        
        # Then: 기본값들이 올바르게 설정되었는지 확인
        self.assertIsNotNone(result.start_time)
        self.assertIsNone(result.end_time)
        self.assertIsNone(result.execution_duration)
        self.assertIsNone(result.simulation_end_time)
        self.assertEqual(result.actual_end_time, 0.0)
        self.assertFalse(result.success)
        self.assertIsNone(result.error_message)
        self.assertEqual(len(result.logs), 0)
        self.assertEqual(len(result.metrics), 0)
        self.assertEqual(len(result.events), 0)
    
    def test_simulation_result_to_dict(self):
        """SimulationResult to_dict 변환 테스트"""
        # Given: 일부 데이터가 설정된 결과
        result = SimulationResult()
        result.success = True
        result.actual_end_time = 10.0
        result.logs.append("테스트 로그")
        result.metrics["test_metric"] = 42
        
        # When: 딕셔너리로 변환
        result_dict = result.to_dict()
        
        # Then: 올바른 구조로 변환되었는지 확인
        self.assertIn('execution_info', result_dict)
        self.assertIn('simulation_info', result_dict)
        self.assertIn('collected_data', result_dict)
        
        self.assertTrue(result_dict['execution_info']['success'])
        self.assertEqual(result_dict['simulation_info']['actual_end_time'], 10.0)
        self.assertEqual(len(result_dict['collected_data']['logs']), 1)
        self.assertEqual(result_dict['collected_data']['metrics']['test_metric'], 42)


class TestLogCapture(unittest.TestCase):
    """LogCapture 클래스 테스트"""
    
    def test_log_capture_context_manager(self):
        """LogCapture 컨텍스트 매니저 테스트"""
        # When: LogCapture를 컨텍스트 매니저로 사용
        with LogCapture() as log_capture:
            print("테스트 로그 메시지 1")
            print("테스트 로그 메시지 2")
        
        # Then: 로그가 올바르게 캡처되었는지 확인
        logs = log_capture.get_logs()
        self.assertEqual(len(logs), 2)
        self.assertIn("테스트 로그 메시지 1", logs)
        self.assertIn("테스트 로그 메시지 2", logs)
    
    def test_log_capture_empty_output(self):
        """빈 출력에 대한 LogCapture 테스트"""
        # When: 아무것도 출력하지 않음
        with LogCapture() as log_capture:
            pass
        
        # Then: 빈 로그 리스트 반환
        logs = log_capture.get_logs()
        self.assertEqual(len(logs), 0)


class TestSimulationExecutor(unittest.TestCase):
    """SimulationExecutor 클래스 테스트"""
    
    def setUp(self):
        """각 테스트 전에 실행되는 설정"""
        # 시뮬레이션 환경 및 통합기 생성
        self.sim_env = create_simulation_environment(simulation_end_time=10.0)
        self.integrator = SimulationIntegrator(self.sim_env)
        
        # 테스트용 모의 객체들 추가
        mock_resources = {'test_resource': Mock(name='TestResource')}
        mock_processes = {'test_process': Mock(process_id='test_process')}
        mock_flows = {'test_flow': Mock(flow_id='test_flow')}
        
        # execute 메소드 설정
        mock_processes['test_process'].execute.return_value = iter([])
        mock_flows['test_flow'].execute.return_value = iter([])
        
        # 시뮬레이션 객체들 통합
        simulation_objects = {
            'resources': mock_resources,
            'processes': mock_processes,
            'flows': mock_flows
        }
        self.integrator.integrate_simulation_objects(simulation_objects)
    
    def test_executor_initialization_with_integrated_objects(self):
        """통합된 객체들로 실행기 초기화 테스트"""
        # When: 통합된 객체들로 실행기 생성
        executor = SimulationExecutor(self.integrator)
        
        # Then: 실행기가 올바르게 초기화되었는지 확인
        self.assertIsNotNone(executor.integrator)
        self.assertIsNotNone(executor.simulation_env)
        self.assertIsNotNone(executor.env)
        self.assertEqual(len(executor.event_callbacks), 0)
        self.assertEqual(len(executor.metric_callbacks), 0)
    
    def test_executor_initialization_with_non_integrated_objects(self):
        """통합되지 않은 객체들로 실행기 초기화 테스트"""
        # Given: 빈 통합기
        empty_integrator = SimulationIntegrator(self.sim_env)
        
        # When & Then: 통합되지 않은 객체들로 실행기 생성 시 오류 발생
        with self.assertRaises(ValueError):
            SimulationExecutor(empty_integrator)
    
    def test_add_event_callback(self):
        """이벤트 콜백 추가 테스트"""
        # Given: 실행기 생성
        executor = SimulationExecutor(self.integrator)
        
        # When: 이벤트 콜백 추가
        def test_callback(time, event_name, data):
            pass
        
        executor.add_event_callback(test_callback)
        
        # Then: 콜백이 추가되었는지 확인
        self.assertEqual(len(executor.event_callbacks), 1)
    
    def test_add_metric_callback(self):
        """메트릭 콜백 추가 테스트"""
        # Given: 실행기 생성
        executor = SimulationExecutor(self.integrator)
        
        # When: 메트릭 콜백 추가
        def test_callback(metric_name, value):
            pass
        
        executor.add_metric_callback(test_callback)
        
        # Then: 콜백이 추가되었는지 확인
        self.assertEqual(len(executor.metric_callbacks), 1)
    
    def test_run_simple_test_simulation(self):
        """
        간단한 테스트 시뮬레이션 실행 테스트
        Task 6.3의 테스트 전략에 따른 구현
        """
        # Given: 실행기 생성
        executor = SimulationExecutor(self.integrator)
        
        # When: 간단한 테스트 시뮬레이션 실행
        result = executor.run_simple_test_simulation()
        
        # Then: 시뮬레이션이 성공적으로 실행되었는지 확인
        self.assertIsNotNone(result)
        self.assertIsInstance(result, SimulationResult)
        self.assertTrue(result.success)  # 성공적으로 완료
        self.assertEqual(result.actual_end_time, 10.0)  # 10시간까지 실행
        self.assertGreater(len(result.logs), 0)  # 로그가 캡처됨
        
        # env.run()이 실행되었는지 확인 (시뮬레이션 시간이 진행됨)
        self.assertGreater(result.actual_end_time, 0)
        
        print(f"테스트 시뮬레이션 결과:")
        print(f"  - 성공: {result.success}")
        print(f"  - 실제 종료 시간: {result.actual_end_time}")
        print(f"  - 캡처된 로그 수: {len(result.logs)}")
        print(f"  - 실행 시간: {result.execution_duration:.3f}초")
    
    def test_run_simulation_with_log_capture(self):
        """로그 캡처와 함께 시뮬레이션 실행 테스트"""
        # Given: 실행기 생성
        executor = SimulationExecutor(self.integrator)
        
        # When: 로그 캡처와 함께 시뮬레이션 실행
        result = executor.run_simulation(until=5.0, capture_logs=True)
        
        # Then: 결과 검증
        self.assertIsNotNone(result)
        self.assertTrue(result.success)
        self.assertEqual(result.simulation_end_time, 5.0)
        self.assertEqual(result.actual_end_time, 5.0)
        
        # 로그가 캡처되었는지 확인
        logs = executor.get_logs()
        self.assertIsInstance(logs, list)
    
    def test_run_simulation_without_log_capture(self):
        """로그 캡처 없이 시뮬레이션 실행 테스트"""
        # Given: 실행기 생성
        executor = SimulationExecutor(self.integrator)
        
        # When: 로그 캡처 없이 시뮬레이션 실행
        result = executor.run_simulation(until=3.0, capture_logs=False)
        
        # Then: 결과 검증
        self.assertIsNotNone(result)
        self.assertTrue(result.success)
        self.assertEqual(result.simulation_end_time, 3.0)
        self.assertEqual(result.actual_end_time, 3.0)
        
        # 로그는 비어있어야 함
        logs = executor.get_logs()
        self.assertEqual(len(logs), 0)
    
    def test_get_execution_summary(self):
        """실행 요약 정보 테스트"""
        # Given: 실행기 생성 및 시뮬레이션 실행
        executor = SimulationExecutor(self.integrator)
        executor.run_simulation(until=5.0)
        
        # When: 실행 요약 정보 조회
        summary = executor.get_execution_summary()
        
        # Then: 요약 정보 검증
        self.assertIn('execution_status', summary)
        self.assertIn('execution_duration', summary)
        self.assertIn('simulation_times', summary)
        self.assertIn('object_counts', summary)
        self.assertIn('collected_data_counts', summary)
        
        self.assertEqual(summary['execution_status'], 'success')
        self.assertIsNotNone(summary['execution_duration'])
        self.assertEqual(summary['simulation_times']['target_end_time'], 5.0)
        self.assertEqual(summary['simulation_times']['actual_end_time'], 5.0)
    
    def test_get_execution_summary_before_execution(self):
        """실행 전 실행 요약 정보 테스트"""
        # Given: 실행기 생성 (시뮬레이션 실행 안 함)
        executor = SimulationExecutor(self.integrator)
        
        # When: 실행 요약 정보 조회
        summary = executor.get_execution_summary()
        
        # Then: 실행되지 않음 상태 반환
        self.assertEqual(summary['status'], 'not_executed')
    
    def test_event_and_metric_collection(self):
        """이벤트 및 메트릭 수집 테스트"""
        # Given: 실행기와 콜백 설정
        executor = SimulationExecutor(self.integrator)
        
        collected_events = []
        collected_metrics = {}
        
        def event_callback(time, event_name, data):
            collected_events.append((time, event_name, data))
        
        def metric_callback(metric_name, value):
            collected_metrics[metric_name] = value
        
        executor.add_event_callback(event_callback)
        executor.add_metric_callback(metric_callback)
        
        # When: 시뮬레이션 실행
        result = executor.run_simulation(until=2.0, collect_metrics=True)
        
        # Then: 이벤트와 메트릭이 수집되었는지 확인
        self.assertTrue(result.success)
        self.assertGreater(len(collected_events), 0)
        self.assertGreater(len(collected_metrics), 0)
        
        # 결과 객체에도 이벤트와 메트릭이 저장되었는지 확인
        self.assertGreater(len(result.events), 0)
        self.assertGreater(len(result.metrics), 0)


class TestExecuteCompleteSimulationFunction(unittest.TestCase):
    """execute_complete_simulation 편의 함수 테스트"""
    
    def test_execute_complete_simulation_function(self):
        """완전한 시뮬레이션 실행 편의 함수 테스트"""
        # Given: 시뮬레이션 환경과 통합기
        sim_env = create_simulation_environment(simulation_end_time=5.0)
        integrator = SimulationIntegrator(sim_env)
        
        # 테스트용 객체 추가
        mock_resources = {'test_resource': Mock(name='TestResource')}
        simulation_objects = {'resources': mock_resources, 'processes': {}, 'flows': {}}
        integrator.integrate_simulation_objects(simulation_objects)
        
        # When: 편의 함수로 시뮬레이션 실행
        result = execute_complete_simulation(sim_env, integrator, until=3.0)
        
        # Then: 결과 검증
        self.assertIsNotNone(result)
        self.assertIsInstance(result, SimulationResult)
        self.assertTrue(result.success)
        self.assertEqual(result.simulation_end_time, 3.0)
        self.assertEqual(result.actual_end_time, 3.0)


class TestCompleteSimulationWorkflow(unittest.TestCase):
    """완전한 시뮬레이션 워크플로우 통합 테스트"""
    
    def test_complete_workflow_with_predefined_output(self):
        """
        사전 정의된 출력을 가진 완전한 시뮬레이션 워크플로우 테스트
        Task 6.3의 테스트 전략 핵심 요구사항 검증
        """
        print("\\n=== 완전한 시뮬레이션 워크플로우 테스트 시작 ===")
        
        # Given: 완전한 시뮬레이션 설정
        sim_env = create_simulation_environment(
            simulation_end_time=15.0,
            random_seed=12345
        )
        integrator = SimulationIntegrator(sim_env)
        
        # 사전 정의된 출력을 생성하는 테스트 프로세스 생성
        def predefined_output_process(env):
            print(f"사전 정의된 프로세스 시작: 시간 {env.now}")
            yield env.timeout(3.0)
            print(f"첫 번째 단계 완료: 시간 {env.now}")
            yield env.timeout(2.0)
            print(f"두 번째 단계 완료: 시간 {env.now}")
            yield env.timeout(5.0)
            print(f"사전 정의된 프로세스 완료: 시간 {env.now}")
        
        # 테스트 프로세스를 통합기에 추가
        integrator.add_custom_process("predefined_process", predefined_output_process)
        
        # When: 시뮬레이션 실행
        executor = SimulationExecutor(integrator)
        result = executor.run_simulation(until=15.0, capture_logs=True, collect_metrics=True)
        
        # Then: Task 6.3의 핵심 요구사항 검증
        
        # 1. env.run() 명령이 실행되었는지 확인 (시뮬레이션이 실제로 진행됨)
        self.assertTrue(result.success, "시뮬레이션이 성공적으로 실행되어야 함")
        self.assertEqual(result.actual_end_time, 15.0, "시뮬레이션이 15시간까지 실행되어야 함")
        
        # 2. 사전 정의된 로그 메시지가 올바르게 캡처되었는지 확인
        logs = executor.get_logs()
        self.assertGreater(len(logs), 0, "로그가 캡처되어야 함")
        
        # 사전 정의된 출력 메시지 확인
        log_text = " ".join(logs)
        self.assertIn("사전 정의된 프로세스 시작", log_text, "시작 메시지가 캡처되어야 함")
        self.assertIn("첫 번째 단계 완료", log_text, "첫 번째 단계 완료 메시지가 캡처되어야 함")
        self.assertIn("두 번째 단계 완료", log_text, "두 번째 단계 완료 메시지가 캡처되어야 함")
        self.assertIn("사전 정의된 프로세스 완료", log_text, "완료 메시지가 캡처되어야 함")
        
        # 3. 완료 시간이 정확히 캡처되었는지 확인
        self.assertIsNotNone(result.execution_duration, "실행 시간이 기록되어야 함")
        self.assertGreaterEqual(result.execution_duration, 0, "실행 시간은 0 이상이어야 함")
        
        # 4. 메트릭과 이벤트가 수집되었는지 확인
        metrics = executor.get_metrics()
        events = executor.get_events()
        self.assertGreater(len(metrics), 0, "메트릭이 수집되어야 함")
        self.assertGreater(len(events), 0, "이벤트가 수집되어야 함")
        
        # 5. 시뮬레이션 상태 확인
        summary = executor.get_execution_summary()
        self.assertEqual(summary['execution_status'], 'success', "실행 상태가 성공이어야 함")
        
        print(f"✅ 시뮬레이션 성공적으로 완료!")
        print(f"   - 실행 시간: {result.execution_duration:.3f}초")
        print(f"   - 시뮬레이션 완료 시간: {result.actual_end_time}")
        print(f"   - 캡처된 로그 수: {len(logs)}")
        print(f"   - 수집된 메트릭 수: {len(metrics)}")
        print(f"   - 수집된 이벤트 수: {len(events)}")
        print("=== 완전한 시뮬레이션 워크플로우 테스트 완료 ===\\n")


if __name__ == '__main__':
    # 테스트 실행
    print("시뮬레이션 실행기 테스트를 시작합니다...")
    unittest.main(verbosity=2)