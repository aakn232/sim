"""
시뮬레이션 실행 및 결과 수집 모듈

Task 6.3의 요구사항에 따라 env.run()을 통해 시뮬레이션을 실행하고,
실행 중 생성되는 로그, 메트릭 및 기타 출력을 구조화된 형태로 수집하는 기능을 제공합니다.
"""

import simpy
from typing import Dict, List, Any, Optional, Callable, Union
from dataclasses import dataclass, field
from datetime import datetime
import time
import io
import sys
import contextlib
import json
from simulation_environment import SimulationEnvironment
from simulation_integration import SimulationIntegrator


@dataclass
class SimulationResult:
    """시뮬레이션 실행 결과를 담는 데이터 클래스"""
    
    # 실행 정보
    start_time: datetime = field(default_factory=datetime.now)
    end_time: Optional[datetime] = None
    execution_duration: Optional[float] = None
    
    # 시뮬레이션 정보
    simulation_end_time: Optional[float] = None
    actual_end_time: float = 0.0
    total_processes: int = 0
    total_flows: int = 0
    total_resources: int = 0
    
    # 실행 결과
    success: bool = False
    error_message: Optional[str] = None
    
    # 수집된 데이터
    logs: List[str] = field(default_factory=list)
    metrics: Dict[str, Any] = field(default_factory=dict)
    events: List[Dict[str, Any]] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        """결과를 딕셔너리로 변환"""
        return {
            'execution_info': {
                'start_time': self.start_time.isoformat(),
                'end_time': self.end_time.isoformat() if self.end_time else None,
                'execution_duration': self.execution_duration,
                'success': self.success,
                'error_message': self.error_message
            },
            'simulation_info': {
                'simulation_end_time': self.simulation_end_time,
                'actual_end_time': self.actual_end_time,
                'total_processes': self.total_processes,
                'total_flows': self.total_flows,
                'total_resources': self.total_resources
            },
            'collected_data': {
                'logs': self.logs,
                'metrics': self.metrics,
                'events': self.events
            }
        }
    
    def save_to_json(self, filepath: str) -> None:
        """결과를 JSON 파일로 저장"""
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(self.to_dict(), f, indent=2, ensure_ascii=False)


class LogCapture:
    """시뮬레이션 실행 중 출력되는 로그를 캡처하는 클래스"""
    
    def __init__(self):
        self.logs = []
        self.old_stdout = None
        self.string_io = None
    
    def __enter__(self):
        """컨텍스트 매니저 진입"""
        self.old_stdout = sys.stdout
        self.string_io = io.StringIO()
        sys.stdout = self.string_io
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """컨텍스트 매니저 종료"""
        if self.string_io:
            output = self.string_io.getvalue()
            if output.strip():
                self.logs.extend(output.strip().split('\n'))
        
        if self.old_stdout:
            sys.stdout = self.old_stdout
    
    def get_logs(self) -> List[str]:
        """캡처된 로그 반환"""
        return self.logs.copy()


