# -*- coding: utf-8 -*-
"""
SWRL(Semantic Web Rule Language) 규칙 파서 및 추론 엔진

이 모듈은 SWRL 규칙을 파싱하고 제조 온톨로지에 대해 추론을 수행하여
동적으로 제조공정을 생성하는 기능을 제공합니다.

SWRL 규칙 예시:
- hasInput(?process, ?material) ∧ hasOutput(?process, ?product) → canExecute(?process, ?order)
- hasResource(?process, ?machine) ∧ isAvailable(?machine, true) → canSchedule(?process, ?time)
"""

import re
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass
from enum import Enum


class AtomType(Enum):
    """SWRL 원자 타입 열거형"""
    CLASS_ATOM = "class"          # Process(?x)
    PROPERTY_ATOM = "property"    # hasInput(?x, ?y)
    DATA_PROPERTY_ATOM = "data"   # hasProcessingTime(?x, ?t)
    BUILT_IN_ATOM = "builtin"     # greaterThan(?x, ?y)


@dataclass
class SWRLAtom:
    """SWRL 원자를 나타내는 데이터 클래스"""
    atom_type: AtomType
    predicate: str
    arguments: List[str]
    
    def __str__(self):
        if self.atom_type == AtomType.CLASS_ATOM:
            return f"{self.predicate}({self.arguments[0]})"
        return f"{self.predicate}({', '.join(self.arguments)})"


@dataclass
class SWRLRule:
    """SWRL 규칙을 나타내는 데이터 클래스"""
    rule_id: str
    antecedent: List[SWRLAtom]  # 전제 조건 (Body)
    consequent: List[SWRLAtom]  # 결론 (Head)
    description: str = ""
    
    def __str__(self):
        body = ' ∧ '.join(str(atom) for atom in self.antecedent)
        head = ' ∧ '.join(str(atom) for atom in self.consequent)
        return f"{body} → {head}"


class SWRLParser:
    """SWRL 규칙 파서 클래스"""
    
    def __init__(self):
        # SWRL 구문 분석을 위한 정규표현식 패턴
        self.patterns = {
            'rule': r'(.+)\s*→\s*(.+)',  # 규칙 분리 (body → head)
            'atom': r'(\w+)\((.*?)\)',    # 원자 분리 (predicate(args))
            'variable': r'\?(\w+)',       # 변수 (?x, ?y)
            'literal': r'"([^"]*)"',      # 리터럴 값 ("value")
        }
    
    def parse_rule_string(self, rule_string: str, rule_id: str = None) -> SWRLRule:
        """SWRL 규칙 문자열을 파싱하여 SWRLRule 객체로 변환
        
        Args:
            rule_string: SWRL 규칙 문자열 
                예: "hasInput(?p, ?m) ∧ isAvailable(?m, true) → canExecute(?p, ?order)"
            rule_id: 규칙 식별자
            
        Returns:
            SWRLRule: 파싱된 SWRL 규칙 객체
        """
        if rule_id is None:
            rule_id = f"rule_{hash(rule_string) % 10000}"
            
        # 규칙을 body와 head로 분리
        rule_match = re.match(self.patterns['rule'], rule_string.strip())
        if not rule_match:
            raise ValueError(f"Invalid SWRL rule format: {rule_string}")
            
        body_str, head_str = rule_match.groups()
        
        # body와 head에서 원자들 추출
        antecedent = self._parse_atoms(body_str)
        consequent = self._parse_atoms(head_str)
        
        return SWRLRule(
            rule_id=rule_id,
            antecedent=antecedent,
            consequent=consequent,
            description=f"SWRL 규칙: {rule_string}"
        )
    
    def _parse_atoms(self, atom_string: str) -> List[SWRLAtom]:
        """원자들을 파싱하여 SWRLAtom 리스트로 변환"""
        atoms = []
        
        # ∧로 분리된 원자들 처리
        atom_parts = [part.strip() for part in atom_string.split('∧')]
        
        for part in atom_parts:
            atom_match = re.match(self.patterns['atom'], part.strip())
            if atom_match:
                predicate, args_str = atom_match.groups()
                arguments = [arg.strip() for arg in args_str.split(',') if arg.strip()]
                
                # 원자 타입 결정
                atom_type = self._determine_atom_type(predicate, arguments)
                
                atoms.append(SWRLAtom(
                    atom_type=atom_type,
                    predicate=predicate,
                    arguments=arguments
                ))
        
        return atoms
    
    def _determine_atom_type(self, predicate: str, arguments: List[str]) -> AtomType:
        """술어와 인수를 기반으로 원자 타입을 결정"""
        # 클래스 원자 (단일 인수)
        if len(arguments) == 1:
            return AtomType.CLASS_ATOM
        
        # 내장 함수 원자
        builtin_predicates = ['greaterThan', 'lessThan', 'equal', 'add', 'subtract']
        if predicate in builtin_predicates:
            return AtomType.BUILT_IN_ATOM
            
        # 데이터 프로퍼티 원자 (숫자, 문자열 리터럴 포함)
        if any(re.match(r'^[\d.]+$|^".*"$', arg) for arg in arguments[1:]):
            return AtomType.DATA_PROPERTY_ATOM
            
        # 기본적으로 객체 프로퍼티 원자
        return AtomType.PROPERTY_ATOM


