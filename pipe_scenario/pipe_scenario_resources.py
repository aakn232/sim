# -*- coding: utf-8 -*-
"""
파이프라인 시나리오용 Resource 정의 모듈

기존 scenario_resources.py를 그대로 재사용합니다.
파이프라인 시나리오는 동일한 자원을 사용하되, 사용 패턴만 변경합니다.
"""

import os
import sys

# 프로젝트 루트를 파이썬 모듈 검색 경로에 추가
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

# 기존 scenario_resources의 모든 기능을 그대로 import
from scenario.scenario_resources import create_all_resources

# 파이프라인에서도 동일한 자원 생성 함수 사용
def create_all_pipeline_resources(env):
    """파이프라인 시나리오용 모든 자원 생성 (기존과 동일)
    
    Args:
        env: SimPy 환경
        
    Returns:
        dict: 모든 자원이 포함된 딕셔너리 (scenario_resources와 동일 구조)
    """
    return create_all_resources(env)