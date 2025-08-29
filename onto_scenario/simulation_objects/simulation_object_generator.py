# -*- coding: utf-8 -*-
"""
통합 시뮬레이션 객체 생성기

JSON/YAML 데이터에서 리소스, 프로세스, 플로우 객체를 모두 자동 생성하는 통합 모듈
"""

import sys
import os
from typing import Dict, List, Any, Tuple

# 프로젝트 루트를 모듈 경로에 추가
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, project_root)

import simpy
from resource_generator import ResourceObjectGenerator
from process_generator import ProcessObjectGenerator, FlowObjectGenerator


class SimulationObjectGenerator:
    """
    JSON/YAML 데이터에서 시뮬레이션에 필요한 모든 객체들을 자동 생성하는 통합 클래스
    """
    
    def __init__(self, env: simpy.Environment):
        """
        통합 생성기 초기화
        
        Args:
            env: SimPy 시뮬레이션 환경
        """
        self.env = env
        self.resource_generator = ResourceObjectGenerator(env)
        self.created_resources = {}
        self.created_processes = {}
        self.created_flows = {}
        
        # 생성기들 (리소스 생성 후 초기화)
        self.process_generator = None
        self.flow_generator = None
    
    def generate_all_objects(self, simulation_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        시뮬레이션 데이터에서 모든 객체들을 생성
        
        Args:
            simulation_data: 파싱된 시뮬레이션 데이터 (resources, processes, flows 포함)
            
        Returns:
            Dict[str, Any]: 생성된 모든 객체들
        """
        print("🚀 통합 시뮬레이션 객체 생성 시작")
        
        # 1단계: 리소스 생성
        resources_data = simulation_data.get('resources', [])
        if resources_data:
            print("\n📦 1단계: 리소스 객체 생성")
            self.created_resources = self.resource_generator.generate_all_resources(resources_data)
        else:
            print("⚠️ 리소스 데이터가 없습니다.")
        
        # 2단계: 프로세스 생성 (리소스 의존성 있음)
        processes_data = simulation_data.get('processes', [])
        if processes_data and self.created_resources:
            print("\n⚙️ 2단계: 프로세스 객체 생성")
            self.process_generator = ProcessObjectGenerator(self.env, self.created_resources)
            self.created_processes = self.process_generator.generate_all_processes(processes_data)
        else:
            print("⚠️ 프로세스 데이터가 없거나 리소스가 생성되지 않았습니다.")
        
        # 3단계: 플로우 생성 (프로세스 의존성 있음)
        flows_data = simulation_data.get('flows', [])
        if flows_data and self.created_processes:
            print("\n🔄 3단계: 플로우 객체 생성")
            self.flow_generator = FlowObjectGenerator(self.created_processes)
            self.created_flows = self.flow_generator.generate_all_flows(flows_data)
        else:
            print("⚠️ 플로우 데이터가 없거나 프로세스가 생성되지 않았습니다.")
        
        print("\n🎯 통합 시뮬레이션 객체 생성 완료!")
        
        return {
            'resources': self.created_resources,
            'processes': self.created_processes,
            'flows': self.created_flows
        }
    
    def get_resource(self, resource_id: str):
        """리소스 ID로 리소스 객체 조회"""
        return self.resource_generator.get_resource(resource_id)
    
    def get_process(self, process_id: str):
        """프로세스 ID로 프로세스 객체 조회"""
        if self.process_generator:
            return self.process_generator.get_process(process_id)
        return None
    
    def get_flow(self, flow_id: str):
        """플로우 ID로 플로우 객체 조회"""
        if self.flow_generator:
            return self.flow_generator.get_flow(flow_id)
        return None
    
    def get_comprehensive_summary(self) -> Dict[str, Any]:
        """
        생성된 모든 객체들의 종합 요약 정보 반환
        
        Returns:
            Dict[str, Any]: 종합 요약 정보
        """
        resource_summary = self.resource_generator.get_summary() if self.created_resources else {}
        process_summary = self.process_generator.get_summary() if self.process_generator else {}
        flow_summary = self.flow_generator.get_summary() if self.flow_generator else {}
        
        return {
            'simulation_info': {
                'environment': f"SimPy Environment at {hex(id(self.env))}",
                'current_time': self.env.now,
                'total_objects_created': (
                    len(self.created_resources) + 
                    len(self.created_processes) + 
                    len(self.created_flows)
                )
            },
            'resources': resource_summary,
            'processes': process_summary,
            'flows': flow_summary,
            'generation_status': {
                'resources_generated': len(self.created_resources) > 0,
                'processes_generated': len(self.created_processes) > 0,
                'flows_generated': len(self.created_flows) > 0
            }
        }
    
    def validate_object_relationships(self) -> Dict[str, List[str]]:
        """
        생성된 객체들 간의 관계 유효성 검증
        
        Returns:
            Dict[str, List[str]]: 발견된 문제점들
        """
        issues = {
            'missing_resources': [],
            'missing_processes': [],
            'broken_dependencies': []
        }
        
        # 프로세스-리소스 관계 검증
        for process_id, process in self.created_processes.items():
            # required_machines 검증 (예시)
            if hasattr(process, 'machines'):
                for machine in process.machines:
                    if hasattr(machine, 'resource_id'):
                        if machine.resource_id not in self.created_resources:
                            issues['missing_resources'].append(
                                f"Process {process_id} requires missing resource {machine.resource_id}"
                            )
        
        # 플로우-프로세스 관계 검증
        for flow_id, flow in self.created_flows.items():
            if hasattr(flow, 'processes'):
                for process in flow.processes:
                    if hasattr(process, 'process_id'):
                        if process.process_id not in self.created_processes:
                            issues['missing_processes'].append(
                                f"Flow {flow_id} references missing process {process.process_id}"
                            )
        
        return issues


def create_simulation_from_data(simulation_data: Dict[str, Any]) -> Tuple[simpy.Environment, SimulationObjectGenerator]:
    """
    시뮬레이션 데이터에서 완전한 시뮬레이션 환경을 생성하는 편의 함수
    
    Args:
        simulation_data: 파싱된 시뮬레이션 데이터
        
    Returns:
        Tuple[simpy.Environment, SimulationObjectGenerator]: (환경, 객체 생성기)
    """
    # SimPy 환경 생성
    env = simpy.Environment()
    
    # 통합 객체 생성기로 모든 객체 생성
    generator = SimulationObjectGenerator(env)
    all_objects = generator.generate_all_objects(simulation_data)
    
    return env, generator


if __name__ == "__main__":
    """통합 테스트"""
    import json
    
    # 샘플 데이터 로드
    sample_data_path = os.path.join(
        os.path.dirname(__file__), 
        '..', 'input_data', 'refrigerator_manufacturing_sample.json'
    )
    
    try:
        if os.path.exists(sample_data_path):
            print("📖 샘플 데이터 로드 중...")
            with open(sample_data_path, 'r', encoding='utf-8') as f:
                simulation_data = json.load(f)
            
            # 통합 시뮬레이션 생성
            env, generator = create_simulation_from_data(simulation_data)
            
            # 종합 결과 출력
            print("\n" + "="*80)
            print("📊 종합 생성 결과")
            print("="*80)
            
            summary = generator.get_comprehensive_summary()
            for category, info in summary.items():
                print(f"\n🔹 {category.upper()}:")
                if isinstance(info, dict):
                    for key, value in info.items():
                        print(f"  {key}: {value}")
                else:
                    print(f"  {info}")
            
            # 관계 유효성 검증
            print(f"\n🔍 객체 관계 검증:")
            validation_issues = generator.validate_object_relationships()
            
            total_issues = sum(len(issues) for issues in validation_issues.values())
            if total_issues == 0:
                print("  ✅ 모든 객체 관계가 정상입니다!")
            else:
                print(f"  ⚠️ {total_issues}개의 문제를 발견했습니다:")
                for issue_type, issues in validation_issues.items():
                    if issues:
                        print(f"    {issue_type}:")
                        for issue in issues:
                            print(f"      - {issue}")
            
            print(f"\n🎉 통합 테스트 완료!")
            
        else:
            print(f"❌ 샘플 데이터 파일을 찾을 수 없습니다: {sample_data_path}")
            
    except Exception as e:
        print(f"❌ 통합 테스트 실패: {e}")
        import traceback
        traceback.print_exc()