class SWRLInferenceEngine:
    """SWRL 추론 엔진 클래스"""
    
    def __init__(self, ontology_data: Dict[str, Any] = None):
        """추론 엔진 초기화
        
        Args:
            ontology_data: 온톨로지 데이터 (클래스, 프로퍼티, 개체 정보)
        """
        self.rules: List[SWRLRule] = []
        self.facts: Dict[str, List[Tuple]] = {}  # 사실 저장소
        self.ontology_data = ontology_data or {}
        
    def add_rule(self, rule: SWRLRule):
        """추론 엔진에 SWRL 규칙 추가"""
        self.rules.append(rule)
        print(f"SWRL 규칙 추가됨: {rule.rule_id}")
    
    def add_fact(self, predicate: str, *args):
        """사실(fact) 추가
        
        Args:
            predicate: 술어명
            *args: 인수들
        """
        if predicate not in self.facts:
            self.facts[predicate] = []
        self.facts[predicate].append(args)
    
    def query_facts(self, predicate: str) -> List[Tuple]:
        """특정 술어의 모든 사실 조회"""
        return self.facts.get(predicate, [])
    
    def infer_process_sequence(self, target_product: str, available_resources: List[str]) -> List[Dict[str, Any]]:
        """제품과 가용 자원을 바탕으로 제조공정 시퀀스 추론
        
        Args:
            target_product: 목표 제품
            available_resources: 가용 자원 목록
            
        Returns:
            List[Dict]: 추론된 공정 시퀀스
        """
        print(f"제조공정 추론 시작: 목표제품={target_product}")
        
        # 1. 목표 제품을 생산할 수 있는 공정들 찾기
        candidate_processes = self._find_processes_for_product(target_product)
        
        # 2. 자원 제약 조건 확인
        feasible_processes = self._filter_by_resource_availability(candidate_processes, available_resources)
        
        # 3. 공정 순서 결정 (의존성 기반)
        process_sequence = self._determine_process_order(feasible_processes)
        
        # 4. 각 공정에 대한 상세 정보 생성
        detailed_sequence = []
        for i, process_info in enumerate(process_sequence):
            detailed_sequence.append({
                'sequence_id': i + 1,
                'process_name': process_info['name'],
                'process_type': process_info.get('type', 'manufacturing'),
                'inputs': process_info.get('inputs', []),
                'outputs': process_info.get('outputs', []),
                'resources': process_info.get('resources', []),
                'processing_time': process_info.get('processing_time', 10),
                'description': f"{process_info['name']} 공정"
            })
        
        print(f"총 {len(detailed_sequence)}개 공정 추론 완료")
        return detailed_sequence
    
    def _find_processes_for_product(self, product: str) -> List[Dict[str, Any]]:
        """특정 제품을 출력하는 공정들을 찾기"""
        processes = []
        
        # ★ 디버깅: 먼저 hasOutput 사실들을 직접 조회
        hasOutput_facts = self.query_facts('hasOutput')
        print(f"디버깅: hasOutput 사실 {len(hasOutput_facts)}개 발견")
        for fact in hasOutput_facts:
            print(f"  hasOutput({fact[0]}, {fact[1]})")
        
        # hasOutput 사실에서 직접 해당 제품을 출력하는 공정 찾기
        for fact in hasOutput_facts:
            if len(fact) == 2 and fact[1] == product:
                process_name = fact[0]
                # 해당 공정의 상세 정보 수집
                process_info = self._collect_process_info_from_facts(process_name)
                processes.append(process_info)
        
        return processes
    
    def _extract_process_info(self, rule: SWRLRule, process_var: str) -> Dict[str, Any]:
        """규칙에서 공정 정보 추출"""
        process_info = {
            'name': f'Process_{hash(rule.rule_id) % 1000}',
            'type': 'manufacturing',
            'inputs': [],
            'outputs': [],
            'resources': [],
            'processing_time': 10
        }
        
        # 규칙의 조건부에서 공정 정보 수집
        for atom in rule.antecedent:
            if len(atom.arguments) >= 2 and atom.arguments[0] == process_var:
                if atom.predicate == 'hasInput':
                    process_info['inputs'].append(atom.arguments[1])
                elif atom.predicate == 'hasOutput':
                    process_info['outputs'].append(atom.arguments[1])
                elif atom.predicate == 'hasResource':
                    process_info['resources'].append(atom.arguments[1])
                elif atom.predicate == 'requiresResource':
                    process_info['resources'].append(atom.arguments[1])
                elif atom.predicate == 'hasProcessingTime':
                    try:
                        process_info['processing_time'] = float(atom.arguments[1])
                    except ValueError:
                        pass
                elif atom.predicate == 'hasType':
                    process_info['type'] = atom.arguments[1].replace('"', '')
                elif atom.predicate == 'hasName':
                    process_info['name'] = atom.arguments[1].replace('"', '')
        
        return process_info
    
    def _collect_process_info_from_facts(self, process_name: str) -> Dict[str, Any]:
        """사실 저장소에서 공정 정보 수집"""
        process_info = {
            'name': process_name,
            'type': 'manufacturing',
            'inputs': [],
            'outputs': [],
            'resources': [],
            'processing_time': 50.0  # 기본값
        }
        
        # hasInput 사실에서 입력 수집
        for fact in self.query_facts('hasInput'):
            if len(fact) == 2 and fact[0] == process_name:
                process_info['inputs'].append(fact[1])
        
        # hasOutput 사실에서 출력 수집
        for fact in self.query_facts('hasOutput'):
            if len(fact) == 2 and fact[0] == process_name:
                process_info['outputs'].append(fact[1])
        
        # requiresResource 사실에서 자원 수집
        for fact in self.query_facts('requiresResource'):
            if len(fact) == 2 and fact[0] == process_name:
                process_info['resources'].append(fact[1])
        
        # processingTime 사실에서 처리 시간 수집
        for fact in self.query_facts('processingTime'):
            if len(fact) == 2 and fact[0] == process_name:
                try:
                    process_info['processing_time'] = float(fact[1])
                except ValueError:
                    pass
        
        # processName 사실에서 이름 수집
        for fact in self.query_facts('processName'):
            if len(fact) == 2 and fact[0] == process_name:
                process_info['name'] = fact[1]
        
        return process_info
    
    def _filter_by_resource_availability(self, processes: List[Dict[str, Any]], available_resources: List[str]) -> List[Dict[str, Any]]:
        """자원 가용성에 따라 공정 필터링"""
        feasible_processes = []
        
        for process in processes:
            required_resources = process.get('resources', [])
            
            # 모든 필요 자원이 가용한지 확인
            if all(resource in available_resources for resource in required_resources):
                feasible_processes.append(process)
            else:
                missing = [r for r in required_resources if r not in available_resources]
                print(f"공정 {process['name']}: 자원 부족 {missing}")
        
        return feasible_processes
    
    def _determine_process_order(self, processes: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """공정들의 실행 순서 결정 (의존성 기반 토폴로지 정렬)"""
        # 간단한 구현: 입출력 관계를 기반으로 순서 결정
        ordered_processes = []
        remaining_processes = processes.copy()
        
        while remaining_processes:
            # 현재 사용 가능한 입력을 가진 공정 찾기
            available_inputs = set()
            for completed_process in ordered_processes:
                available_inputs.update(completed_process.get('outputs', []))
            
            # 초기 입력은 항상 사용 가능하다고 가정
            raw_materials = ['side_panel_sheet', 'back_sheet', 'top_cover_sheet', 'top_support_sheet']
            available_inputs.update(raw_materials)
            
            next_process = None
            for process in remaining_processes:
                required_inputs = process.get('inputs', [])
                if not required_inputs or all(inp in available_inputs for inp in required_inputs):
                    next_process = process
                    break
            
            if next_process:
                ordered_processes.append(next_process)
                remaining_processes.remove(next_process)
            else:
                # 데드락 방지: 순서 상관없이 추가
                if remaining_processes:
                    ordered_processes.append(remaining_processes.pop(0))
        
        return ordered_processes
    
    def load_manufacturing_rules(self):
        """제조 도메인용 기본 SWRL 규칙들 로드"""
        default_rules = [
            # 기본 공정 실행 규칙
            "hasInput(?process, ?material) ∧ hasOutput(?process, ?product) → canExecute(?process, ?order)",
            
            # 자원 가용성 규칙  
            "hasResource(?process, ?machine) ∧ isAvailable(?machine, true) → canSchedule(?process, ?time)",
            
            # 공정 순서 규칙
            "hasOutput(?p1, ?intermediate) ∧ hasInput(?p2, ?intermediate) → precedes(?p1, ?p2)",
            
            # 품질 제약 규칙
            "hasQualityLevel(?product, ?level) ∧ greaterThan(?level, 0.95) → passesQuality(?product)",
            
            # 처리 시간 규칙
            "hasProcessingTime(?process, ?time) ∧ hasResource(?process, ?machine) → estimatedDuration(?process, ?time)"
        ]
        
        parser = SWRLParser()
        for i, rule_str in enumerate(default_rules):
            try:
                rule = parser.parse_rule_string(rule_str, f"default_rule_{i+1}")
                self.add_rule(rule)
            except Exception as e:
                print(f"규칙 파싱 실패: {rule_str}, 오류: {e}")
        
        print(f"기본 제조 규칙 {len(default_rules)}개 로드 완료")


def create_manufacturing_swrl_engine() -> SWRLInferenceEngine:
    """제조 도메인용 SWRL 추론 엔진 생성"""
    engine = SWRLInferenceEngine()
    
    # 기본 제조 규칙들 로드
    engine.load_manufacturing_rules()
    
    # 기본 사실들 추가
    engine.add_fact("isAvailable", "press_machine_1", "true")
    engine.add_fact("isAvailable", "assembly_robot_1", "true")
    engine.add_fact("isAvailable", "filling_machine_1", "true")
    
    print("제조용 SWRL 추론 엔진 초기화 완료")
    return engine


# 모듈 테스트용 메인 함수
if __name__ == "__main__":
    print("=== SWRL 엔진 테스트 ===")
    
    # 파서 테스트
    parser = SWRLParser()
    test_rule = "hasInput(?process, ?material) ∧ isAvailable(?material, true) → canExecute(?process, ?order)"
    
    try:
        parsed_rule = parser.parse_rule_string(test_rule, "test_rule_1")
        print(f"파싱 결과: {parsed_rule}")
        print(f"조건부: {[str(atom) for atom in parsed_rule.antecedent]}")
        print(f"결론부: {[str(atom) for atom in parsed_rule.consequent]}")
    except Exception as e:
        print(f"파싱 오류: {e}")
    
    # 추론 엔진 테스트
    engine = create_manufacturing_swrl_engine()
    
    # 공정 추론 테스트
    available_resources = ["press_machine_1", "assembly_robot_1", "filling_machine_1", "transport_agv"]
    target_product = "final_refrigerator"
    
    try:
        inferred_processes = engine.infer_process_sequence(target_product, available_resources)
        print(f"\n추론된 공정 시퀀스: {len(inferred_processes)}개")
        for process in inferred_processes:
            print(f"  - {process['sequence_id']}: {process['process_name']}")
    except Exception as e:
        print(f"추론 오류: {e}")