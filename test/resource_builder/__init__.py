"""
ResourceBuilder 테스트 패키지

이 패키지는 ResourceBuilder 클래스의 다양한 테스트를 포함합니다.
"""

__version__ = "1.0.0"
__author__ = "시뮬레이션 자동생성 시스템"

# 테스트 모듈들을 쉽게 임포트할 수 있도록 설정
from .test_basic import test_basic_functionality
from .test_detailed import test_comprehensive_functionality
from .test_real_config import test_with_real_config_section
from .test_edge_cases import test_edge_cases

__all__ = [
    'test_basic_functionality',
    'test_comprehensive_functionality', 
    'test_with_real_config_section',
    'test_edge_cases'
]
