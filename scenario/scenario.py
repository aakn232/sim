# -*- coding: utf-8 -*-
"""
파이프라인 기반 냉장고 제조공정 시뮬레이션 시나리오

기존의 Unit 기반 병렬 처리 방식을 개별 공정 기반 파이프라인으로 변환하여
진정한 제조 파이프라인을 구현합니다. 4개 라인 각각에서 연속적인 주문이 
개별 공정을 순차적으로 통과하면서 동시에 여러 주문이 처리됩니다.

파이프라인 효과:
- 시간 0:   4개 라인의 첫 번째 주문들이 각각 Blanking 시작
- 시간 10:  첫 번째 주문들이 Drawing으로 이동, 두 번째 주문들이 Blanking 시작
- 시간 20:  첫 번째 주문들이 Piercing으로 이동, 두 번째 주문들이 Drawing으로 이동, 세 번째 주문들이 Blanking 시작
- ...
"""

import os
import sys
from datetime import datetime

# 프로젝트 루트를 파이썬 모듈 검색 경로에 추가
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

# 로깅, 시뮬레이션 엔진, 리소스 매니저
from src.utils.log_util import LogContext, log_execution, quick_log
import simpy
from src.core.simulation_engine import SimulationEngine
from src.core.resource_manager import ResourceManager

# 파이프라인 시나리오 모듈들 (같은 디렉터리)
from scenario_resources import create_all_resources
from scenario_processes import (
    create_pipeline_scenario_components,
    start_all_pipeline_generators,
)


def create_pipeline_refrigerator_scenario():
    """파이프라인 기반 냉장고 제조공정 시나리오의 모든 자원과 프로세스를 생성합니다.

    반환값에는 환경(env), 시뮬레이션 엔진(engine), 파이프라인 워크플로우,
    자재 보충 관리자(material_supply_manager), 등록된 운송 프로세스 수(transport_count)가 포함됩니다.
    """

    print("### 파이프라인 기반 냉장고 제조공정 시뮬레이션 초기화 ###")

    env = simpy.Environment()
    engine = SimulationEngine(env)
    resource_manager = ResourceManager(env)

    # --- 1. 자원(Resource) 등록 ---
    # ResourceManager는 자동으로 자원을 등록하므로 별도 등록 불필요

    # --- 2. 모든 Resource 생성 (기존과 동일) ---
    all_resources = create_all_resources(env, resource_manager)

    # --- 3. 파이프라인 컴포넌트 생성 ---
    pipeline_components = create_pipeline_scenario_components(
        env, all_resources, resource_manager
    )

    pipeline_workflows = pipeline_components['pipeline_workflows']
    material_supply_manager = pipeline_components['material_supply_manager']
    transport_count = pipeline_components['transport_count']

    # --- 4. 초기 원자재 공급 설정 ---
    from scenario_processes import setup_initial_material_supply
    unit1_lines = [workflow for workflow in pipeline_workflows if 'Unit1' in workflow.process_name]
    setup_initial_material_supply(env, unit1_lines, all_resources)

    print("\n파이프라인 시나리오 구성 완료:")
    print(f"   - 파이프라인 워크플로우: {len(pipeline_workflows)}개 라인")
    print("   - 각 라인별 개별 공정 순차 연결: Unit1 → Unit2 → Unit3")
    print("   - 연속 주문 공급 시스템: 각 라인마다 10시간 간격")
    print(f"   - 자동화 운송 시스템: {transport_count}개 프로세스 등록")
    print("   - 완전 자동화 공정: 모든 제조 및 운송 작업이 기계에 의해 수행")
    print("   - 초기 원자재 공급: 각 라인의 첫 번째 공정에 원자재 공급 완료")

    return {
        'env': env,
        'engine': engine,
        'pipeline_workflows': pipeline_workflows,
        'material_supply_manager': material_supply_manager,
        'transport_count': transport_count,
    }


@log_execution("pipeline_scenario")
def main():
    """메인 실행 함수 - 파이프라인 방식으로 시뮬레이션 실행"""
    print("### 파이프라인 기반 냉장고 제조공정 시뮬레이션 시작 ###")
    
    # 파이프라인 시나리오 생성
    scenario_data = create_pipeline_refrigerator_scenario()
    env = scenario_data['env']
    engine = scenario_data['engine']
    pipeline_workflows = scenario_data['pipeline_workflows']
    
    print("\n### 파이프라인 연속 주문 공급 시작 ###")
    print("4개 라인에서 각각 연속적인 주문이 파이프라인을 통과합니다...")
    print("예상 파이프라인 흐름:")
    print("  - 시간 0:   4개 라인 모두 첫 번째 Blanking 시작")
    print("  - 시간 10:  첫 번째 주문들이 Drawing으로 이동, 두 번째 주문들이 Blanking 시작")
    print("  - 시간 20:  첫 번째 주문들이 Piercing으로 이동, 두 번째 주문들이 Drawing으로, 세 번째 주문들이 Blanking 시작")
    print("  - ...       모든 공정에서 동시에 서로 다른 주문들이 처리됨")
    
    # === 핵심: 4개 라인에 각각 연속 주문 공급 시작 ===
    generator_processes = start_all_pipeline_generators(env, pipeline_workflows)
    
    print(f"\n### 파이프라인 시뮬레이션 실행 ###")
    print("파이프라인 효과 관찰을 위해 500시간 동안 실행합니다...")

    # 파이프라인 효과를 충분히 관찰할 수 있도록 500시간 실행
    engine.run(until=500)
    
    print(f"\n### 파이프라인 시뮬레이션 완료 ###")
    print(f"실행된 연속 주문 생성기: {len(generator_processes)}개")
    print("모든 로그가 자동으로 MD 파일로 저장되었습니다.")
    print("\n파이프라인 vs 기존 순차 방식 비교:")
    print("  - 기존: 주문1 완료 후 주문2 시작 (순차 처리)")
    print("  - 파이프라인: 모든 공정에서 동시에 서로 다른 주문 처리 (병렬 처리)")


if __name__ == "__main__":
    main()