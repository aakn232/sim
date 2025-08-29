"""
시뮬레이션 환경 초기화 테스트 모듈

Task 6.1의 테스트 전략에 따라 SimPy 환경 객체가 성공적으로 생성되고
특정 종료 시간으로 설정될 수 있는지 확인하는 단위 테스트를 포함합니다.
"""

import unittest
import simpy
from simulation_environment import SimulationEnvironment, create_simulation_environment


class TestSimulationEnvironment(unittest.TestCase):
    """SimulationEnvironment 클래스에 대한 단위 테스트"""
    
    def setUp(self):
        """각 테스트 전에 실행되는 설정"""
        self.sim_env = SimulationEnvironment()
    
    def test_initialize_environment_creates_simpy_environment(self):
        """SimPy 환경 객체가 성공적으로 생성되는지 테스트"""
        # When: 환경을 초기화
        env = self.sim_env.initialize_environment()
        
        # Then: SimPy 환경이 생성되었는지 확인
        self.assertIsInstance(env, simpy.Environment)
        self.assertTrue(self.sim_env.is_initialized())
        self.assertIsNotNone(self.sim_env.get_environment())
    
    def test_configure_environment_with_end_time(self):
        """특정 종료 시간으로 환경이 설정되는지 테스트"""
        # Given: 종료 시간 설정
        end_time = 1000.0
        
        # When: 환경을 초기화하고 종료 시간 설정
        self.sim_env.initialize_environment(simulation_end_time=end_time)
        
        # Then: 종료 시간이 올바르게 설정되었는지 확인
        config = self.sim_env.get_config()
        self.assertEqual(config['simulation_end_time'], end_time)
    
    def test_configure_environment_with_random_seed(self):
        """랜덤 시드가 올바르게 설정되는지 테스트"""
        # Given: 랜덤 시드 설정
        random_seed = 12345
        
        # When: 환경을 초기화하고 랜덤 시드 설정
        self.sim_env.initialize_environment(random_seed=random_seed)
        
        # Then: 랜덤 시드가 올바르게 설정되었는지 확인
        config = self.sim_env.get_config()
        self.assertEqual(config['random_seed'], random_seed)
    
    def test_configure_global_parameters(self):
        """전역 파라미터가 올바르게 설정되는지 테스트"""
        # Given: 환경 초기화
        self.sim_env.initialize_environment()
        
        # When: 전역 파라미터 설정
        params = {
            'batch_size': 10,
            'machine_capacity': 5.0,
            'debug_mode': True,
            'scenario_name': 'refrigerator_manufacturing'
        }
        self.sim_env.configure_environment(**params)
        
        # Then: 파라미터가 올바르게 설정되었는지 확인
        for key, expected_value in params.items():
            self.assertEqual(self.sim_env.get_config(key), expected_value)
    
    def test_get_current_time_initially_zero(self):
        """초기 시뮬레이션 시간이 0인지 테스트"""
        # When: 환경 초기화
        self.sim_env.initialize_environment()
        
        # Then: 현재 시간이 0인지 확인
        self.assertEqual(self.sim_env.get_current_time(), 0.0)
    
    def test_get_current_time_with_initial_time(self):
        """시작 시간을 설정했을 때 올바른지 테스트"""
        # Given: 시작 시간 설정
        initial_time = 50.0
        
        # When: 환경을 초기화
        self.sim_env.initialize_environment(initial_time=initial_time)
        
        # Then: 현재 시간이 시작 시간과 같은지 확인
        self.assertEqual(self.sim_env.get_current_time(), initial_time)
    
    def test_validate_configuration_with_valid_settings(self):
        """유효한 설정에 대한 검증 테스트"""
        # When: 유효한 설정으로 환경 초기화
        self.sim_env.initialize_environment(simulation_end_time=1000.0)
        
        # Then: 설정이 유효한지 확인
        self.assertTrue(self.sim_env.validate_configuration())
    
    def test_validate_configuration_with_invalid_end_time(self):
        """무효한 종료 시간 설정에 대한 검증 테스트"""
        # When: 무효한 종료 시간으로 환경 초기화
        self.sim_env.initialize_environment(simulation_end_time=-10.0)
        
        # Then: 설정이 무효한지 확인
        self.assertFalse(self.sim_env.validate_configuration())
    
    def test_reset_environment(self):
        """환경 리셋 기능 테스트"""
        # Given: 환경 초기화 및 설정
        self.sim_env.initialize_environment(simulation_end_time=1000.0)
        self.sim_env.configure_environment(batch_size=10)
        
        # When: 환경 리셋
        self.sim_env.reset_environment()
        
        # Then: 환경이 리셋되었는지 확인
        self.assertFalse(self.sim_env.is_initialized())
        self.assertEqual(len(self.sim_env.get_config()), 0)
    
    def test_get_environment_info(self):
        """환경 정보 조회 기능 테스트"""
        # Given: 환경 초기화
        self.sim_env.initialize_environment(simulation_end_time=500.0, random_seed=123)
        
        # When: 환경 정보 조회
        info = self.sim_env.get_environment_info()
        
        # Then: 정보가 올바르게 반환되는지 확인
        self.assertTrue(info['is_initialized'])
        self.assertEqual(info['current_time'], 0.0)
        self.assertIn('simulation_end_time', info['configuration'])
        self.assertIn('random_seed', info['configuration'])
    
    def test_error_handling_uninitialized_environment(self):
        """초기화되지 않은 환경에 대한 오류 처리 테스트"""
        # When & Then: 초기화되지 않은 상태에서 환경 조회 시 오류 발생
        with self.assertRaises(RuntimeError):
            self.sim_env.get_environment()
        
        with self.assertRaises(RuntimeError):
            self.sim_env.get_current_time()
        
        with self.assertRaises(RuntimeError):
            self.sim_env.configure_environment(test_param=True)


class TestCreateSimulationEnvironmentFunction(unittest.TestCase):
    """create_simulation_environment 편의 함수에 대한 테스트"""
    
    def test_create_simulation_environment_with_parameters(self):
        """파라미터를 포함한 환경 생성 테스트"""
        # When: 파라미터와 함께 환경 생성
        sim_env = create_simulation_environment(
            simulation_end_time=2000.0,
            random_seed=456,
            scenario_name='test_scenario',
            debug_mode=False
        )
        
        # Then: 환경이 올바르게 생성되고 설정되었는지 확인
        self.assertTrue(sim_env.is_initialized())
        self.assertEqual(sim_env.get_config('simulation_end_time'), 2000.0)
        self.assertEqual(sim_env.get_config('random_seed'), 456)
        self.assertEqual(sim_env.get_config('scenario_name'), 'test_scenario')
        self.assertEqual(sim_env.get_config('debug_mode'), False)
    
    def test_create_simulation_environment_minimal_parameters(self):
        """최소 파라미터로 환경 생성 테스트"""
        # When: 기본 설정으로 환경 생성
        sim_env = create_simulation_environment()
        
        # Then: 환경이 올바르게 생성되었는지 확인
        self.assertTrue(sim_env.is_initialized())
        self.assertIsNotNone(sim_env.get_environment())


if __name__ == '__main__':
    # 테스트 실행
    print("시뮬레이션 환경 초기화 테스트를 시작합니다...")
    unittest.main(verbosity=2)