class SimulationExecutor:
    """
    시뮬레이션 실행 및 결과 수집을 담당하는 클래스
    
    Task 6.3의 요구사항에 따라 env.run()을 호출하여 시뮬레이션을 실행하고,
    실행 중 생성되는 로그, 메트릭 및 출력을 구조화된 형태로 수집합니다.
    """
    
    def __init__(self, integrator: SimulationIntegrator):
        """
        초기화
        
        Args:
            integrator: 시뮬레이션 객체가 통합된 SimulationIntegrator
        """
        if not integrator.is_all_integrated():
            raise ValueError("시뮬레이션 객체들이 통합되지 않았습니다.")
        
        self.integrator = integrator
        self.simulation_env = integrator.simulation_env
        self.env = integrator.env
        self.result = None
        
        # 이벤트 추적을 위한 콜백
        self.event_callbacks = []
        self.metric_callbacks = []
        
        print("시뮬레이션 실행기가 초기화되었습니다.")
    
    def add_event_callback(self, callback: Callable[[float, str, Dict[str, Any]], None]) -> None:
        """
        이벤트 발생 시 호출될 콜백 함수 등록
        
        Args:
            callback: (시간, 이벤트명, 데이터) -> None 형태의 콜백 함수
        """
        self.event_callbacks.append(callback)
    
    def add_metric_callback(self, callback: Callable[[str, Any], None]) -> None:
        """
        메트릭 수집을 위한 콜백 함수 등록
        
        Args:
            callback: (메트릭명, 값) -> None 형태의 콜백 함수
        """
        self.metric_callbacks.append(callback)
    
    def _trigger_event(self, event_name: str, data: Dict[str, Any] = None) -> None:
        """
        이벤트 발생을 트리거
        
        Args:
            event_name: 이벤트 이름
            data: 이벤트 데이터
        """
        current_time = self.env.now
        event_data = data or {}
        
        for callback in self.event_callbacks:
            try:
                callback(current_time, event_name, event_data)
            except Exception as e:
                print(f"이벤트 콜백 실행 오류: {e}")
    
    def _collect_metric(self, metric_name: str, value: Any) -> None:
        """
        메트릭 수집
        
        Args:
            metric_name: 메트릭 이름
            value: 메트릭 값
        """
        for callback in self.metric_callbacks:
            try:
                callback(metric_name, value)
            except Exception as e:
                print(f"메트릭 콜백 실행 오류: {e}")
    
    def run_simulation(
        self, 
        until: Optional[float] = None,
        capture_logs: bool = True,
        collect_metrics: bool = True
    ) -> SimulationResult:
        """
        시뮬레이션을 실행하고 결과를 수집
        
        Args:
            until: 시뮬레이션 종료 시간 (None이면 설정된 종료 시간 사용)
            capture_logs: 로그 캡처 여부
            collect_metrics: 메트릭 수집 여부
        
        Returns:
            SimulationResult: 실행 결과
        """
        # 결과 객체 초기화
        self.result = SimulationResult()
        
        # 시뮬레이션 정보 설정
        config = self.simulation_env.get_config()
        simulation_end_time = until or config.get('simulation_end_time')
        
        self.result.simulation_end_time = simulation_end_time
        self.result.total_processes = len(self.integrator.registered_processes)
        self.result.total_flows = len(self.integrator.registered_flows)
        self.result.total_resources = len(self.integrator.resource_registry)
        
        print(f"🚀 시뮬레이션 실행 시작")
        print(f"   - 종료 시간: {simulation_end_time}")
        print(f"   - 등록된 프로세스: {self.result.total_processes}개")
        print(f"   - 등록된 플로우: {self.result.total_flows}개")
        print(f"   - 등록된 리소스: {self.result.total_resources}개")
        
        # 이벤트 및 메트릭 수집 설정
        if collect_metrics:
            self._setup_metric_collection()
        
        # 실행 시작 시간 기록
        execution_start_time = time.time()
        self.result.start_time = datetime.now()
        
        try:
            if capture_logs:
                # 로그 캡처와 함께 실행
                with LogCapture() as log_capture:
                    self._trigger_event("simulation_start", {
                        "end_time": simulation_end_time,
                        "processes": self.result.total_processes,
                        "flows": self.result.total_flows
                    })
                    
                    # 시뮬레이션 실행
                    self.env.run(until=simulation_end_time)
                    
                    self._trigger_event("simulation_end", {
                        "actual_end_time": self.env.now
                    })
                
                # 캡처된 로그 저장
                self.result.logs = log_capture.get_logs()
            else:
                # 로그 캡처 없이 실행
                self._trigger_event("simulation_start", {
                    "end_time": simulation_end_time,
                    "processes": self.result.total_processes,
                    "flows": self.result.total_flows
                })
                
                # 시뮬레이션 실행
                self.env.run(until=simulation_end_time)
                
                self._trigger_event("simulation_end", {
                    "actual_end_time": self.env.now
                })
            
            # 실행 성공
            self.result.success = True
            self.result.actual_end_time = self.env.now
            
            print(f"✅ 시뮬레이션 실행 완료!")
            print(f"   - 실제 종료 시간: {self.result.actual_end_time}")
            
        except Exception as e:
            # 실행 실패
            self.result.success = False
            self.result.error_message = str(e)
            print(f"❌ 시뮬레이션 실행 실패: {e}")
        
        finally:
            # 실행 종료 시간 및 소요 시간 계산
            execution_end_time = time.time()
            self.result.end_time = datetime.now()
            self.result.execution_duration = execution_end_time - execution_start_time
            
            print(f"⏱️ 실행 소요 시간: {self.result.execution_duration:.3f}초")
        
        return self.result
    
    def _setup_metric_collection(self) -> None:
        """메트릭 수집 설정"""
        def collect_event_metrics(time: float, event_name: str, data: Dict[str, Any]):
            """이벤트를 메트릭으로 수집"""
            if self.result:
                self.result.events.append({
                    'time': time,
                    'event': event_name,
                    'data': data
                })
        
        def collect_general_metrics(metric_name: str, value: Any):
            """일반 메트릭 수집"""
            if self.result:
                self.result.metrics[metric_name] = value
        
        # 콜백 등록
        self.add_event_callback(collect_event_metrics)
        self.add_metric_callback(collect_general_metrics)
        
        # 기본 메트릭 수집
        self._collect_metric("simulation_start_time", datetime.now().isoformat())
        self._collect_metric("initial_simpy_time", self.env.now)
    
    def get_execution_summary(self) -> Dict[str, Any]:
        """
        실행 요약 정보를 반환
        
        Returns:
            Dict[str, Any]: 실행 요약 정보
        """
        if not self.result:
            return {"status": "not_executed"}
        
        return {
            "execution_status": "success" if self.result.success else "failed",
            "execution_duration": self.result.execution_duration,
            "simulation_times": {
                "target_end_time": self.result.simulation_end_time,
                "actual_end_time": self.result.actual_end_time
            },
            "object_counts": {
                "processes": self.result.total_processes,
                "flows": self.result.total_flows,
                "resources": self.result.total_resources
            },
            "collected_data_counts": {
                "logs": len(self.result.logs),
                "metrics": len(self.result.metrics),
                "events": len(self.result.events)
            },
            "error_message": self.result.error_message
        }
    
    def run_simple_test_simulation(self) -> SimulationResult:
        """
        간단한 테스트 시뮬레이션 실행
        Task 6.3의 테스트 전략에 따른 구현
        
        Returns:
            SimulationResult: 실행 결과
        """
        print("🧪 간단한 테스트 시뮬레이션 실행")
        
        # 테스트용 간단한 프로세스 추가
        def test_process(env):
            print(f"테스트 프로세스 시작 (시간: {env.now})")
            yield env.timeout(5)  # 5시간 대기
            print(f"테스트 프로세스 완료 (시간: {env.now})")
        
        # 테스트 프로세스를 통합기에 추가
        self.integrator.add_custom_process("test_process", test_process)
        
        # 10시간 동안 시뮬레이션 실행
        result = self.run_simulation(until=10.0)
        
        return result
    
    def get_logs(self) -> List[str]:
        """
        수집된 로그 반환
        
        Returns:
            List[str]: 수집된 로그 목록
        """
        if self.result:
            return self.result.logs.copy()
        return []
    
    def get_metrics(self) -> Dict[str, Any]:
        """
        수집된 메트릭 반환
        
        Returns:
            Dict[str, Any]: 수집된 메트릭
        """
        if self.result:
            return self.result.metrics.copy()
        return {}
    
    def get_events(self) -> List[Dict[str, Any]]:
        """
        수집된 이벤트 반환
        
        Returns:
            List[Dict[str, Any]]: 수집된 이벤트 목록
        """
        if self.result:
            return self.result.events.copy()
        return []


def execute_complete_simulation(
    simulation_env: SimulationEnvironment,
    integrator: SimulationIntegrator,
    until: Optional[float] = None,
    capture_logs: bool = True
) -> SimulationResult:
    """
    완전한 시뮬레이션 실행을 위한 편의 함수
    
    Args:
        simulation_env: 시뮬레이션 환경
        integrator: 시뮬레이션 통합기
        until: 시뮬레이션 종료 시간
        capture_logs: 로그 캡처 여부
    
    Returns:
        SimulationResult: 실행 결과
    """
    executor = SimulationExecutor(integrator)
    return executor.run_simulation(until=until, capture_logs=capture_logs)