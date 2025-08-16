"""
LogCapture 프레임워크 테스트 및 예제 데모

이 파일은 LogCapture 프레임워크의 다양한 사용 방법을 보여주는 예제입니다.
실제로 실행하여 로그 캡처 기능을 확인할 수 있습니다.
"""

import os
import sys
import time

# 프로젝트 루트를 파이썬 모듈 검색 경로에 추가
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

from src.utils.log_capture import LogCapture, quick_log, capture_to_markdown


def simulate_complex_process():
    """복잡한 프로세스를 시뮬레이션하는 함수"""
    print("🔄 복잡한 프로세스 시작...")
    
    for i in range(3):
        print(f"   ⏳ 단계 {i+1}/3 처리 중...")
        time.sleep(0.5)  # 실제 작업 시뮬레이션
        print(f"   ✅ 단계 {i+1} 완료!")
    
    print("🎉 모든 단계 완료!")
    return "처리 성공"


def test_basic_usage():
    """기본 사용법 테스트"""
    print("=" * 50)
    print("📝 테스트 1: 기본 컨텍스트 매니저 사용법")
    print("=" * 50)
    
    with LogCapture("basic_test") as logger:
        print("🚀 LogCapture 기본 테스트 시작")
        print("이 모든 출력이 자동으로 캡처됩니다!")
        
        simulate_complex_process()
        
        print("📊 테스트 결과:")
        print("  - 총 처리 시간: 1.5초")
        print("  - 성공률: 100%")
        print("  - 에러 발생: 없음")
        
        print("✨ 기본 테스트 완료!")
    
    print("✅ 기본 테스트 로그가 저장되었습니다!")


def test_quick_log():
    """빠른 로그 기능 테스트"""
    print("\n" + "=" * 50)
    print("⚡ 테스트 2: 빠른 로그 캡처 (quick_log)")
    print("=" * 50)
    
    with quick_log("quick_test"):
        print("🚀 빠른 로그 테스트 시작")
        print("quick_log 함수를 사용한 간편한 로그 캡처입니다.")
        
        for i in range(3):
            print(f"📈 진행률: {(i+1)*33:.0f}%")
        
        print("✨ 빠른 로그 테스트 완료!")
    
    print("✅ 빠른 로그 테스트가 저장되었습니다!")


@capture_to_markdown("decorator_test")
def test_decorator():
    """데코레이터 패턴 테스트"""
    print("🎯 데코레이터 패턴 테스트 시작")
    print("이 함수는 @capture_to_markdown 데코레이터로 감싸져 있습니다.")
    
    print("\n🔧 시스템 초기화...")
    for component in ["엔진", "데이터베이스", "네트워크", "UI"]:
        print(f"   🔄 {component} 초기화 중...")
        time.sleep(0.2)
        print(f"   ✅ {component} 준비 완료!")
    
    print("\n🎮 애플리케이션 실행 중...")
    result = simulate_complex_process()
    
    print(f"\n📋 최종 결과: {result}")
    print("🏆 데코레이터 테스트 성공적으로 완료!")


def test_custom_settings():
    """커스텀 설정 테스트"""
    print("\n" + "=" * 50)
    print("⚙️ 테스트 4: 커스텀 설정 사용")
    print("=" * 50)
    
    with LogCapture(
        log_name="custom_settings_test",
        capture_stderr=True,  # stderr도 캡처
        auto_timestamp=True   # 타임스탬프 포함
    ) as logger:
        print("🔧 커스텀 설정으로 로그 캡처 시작")
        print("  - stderr 캡처: 활성화")
        print("  - 자동 타임스탬프: 활성화")
        
        # 일부러 stderr에 메시지 출력
        import sys
        print("⚠️ 이것은 경고 메시지입니다 (stderr)", file=sys.stderr)
        
        print("🎯 커스텀 설정 테스트 중...")
        simulate_complex_process()
        
        print("✅ 커스텀 설정 테스트 완료!")
    
    print("✅ 커스텀 설정 로그가 저장되었습니다!")


def test_manual_control():
    """수동 제어 테스트"""
    print("\n" + "=" * 50)
    print("🎛️ 테스트 5: 수동 제어 방식")
    print("=" * 50)
    
    logger = LogCapture("manual_control_test")
    
    print("🔧 수동으로 캡처 시작...")
    logger.start_capture()
    
    print("📝 이 내용들이 수동으로 캡처됩니다")
    print("🔄 수동 제어 프로세스 실행 중...")
    
    for i in range(3):
        print(f"   📊 진행 상황: {i+1}/3")
        time.sleep(0.3)
    
    print("✅ 수동 캡처 내용 완료!")
    
    print("🛑 수동으로 캡처 중지...")
    logger.stop_capture()
    
    # 캡처된 내용 확인
    content = logger.get_captured_content()
    print(f"📏 캡처된 내용 길이: {len(content['stdout'])} 문자")
    
    # 추가 정보와 함께 파일 저장
    filepath = logger.save_to_file(
        title="수동 제어 테스트 결과",
        custom_suffix="manual",
        additional_content="""## 테스트 설정
- 캡처 모드: 수동 제어
- 테스트 단계: 3단계
- 예상 소요 시간: 1초

## 테스트 목적
수동 제어 방식으로 로그 캡처 및 저장 기능을 검증합니다."""
    )
    
    print(f"✅ 수동 제어 로그가 저장되었습니다: {os.path.basename(filepath)}")


def main():
    """모든 테스트 실행"""
    print("🎯 LogCapture 프레임워크 종합 테스트 시작")
    print("📝 다양한 사용 방법을 통해 로그 캡처 기능을 검증합니다.")
    
    # 1. 기본 사용법
    test_basic_usage()
    
    # 2. 빠른 로그
    test_quick_log()
    
    # 3. 데코레이터 패턴
    print("\n" + "=" * 50)
    print("🎨 테스트 3: 데코레이터 패턴")
    print("=" * 50)
    test_decorator()  # 이 함수는 이미 데코레이터가 적용되어 있음
    print("✅ 데코레이터 테스트 로그가 저장되었습니다!")
    
    # 4. 커스텀 설정
    test_custom_settings()
    
    # 5. 수동 제어
    test_manual_control()
    
    print("\n" + "🎉" * 20)
    print("🏆 모든 LogCapture 테스트가 완료되었습니다!")
    print("📂 생성된 로그 파일들을 'log/' 디렉토리에서 확인하세요.")
    
    # 생성된 로그 파일 목록 표시
    log_dir = os.path.join(project_root, 'log')
    if os.path.exists(log_dir):
        log_files = [f for f in os.listdir(log_dir) if f.endswith('.md')]
        if log_files:
            print(f"\n📋 생성된 로그 파일 목록 ({len(log_files)}개):")
            for log_file in sorted(log_files)[-10:]:  # 최근 10개만 표시
                print(f"   📄 {log_file}")
    
    print("🎨 각 로그 파일을 열어서 캡처된 내용을 확인해보세요!")


if __name__ == "__main__":
    main()