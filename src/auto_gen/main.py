"""
자동 시뮬레이션 생성 메인 실행 파일

config.yaml 파일을 기반으로 시뮬레이션을 자동으로 생성하고 실행합니다.
"""

import sys
import os
from pathlib import Path

# 프로젝트 루트를 Python 경로에 추가
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.auto_gen.config_parser import ConfigParser, ObjectFactory
from src.auto_gen.simulation_builder import ResourceBuilder, ProcessBuilder, FlowBuilder
from src.auto_gen.simulation_runner import Executor, ResultHandler


def main():
    """메인 실행 함수"""
    try:
        print("🚀 자동 시뮬레이션 생성을 시작합니다...")
        
        # 1단계: 설정 파싱
        print("📋 1단계: 설정 파일 파싱 중...")
        config_parser = ConfigParser()
        config_data = config_parser.parse_config()
        
        # 2단계: 객체 팩토리 생성
        print("🏭 2단계: 객체 팩토리 생성 중...")
        object_factory = ObjectFactory()
        
        # 3단계: 시뮬레이션 빌드
        print("🔨 3단계: 시뮬레이션 빌드 중...")
        resource_builder = ResourceBuilder(object_factory)
        process_builder = ProcessBuilder(object_factory)
        flow_builder = FlowBuilder(object_factory)
        
        # 4단계: 시뮬레이션 실행
        print("▶️ 4단계: 시뮬레이션 실행 중...")
        executor = Executor()
        result_handler = ResultHandler()
        
        print("✅ 모든 단계가 성공적으로 완료되었습니다!")
        
    except Exception as e:
        print(f"❌ 오류가 발생했습니다: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
