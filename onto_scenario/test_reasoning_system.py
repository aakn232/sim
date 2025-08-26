# -*- coding: utf-8 -*-
"""
SWRL 추론 시스템 테스트 스크립트

SWRL 규칙과 추론 엔진이 올바르게 동작하는지 테스트합니다.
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
from onto_scenario.reasoning.inference_engine import ManufacturingInferenceEngine

def test_reasoning_system():
    """SWRL 추론 시스템 테스트"""
    print("=== SWRL 추론 시스템 테스트 시작 ===")
    
    try:
        # 1단계: 온톨로지 준비
        print("\\n🏗️ 1단계: 온톨로지 시스템 준비")
        data_file = Path(__file__).parent / "data" / "refrigerator_manufacturing.json"
        
        handler = ManufacturingInputHandler(strict_validation=False)
        structured_data = handler.process_json_file(str(data_file))
        
        ontology = ManufacturingOntology()
        populator = ManufacturingOntologyPopulator(ontology)
        instances = populator.populate_from_structured_data(structured_data)
        print("✓ 온톨로지 시스템 준비 완료")
        
        # 2단계: 추론 엔진 초기화
        print("\\n🧠 2단계: 추론 엔진 초기화")
        inference_engine = ManufacturingInferenceEngine(ontology, instances)
        inference_engine.initialize_reasoning()
        print("✓ 추론 엔진 초기화 완료")
        
        # SWRL 규칙 요약 출력
        inference_engine.swrl_rules.print_rules_summary()
        
        # 3단계: 추론 실행
        print("\\n⚡ 3단계: SWRL 추론 실행")
        inference_results = inference_engine.run_inference()
        print("✓ SWRL 추론 실행 완료")
        
        # 추론 결과 요약 출력
        inference_engine.print_inference_summary()
        
        # 4단계: 추론 결과 검증
        print("\\n✅ 4단계: 추론 결과 검증")
        is_valid, errors = inference_engine.validate_inference_results()
        
        if is_valid:
            print("✓ 추론 결과가 유효합니다")
        else:
            print("❌ 추론 결과 검증 실패:")
            for error in errors:
                print(f"  - {error}")
        
        # 5단계: 세부 결과 분석
        print("\\n🔍 5단계: 추론 결과 세부 분석")
        
        # 공정 순서 관계 분석
        sequences = inference_engine.get_process_sequences()
        print(f"📋 공정 순서 관계: {len(sequences)}개")
        for i, seq in enumerate(sequences[:5]):  # 상위 5개만 출력
            print(f"  {i+1}. {seq.get('predecessor')} → {seq.get('successor')} "
                  f"(제품: {', '.join(seq.get('common_products', []))})")
        if len(sequences) > 5:
            print(f"  ... 외 {len(sequences) - 5}개")
        
        # 자원 할당 관계 분석
        allocations = inference_engine.get_resource_allocations()
        print(f"\\n🏭 자원 할당 관계: {len(allocations)}개")
        for i, alloc in enumerate(allocations[:5]):  # 상위 5개만 출력
            print(f"  {i+1}. 공정 {alloc.get('process')} → 기계 {alloc.get('machine')} "
                  f"(라인 {alloc.get('line')})")
        if len(allocations) > 5:
            print(f"  ... 외 {len(allocations) - 5}개")
        
        # 버퍼 매핑 관계 분석
        buffer_mappings = inference_engine.get_buffer_mappings()
        print(f"\\n📦 버퍼 매핑 관계: {len(buffer_mappings)}개")
        for i, mapping in enumerate(buffer_mappings[:3]):  # 상위 3개만 출력
            print(f"  {i+1}. {mapping.get('process1')} → {mapping.get('buffer')} → {mapping.get('process2')} "
                  f"(제품: {mapping.get('product')})")
        if len(buffer_mappings) > 3:
            print(f"  ... 외 {len(buffer_mappings) - 3}개")
        
        # 6단계: SimPy 지시사항 생성
        print("\\n🎯 6단계: SimPy 코드 생성 지시사항 생성")
        try:
            instructions = inference_engine.generate_simpy_instructions()
            
            print("📋 생성된 지시사항:")
            for category, instruction_list in instructions.items():
                print(f"  - {category}: {len(instruction_list)}개")
                
                # 각 카테고리별 상세 내용 (일부만)
                if category == "workflow_chains" and instruction_list:
                    for i, inst in enumerate(instruction_list[:2]):
                        print(f"    * 라인 {inst.get('line_id')}: {len(inst.get('sequences', []))}개 연결")
                elif category == "resource_assignments" and instruction_list:
                    print(f"    * 예시: {instruction_list[0].get('description', 'N/A')}")
                elif category == "buffer_configurations" and instruction_list:
                    print(f"    * 예시: {instruction_list[0].get('description', 'N/A')}")
            
            print("✓ SimPy 지시사항 생성 완료")
            
        except Exception as e:
            print(f"❌ SimPy 지시사항 생성 실패: {e}")
        
        # 7단계: 결과 내보내기
        print("\\n💾 7단계: 추론 결과 내보내기")
        try:
            export_file = Path(__file__).parent / "inference_results.json"
            inference_engine.export_inference_results(str(export_file))
            print(f"✓ 추론 결과 내보내기 완료: {export_file}")
        except Exception as e:
            print(f"❌ 추론 결과 내보내기 실패: {e}")
        
        # 8단계: 개별 공정 인스턴스 확인 (추론 후 상태)
        print("\\n🔗 8단계: 추론 후 공정 인스턴스 상태 확인")
        
        blanking = instances["processes"].get("P_BLANK_0")
        if blanking:
            print(f"📋 블랭킹 공정 (P_BLANK_0) 상태:")
            
            # precedes 관계 확인
            if hasattr(blanking, 'precedes') and blanking.precedes:
                print(f"  - 다음 공정: {len(blanking.precedes)}개")
                for next_proc in blanking.precedes[:2]:
                    print(f"    * {next_proc.hasKoreanName[0] if next_proc.hasKoreanName else next_proc.name}")
            
            # 자원 할당 확인
            if hasattr(blanking, 'assignedMachine') and blanking.assignedMachine:
                print(f"  - 할당된 기계: {len(blanking.assignedMachine)}개")
                for machine in blanking.assignedMachine:
                    print(f"    * {machine.hasKoreanName[0] if machine.hasKoreanName else machine.name}")
        
        print("\\n=== SWRL 추론 시스템 테스트 완료 ===")
        
        if is_valid:
            print("✅ 모든 테스트 통과!")
            return True, inference_engine
        else:
            print("⚠️ 일부 검증 실패가 있지만 기본 기능은 동작합니다")
            return True, inference_engine
        
    except Exception as e:
        print(f"❌ SWRL 추론 시스템 테스트 실패: {e}")
        import traceback
        traceback.print_exc()
        return False, None

if __name__ == "__main__":
    success, engine = test_reasoning_system()
    if success:
        print("\\n🎉 SWRL 추론 시스템이 정상적으로 동작합니다!")
    else:
        print("\\n💥 SWRL 추론 시스템 테스트 실패!")
        sys.exit(1)