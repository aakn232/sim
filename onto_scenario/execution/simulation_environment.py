"""
시뮬레이션 환경 초기화 및 설정 모듈

이 모듈은 ontology 기반 자동 시뮬레이션 생성 시스템을 위한 
SimPy 환경의 초기화 및 설정을 담당합니다.
"""

import simpy
from typing import Optional, Dict, Any, Union
import random


class SimulationEnvironment:
    """
    온톨로지 기반 시뮬레이션을 위한 SimPy 환경 초기화 및 설정 클래스
    
    이 클래스는 Task 6.1의 요구사항에 따라 SimPy 환경을 초기화하고
    전역 시뮬레이션 파라미터를 설정하는 기능을 제공합니다.
    """
    
    def __init__(self):
        """초기화"""
        self.env: Optional[simpy.Environment] = None
        self.config: Dict[str, Any] = {}
        self._is_initialized = False
    
    def initialize_environment(
        self, 
        simulation_end_time: Optional[float] = None,
        random_seed: Optional[int] = None,
        initial_time: float = 0.0
    ) -> simpy.Environment:
        """
        SimPy 환경을 초기화합니다.
        
        Args:
            simulation_end_time: 시뮬레이션 종료 시간 (None이면 무한 실행)
            random_seed: 랜덤 시드 (재현 가능한 결과를 위해 사용)
            initial_time: 시뮬레이션 시작 시간 (기본값: 0.0)
            
        Returns:
            simpy.Environment: 초기화된 SimPy 환경
        """
        # 기존 환경이 있으면 초기화
        if self._is_initialized:
            self.reset_environment()
        
        # 랜덤 시드 설정
        if random_seed is not None:
            random.seed(random_seed)
            self.config['random_seed'] = random_seed
        
        # SimPy 환경 생성
        self.env = simpy.Environment(initial_time=initial_time)
        
        # 설정 저장
        self.config.update({
            'simulation_end_time': simulation_end_time,
            'initial_time': initial_time,
            'initialized_at': self.env.now
        })
        
        self._is_initialized = True
        
        print(f"SimPy 환경이 초기화되었습니다. (시작시간: {initial_time}, 종료시간: {simulation_end_time})")
        
        return self.env
    
    def configure_environment(
        self, 
        **global_parameters: Union[str, int, float, bool]
    ) -> None:
        """
        전역 시뮬레이션 파라미터를 설정합니다.
        
        Args:
            **global_parameters: 설정할 전역 파라미터들
        """
        if not self._is_initialized:
            raise RuntimeError("환경이 초기화되지 않았습니다. initialize_environment()를 먼저 호출하세요.")
        
        # 전역 파라미터 업데이트
        self.config.update(global_parameters)
        
        print(f"전역 파라미터가 설정되었습니다: {list(global_parameters.keys())}")
    
    def get_environment(self) -> simpy.Environment:
        """
        현재 SimPy 환경을 반환합니다.
        
        Returns:
            simpy.Environment: 현재 환경
            
        Raises:
            RuntimeError: 환경이 초기화되지 않았을 때
        """
        if not self._is_initialized or self.env is None:
            raise RuntimeError("환경이 초기화되지 않았습니다. initialize_environment()를 먼저 호출하세요.")
        
        return self.env
    
    def get_config(self, key: Optional[str] = None) -> Union[Dict[str, Any], Any]:
        """
        설정 정보를 반환합니다.
        
        Args:
            key: 특정 설정 키 (None이면 전체 설정 반환)
            
        Returns:
            설정 값 또는 전체 설정 딕셔너리
        """
        if key is None:
            return self.config.copy()
        return self.config.get(key)
    
    def is_initialized(self) -> bool:
        """
        환경이 초기화되었는지 확인합니다.
        
        Returns:
            bool: 초기화 여부
        """
        return self._is_initialized and self.env is not None
    
    def get_current_time(self) -> float:
        """
        현재 시뮬레이션 시간을 반환합니다.
        
        Returns:
            float: 현재 시뮬레이션 시간
            
        Raises:
            RuntimeError: 환경이 초기화되지 않았을 때
        """
        if not self._is_initialized or self.env is None:
            raise RuntimeError("환경이 초기화되지 않았습니다.")
        
        return self.env.now
    
    def reset_environment(self) -> None:
        """
        환경을 리셋합니다.
        """
        self.env = None
        self.config.clear()
        self._is_initialized = False
        
        print("시뮬레이션 환경이 리셋되었습니다.")
    
    def validate_configuration(self) -> bool:
        """
        현재 설정이 유효한지 확인합니다.
        
        Returns:
            bool: 설정 유효성 여부
        """
        if not self._is_initialized:
            return False
        
        # 기본적인 유효성 검사
        simulation_end_time = self.config.get('simulation_end_time')
        if simulation_end_time is not None and simulation_end_time <= 0:
            print("경고: 시뮬레이션 종료 시간이 0 이하입니다.")
            return False
        
        return True
    
    def get_environment_info(self) -> Dict[str, Any]:
        """
        환경 정보를 반환합니다.
        
        Returns:
            Dict[str, Any]: 환경 정보 딕셔너리
        """
        info = {
            'is_initialized': self._is_initialized,
            'current_time': self.env.now if self.env else None,
            'configuration': self.config.copy()
        }
        
        return info


def create_simulation_environment(
    simulation_end_time: Optional[float] = None,
    random_seed: Optional[int] = None,
    **global_parameters: Union[str, int, float, bool]
) -> SimulationEnvironment:
    """
    시뮬레이션 환경을 생성하고 초기화하는 편의 함수
    
    Args:
        simulation_end_time: 시뮬레이션 종료 시간
        random_seed: 랜덤 시드
        **global_parameters: 추가 전역 파라미터들
        
    Returns:
        SimulationEnvironment: 초기화된 시뮬레이션 환경
    """
    sim_env = SimulationEnvironment()
    sim_env.initialize_environment(
        simulation_end_time=simulation_end_time,
        random_seed=random_seed
    )
    
    if global_parameters:
        sim_env.configure_environment(**global_parameters)
    
    return sim_env