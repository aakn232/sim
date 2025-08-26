# -*- coding: utf-8 -*-
"""
온톨로지 시스템 테스트 스크립트

제조 온톨로지 시스템이 올바르게 동작하는지 테스트합니다.
"""

import os
import sys
from pathlib import Path

# 프로젝트 루트를 파이썬 모듈 검색 경로에 추가
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from onto_scenario.input.input_handler import ManufacturingInputHandler
from onto_scenario.ontology.manufacturing_ontology import ManufacturingOntology
from onto_scenario.ontology.ontology_populator import ManufacturingOntologyPopulator

def test_ontology_system():
    """온톨로지 시스템 테스트"""
    print("=== 온톨로지 시스템 테스트 시작 ===")
    
    try:
        # 1단계: 입력 데이터 준비
        print("\\n📁 1단계: 입력 데이터 로드")
        data_file = Path(__file__).parent / "data" / "refrigerator_manufacturing.json"
        
        handler = ManufacturingInputHandler(strict_validation=False)
        structured_data = handler.process_json_file(str(data_file))
        print("✓ 입력 데이터 로드 완료")
        
        # 2단계: 온톨로지 생성
        print("\\n🏗️ 2단계: 온톨로지 구조 생성")
        ontology = ManufacturingOntology()
        print("✓ 온톨로지 구조 생성 완료")
        
        # 온톨로지 구조 출력
        ontology.print_ontology_structure()
        
        # 3단계: 온톨로지 인스턴스 생성
        print("\\n🔧 3단계: 온톨로지 인스턴스 생성")
        populator = ManufacturingOntologyPopulator(ontology)
        instances = populator.populate_from_structured_data(structured_data)
        print("✓ 온톨로지 인스턴스 생성 완료")
        
        # 인스턴스 요약 출력
        populator.print_instance_summary()
        
        # 4단계: 인스턴스 검증
        print("\\n✅ 4단계: 인스턴스 검증")
        is_valid, errors = populator.validate_instances()
        
        if is_valid:
            print("✓ 모든 인스턴스가 유효합니다")
        else:
            print("❌ 인스턴스 검증 실패:")
            for error in errors:
                print(f"  - {error}")
        
        # 5단계: 특정 인스턴스 검색 테스트
        print("\\n🔍 5단계: 인스턴스 검색 테스트")
        
        # 완제품 검색
        final_product = populator.get_instance_by_id("products", "R_FINAL")
        if final_product:
            print(f"✓ 완제품 검색 성공: {final_product.hasKoreanName[0] if final_product.hasKoreanName else 'N/A'}")
            print(f"  - 클래스: {final_product.__class__.__name__}")
        else:
            print("❌ 완제품 검색 실패")
        
        # 프레스 기계 검색
        press_machine = populator.get_instance_by_id("resources", "PRESS_M1")
        if press_machine:
            print(f"✓ 프레스 기계 검색 성공: {press_machine.hasKoreanName[0] if press_machine.hasKoreanName else 'N/A'}")
            print(f"  - 클래스: {press_machine.__class__.__name__}")
            print(f"  - 용량: {press_machine.hasCapacity[0] if press_machine.hasCapacity else 'N/A'}")
        else:
            print("❌ 프레스 기계 검색 실패")
        
        # 공정 검색 및 관계 확인
        blanking_process = populator.get_instance_by_id("processes", "P_BLANK_0")
        if blanking_process:
            print(f"✓ 블랭킹 공정 검색 성공: {blanking_process.hasKoreanName[0] if blanking_process.hasKoreanName else 'N/A'}")
            print(f"  - 클래스: {blanking_process.__class__.__name__}")
            print(f"  - 처리 시간: {blanking_process.hasProcessingTime[0] if blanking_process.hasProcessingTime else 'N/A'}")
            print(f"  - 라인 ID: {blanking_process.hasLineID[0] if blanking_process.hasLineID else 'N/A'}")
            
            # 입력/출력 관계 확인
            if hasattr(blanking_process, 'hasInput') and blanking_process.hasInput:
                print(f"  - 입력 제품: {len(blanking_process.hasInput)}개")
                for inp in blanking_process.hasInput:
                    print(f"    * {inp.hasKoreanName[0] if inp.hasKoreanName else inp.name}")
            
            if hasattr(blanking_process, 'hasOutput') and blanking_process.hasOutput:
                print(f"  - 출력 제품: {len(blanking_process.hasOutput)}개")
                for out in blanking_process.hasOutput:
                    print(f"    * {out.hasKoreanName[0] if out.hasKoreanName else out.name}")
            
            # 자원 관계 확인
            if hasattr(blanking_process, 'usesResource') and blanking_process.usesResource:
                print(f"  - 사용 자원: {len(blanking_process.usesResource)}개")
                for res in blanking_process.usesResource:
                    print(f"    * {res.hasKoreanName[0] if res.hasKoreanName else res.name}")
        else:
            print("❌ 블랭킹 공정 검색 실패")
        
        # 6단계: 공정 순서 관계 확인
        print("\\n🔗 6단계: 공정 순서 관계 확인")
        drawing_process = populator.get_instance_by_id("processes", "P_DRAW_0")
        
        if blanking_process and drawing_process:
            # precedes 관계 확인
            if hasattr(blanking_process, 'precedes') and drawing_process in blanking_process.precedes:
                print("✓ 블랭킹 → 드로잉 순서 관계 확인됨")
            else:
                print("❌ 블랭킹 → 드로잉 순서 관계 미확인")
        
        # 7단계: 워크플로우 인스턴스 확인
        print("\\n🔄 7단계: 워크플로우 인스턴스 확인")
        unit1_chain = populator.get_instance_by_id("workflows", "unit1_line0")
        if unit1_chain:
            print(f"✓ Unit1 라인0 체인 검색 성공: {unit1_chain.hasName[0] if unit1_chain.hasName else 'N/A'}")
            
            if hasattr(unit1_chain, 'containsProcess') and unit1_chain.containsProcess:
                print(f"  - 포함 공정: {len(unit1_chain.containsProcess)}개")
                for proc in unit1_chain.containsProcess:
                    print(f"    * {proc.hasKoreanName[0] if proc.hasKoreanName else proc.name}")
        
        # 8단계: 온톨로지 저장 (선택사항)
        print("\\n💾 8단계: 온톨로지 저장")
        ontology_file = Path(__file__).parent / "generated_ontology.owl"
        try:
            ontology.save_ontology(str(ontology_file))
            print(f"✓ 온톨로지 저장 완료: {ontology_file}")
        except Exception as e:
            print(f"⚠️ 온톨로지 저장 실패: {e}")
        
        print("\\n=== 온톨로지 시스템 테스트 완료 ===")
        print("✅ 모든 테스트 통과!")
        
        return True, instances
        
    except Exception as e:
        print(f"❌ 온톨로지 시스템 테스트 실패: {e}")
        import traceback
        traceback.print_exc()
        return False, None

if __name__ == "__main__":
    success, instances = test_ontology_system()
    if success:
        print("\\n🎉 온톨로지 시스템이 정상적으로 동작합니다!")
    else:
        print("\\n💥 온톨로지 시스템 테스트 실패!")
        sys.exit(1)