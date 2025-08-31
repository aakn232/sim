"""
테스트 패키지

이 패키지는 manufacturing-simulation-framework의 모든 테스트를 포함합니다.
"""

__version__ = "1.0.0"
__author__ = "시뮬레이션 자동생성 시스템"

# 하위 패키지들을 쉽게 임포트할 수 있도록 설정
from . import resource_builder
from . import auto_gen

__all__ = [
    'resource_builder',
    'auto_gen'
]
