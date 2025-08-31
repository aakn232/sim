"""
ResourceBuilder 통합 테스트 실행기

이 모듈은 모든 ResourceBuilder 테스트를 순차적으로 실행합니다.
"""

import sys
import time
import subprocess
from pathlib import Path


def run_test_file(test_name, test_file):
    """테스트 파일을 실행하고 결과를 반환합니다."""
    print(f"\n{'='*60}")
    print(f"실행 중: {test_name}")
    print(f"{'='*60}")
    
    start_time = time.time()
    try:
        # subprocess로 테스트 파일 실행
        result = subprocess.run([sys.executable, test_file], 
                              capture_output=True, text=True, timeout=60)
        
        end_time = time.time()
        duration = end_time - start_time
        
        if result.returncode == 0:
            print(f"✅ {test_name} 성공 ({duration:.2f}초)")
            print("출력:")
            print(result.stdout)
            return True, duration
        else:
            print(f"❌ {test_name} 실패 ({duration:.2f}초)")
            print("오류:")
            print(result.stderr)
            print("출력:")
            print(result.stdout)
            return False, duration
            
    except subprocess.TimeoutExpired:
        end_time = time.time()
        duration = end_time - start_time
        print(f"⏰ {test_name} 시간 초과 ({duration:.2f}초)")
        return False, duration
    except Exception as e:
        end_time = time.time()
        duration = end_time - start_time
        print(f"💥 {test_name} 예상치 못한 오류 ({duration:.2f}초): {e}")
        return False, duration


def main():
    """모든 테스트를 실행합니다."""
    print("🚀 ResourceBuilder 통합 테스트 시작")
    print(f"테스트 시작 시간: {time.strftime('%Y-%m-%d %H:%M:%S')}")
    
    # 테스트 파일 목록
    test_dir = Path(__file__).parent
    tests = [
        ("기본 기능 테스트", test_dir / "test_basic.py"),
        ("포괄적 기능 테스트", test_dir / "test_detailed.py"),
        ("실제 config.yaml 테스트", test_dir / "test_real_config.py"),
        ("에러 케이스 및 경계 조건 테스트", test_dir / "test_edge_cases.py")
    ]
    
    results = []
    total_start_time = time.time()
    
    for test_name, test_file in tests:
        if test_file.exists():
            success, duration = run_test_file(test_name, test_file)
            results.append((test_name, success, duration))
        else:
            print(f"⚠️ {test_name}: 테스트 파일을 찾을 수 없습니다 - {test_file}")
            results.append((test_name, False, 0))
    
    # 결과 요약
    total_end_time = time.time()
    total_duration = total_end_time - total_start_time
    
    print(f"\n{'='*60}")
    print("📊 테스트 결과 요약")
    print(f"{'='*60}")
    
    passed = 0
    failed = 0
    total_test_time = 0
    
    for test_name, success, duration in results:
        status = "✅ 통과" if success else "❌ 실패"
        print(f"{test_name:<30} {status} ({duration:.2f}초)")
        
        if success:
            passed += 1
        else:
            failed += 1
        
        total_test_time += duration
    
    print(f"\n총 테스트 수: {len(tests)}")
    print(f"통과: {passed}")
    print(f"실패: {failed}")
    print(f"성공률: {(passed/len(tests)*100):.1f}%")
    print(f"총 테스트 시간: {total_test_time:.2f}초")
    print(f"전체 실행 시간: {total_duration:.2f}초")
    
    if failed == 0:
        print("\n🎉 모든 테스트가 성공적으로 통과했습니다!")
        return True
    else:
        print(f"\n💥 {failed}개의 테스트가 실패했습니다.")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
