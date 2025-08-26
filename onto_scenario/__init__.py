# -*- coding: utf-8 -*-
"""
온톨로지 기반 제조 시뮬레이션 자동 생성 시스템

이 패키지는 JSON 입력으로부터 온톨로지와 SWRL 규칙을 활용하여
SimPy 기반 제조 시뮬레이션을 자동으로 생성합니다.

시스템 아키텍처:
1. Input Layer: JSON/YAML 입력 처리
2. Knowledge & Reasoning Layer: OWL 온톨로지 + SWRL 규칙 + Pellet 추론기  
3. Generation & Execution Layer: SimPy 시뮬레이션 자동 생성
"""

__version__ = "0.1.0"
__author__ = "Manufacturing Simulation Framework Team"