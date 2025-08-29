# -*- coding: utf-8 -*-
"""
데이터 검증 모듈

파싱된 제조 시뮬레이션 데이터의 무결성을 검사하고
비즈니스 로직 관점에서의 검증을 수행합니다.
"""

from typing import Dict, List, Any, Optional, Tuple, Set
import re


class ManufacturingDataValidator:
    """제조 시뮬레이션 데이터 검증 클래스"""
    
    def __init__(self):
        """검증기 초기화"""
        self.errors: List[str] = []
        self.warnings: List[str] = []
        self.resource_ids: Set[str] = set()
        self.process_ids: Set[str] = set()
        self.flow_ids: Set[str] = set()
    
    def validate_all(self, data: Dict[str, Any]) -> Tuple[bool, List[str], List[str]]:
        """
        전체 데이터를 검증합니다.
        
        Args:
            data: 검증할 데이터
            
        Returns:
            Tuple[bool, List[str], List[str]]: (검증성공여부, 에러목록, 경고목록)
        """
        self._reset_validation()
        
        # 각 섹션별 검증
        self.validate_simulation_info(data.get('simulation_info', {}))
        self.validate_processes(data.get('processes', []))
        self.validate_resources(data.get('resources', []))
        self.validate_flows(data.get('flows', []))
        
        # 참조 무결성 검증
        self.validate_references(data)
        
        is_valid = len(self.errors) == 0
        return is_valid, self.errors.copy(), self.warnings.copy()
    
    def _reset_validation(self):
        """검증 상태 초기화"""
        self.errors.clear()
        self.warnings.clear()
        self.resource_ids.clear()
        self.process_ids.clear()
        self.flow_ids.clear()
    
    def validate_simulation_info(self, simulation_info: Dict[str, Any]) -> None:
        """
        시뮬레이션 정보를 검증합니다.
        
        Args:
            simulation_info: 시뮬레이션 정보
        """
        if not simulation_info:
            self.errors.append("simulation_info가 누락되었습니다")
            return
        
        # 필수 필드 검증
        required_fields = ['simulation_name', 'simulation_time']
        for field in required_fields:
            if field not in simulation_info:
                self.errors.append(f"simulation_info.{field}가 누락되었습니다")
        
        # 시뮬레이션 시간 검증
        sim_time = simulation_info.get('simulation_time')
        if sim_time is not None:
            if not isinstance(sim_time, (int, float)) or sim_time <= 0:
                self.errors.append("simulation_time은 0보다 큰 숫자여야 합니다")
    
    def validate_processes(self, processes: List[Dict[str, Any]]) -> None:
        """
        프로세스 리스트를 검증합니다.
        
        Args:
            processes: 프로세스 리스트
        """
        if not processes:
            self.warnings.append("프로세스가 정의되지 않았습니다")
            return
        
        for i, process in enumerate(processes):
            self._validate_single_process(process, i)
    
    def _validate_single_process(self, process: Dict[str, Any], index: int) -> None:
        """
        단일 프로세스를 검증합니다.
        
        Args:
            process: 프로세스 데이터
            index: 프로세스 인덱스
        """
        prefix = f"processes[{index}]"
        
        # 필수 필드 검증
        required_fields = ['process_id', 'process_name', 'process_type', 'processing_time']
        for field in required_fields:
            if field not in process:
                self.errors.append(f"{prefix}.{field}가 누락되었습니다")
        
        # process_id 유효성 검증
        process_id = process.get('process_id')
        if process_id:
            if not self._is_valid_id(process_id):
                self.errors.append(f"{prefix}.process_id가 유효하지 않습니다: {process_id}")
            elif process_id in self.process_ids:
                self.errors.append(f"{prefix}.process_id가 중복됩니다: {process_id}")
            else:
                self.process_ids.add(process_id)
        
        # 처리 시간 검증
        processing_time = process.get('processing_time')
        if processing_time is not None:
            if not isinstance(processing_time, (int, float)) or processing_time < 0:
                self.errors.append(f"{prefix}.processing_time은 0 이상의 숫자여야 합니다")
        
        # 배치 크기 검증
        batch_size = process.get('batch_size')
        if batch_size is not None:
            if not isinstance(batch_size, int) or batch_size < 1:
                self.errors.append(f"{prefix}.batch_size는 1 이상의 정수여야 합니다")
        
        # 프로세스 타입별 추가 검증
        process_type = process.get('process_type')
        if process_type == 'transport':
            self._validate_transport_process(process, prefix)
        elif process_type == 'assembly':
            self._validate_assembly_process(process, prefix)
    
    def _validate_transport_process(self, process: Dict[str, Any], prefix: str) -> None:
        """운송 프로세스 추가 검증"""
        transport_fields = ['from_location', 'to_location', 'loading_time', 'transport_time', 'unloading_time', 'capacity']
        for field in transport_fields:
            if field not in process:
                self.errors.append(f"{prefix}.{field}가 누락되었습니다 (transport 프로세스)")
    
    def _validate_assembly_process(self, process: Dict[str, Any], prefix: str) -> None:
        """조립 프로세스 추가 검증"""
        if 'assembly_components' not in process:
            self.errors.append(f"{prefix}.assembly_components가 누락되었습니다 (assembly 프로세스)")
        else:
            components = process['assembly_components']
            if not isinstance(components, list) or len(components) == 0:
                self.errors.append(f"{prefix}.assembly_components는 비어있지 않은 리스트여야 합니다")
    
    def validate_resources(self, resources: List[Dict[str, Any]]) -> None:
        """
        리소스 리스트를 검증합니다.
        
        Args:
            resources: 리소스 리스트
        """
        if not resources:
            self.warnings.append("리소스가 정의되지 않았습니다")
            return
        
        for i, resource in enumerate(resources):
            self._validate_single_resource(resource, i)
    
    def _validate_single_resource(self, resource: Dict[str, Any], index: int) -> None:
        """
        단일 리소스를 검증합니다.
        
        Args:
            resource: 리소스 데이터
            index: 리소스 인덱스
        """
        prefix = f"resources[{index}]"
        
        # 필수 필드 검증
        required_fields = ['resource_id', 'name', 'resource_type']
        for field in required_fields:
            if field not in resource:
                self.errors.append(f"{prefix}.{field}가 누락되었습니다")
        
        # resource_id 유효성 검증
        resource_id = resource.get('resource_id')
        if resource_id:
            if not self._is_valid_id(resource_id):
                self.errors.append(f"{prefix}.resource_id가 유효하지 않습니다: {resource_id}")
            elif resource_id in self.resource_ids:
                self.errors.append(f"{prefix}.resource_id가 중복됩니다: {resource_id}")
            else:
                self.resource_ids.add(resource_id)
        
        # 리소스 타입별 추가 검증
        resource_type = resource.get('resource_type')
        if resource_type in ['machine', 'buffer', 'transport']:
            if 'capacity' not in resource:
                self.errors.append(f"{prefix}.capacity가 누락되었습니다 ({resource_type} 리소스)")
            else:
                capacity = resource['capacity']
                if not isinstance(capacity, int) or capacity < 1:
                    self.errors.append(f"{prefix}.capacity는 1 이상의 정수여야 합니다")
        
        if resource_type == 'buffer':
            self._validate_buffer_resource(resource, prefix)
    
    def _validate_buffer_resource(self, resource: Dict[str, Any], prefix: str) -> None:
        """버퍼 리소스 추가 검증"""
        if 'buffer_type' not in resource:
            self.errors.append(f"{prefix}.buffer_type이 누락되었습니다 (buffer 리소스)")
        
        initial_quantity = resource.get('initial_quantity')
        if initial_quantity is not None:
            if not isinstance(initial_quantity, (int, float)) or initial_quantity < 0:
                self.errors.append(f"{prefix}.initial_quantity는 0 이상의 숫자여야 합니다")
            
            capacity = resource.get('capacity')
            if capacity and initial_quantity > capacity:
                self.errors.append(f"{prefix}.initial_quantity가 capacity를 초과합니다")
    
    def validate_flows(self, flows: List[Dict[str, Any]]) -> None:
        """
        플로우 리스트를 검증합니다.
        
        Args:
            flows: 플로우 리스트
        """
        if not flows:
            self.warnings.append("플로우가 정의되지 않았습니다")
            return
        
        for i, flow in enumerate(flows):
            self._validate_single_flow(flow, i)
    
    def _validate_single_flow(self, flow: Dict[str, Any], index: int) -> None:
        """
        단일 플로우를 검증합니다.
        
        Args:
            flow: 플로우 데이터
            index: 플로우 인덱스
        """
        prefix = f"flows[{index}]"
        
        # 필수 필드 검증
        required_fields = ['flow_id', 'flow_name', 'flow_type']
        for field in required_fields:
            if field not in flow:
                self.errors.append(f"{prefix}.{field}가 누락되었습니다")
        
        # flow_id 유효성 검증
        flow_id = flow.get('flow_id')
        if flow_id:
            if not self._is_valid_id(flow_id):
                self.errors.append(f"{prefix}.flow_id가 유효하지 않습니다: {flow_id}")
            elif flow_id in self.flow_ids:
                self.errors.append(f"{prefix}.flow_id가 중복됩니다: {flow_id}")
            else:
                self.flow_ids.add(flow_id)
        
        # 플로우 타입별 추가 검증
        flow_type = flow.get('flow_type')
        if flow_type == 'process_chain':
            self._validate_process_chain_flow(flow, prefix)
        elif flow_type == 'pipeline':
            self._validate_pipeline_flow(flow, prefix)
    
    def _validate_process_chain_flow(self, flow: Dict[str, Any], prefix: str) -> None:
        """프로세스 체인 플로우 추가 검증"""
        if 'process_sequence' not in flow:
            self.errors.append(f"{prefix}.process_sequence가 누락되었습니다 (process_chain)")
        else:
            sequence = flow['process_sequence']
            if not isinstance(sequence, list) or len(sequence) < 2:
                self.errors.append(f"{prefix}.process_sequence는 2개 이상의 프로세스를 포함해야 합니다")
    
    def _validate_pipeline_flow(self, flow: Dict[str, Any], prefix: str) -> None:
        """파이프라인 플로우 추가 검증"""
        if 'pipeline_stages' not in flow:
            self.errors.append(f"{prefix}.pipeline_stages가 누락되었습니다 (pipeline)")
        else:
            stages = flow['pipeline_stages']
            if not isinstance(stages, list) or len(stages) < 2:
                self.errors.append(f"{prefix}.pipeline_stages는 2개 이상의 스테이지를 포함해야 합니다")
    
    def validate_references(self, data: Dict[str, Any]) -> None:
        """
        참조 무결성을 검증합니다.
        
        Args:
            data: 전체 데이터
        """
        processes = data.get('processes', [])
        
        # 프로세스에서 리소스 참조 검증
        for process in processes:
            # 필요한 머신 검증
            required_machines = process.get('required_machines', [])
            for machine_id in required_machines:
                if machine_id not in self.resource_ids:
                    self.errors.append(f"프로세스 {process.get('process_id', 'unknown')}에서 참조하는 머신 {machine_id}가 존재하지 않습니다")
            
            # 필요한 작업자 검증
            required_workers = process.get('required_workers', [])
            for worker_id in required_workers:
                if worker_id not in self.resource_ids:
                    self.errors.append(f"프로세스 {process.get('process_id', 'unknown')}에서 참조하는 작업자 {worker_id}가 존재하지 않습니다")
            
            # 입력/출력 리소스 검증
            for resource_type in ['input_resources', 'output_resources']:
                resources = process.get(resource_type, {})
                for resource_id in resources.keys():
                    if resource_id not in self.resource_ids:
                        self.warnings.append(f"프로세스 {process.get('process_id', 'unknown')}에서 참조하는 {resource_type} {resource_id}가 존재하지 않습니다")
        
        # 플로우에서 프로세스 참조 검증
        flows = data.get('flows', [])
        for flow in flows:
            if flow.get('flow_type') == 'process_chain':
                sequence = flow.get('process_sequence', [])
                for process_id in sequence:
                    if process_id not in self.process_ids:
                        self.errors.append(f"플로우 {flow.get('flow_id', 'unknown')}에서 참조하는 프로세스 {process_id}가 존재하지 않습니다")
            
            elif flow.get('flow_type') == 'pipeline':
                stages = flow.get('pipeline_stages', [])
                for stage in stages:
                    process_id = stage.get('process_id')
                    if process_id and process_id not in self.process_ids:
                        self.errors.append(f"파이프라인 {flow.get('flow_id', 'unknown')}에서 참조하는 프로세스 {process_id}가 존재하지 않습니다")
    
    def _is_valid_id(self, id_string: str) -> bool:
        """
        ID 문자열이 유효한지 검증합니다.
        
        Args:
            id_string: 검증할 ID 문자열
            
        Returns:
            bool: 유효성 여부
        """
        if not isinstance(id_string, str):
            return False
        
        # 대문자, 숫자, 밑줄만 허용하는 패턴
        pattern = r'^[A-Z0-9_]+$'
        return bool(re.match(pattern, id_string))
    
    def get_validation_report(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        검증 리포트를 생성합니다.
        
        Args:
            data: 검증할 데이터
            
        Returns:
            Dict[str, Any]: 검증 리포트
        """
        is_valid, errors, warnings = self.validate_all(data)
        
        return {
            'is_valid': is_valid,
            'error_count': len(errors),
            'warning_count': len(warnings),
            'errors': errors,
            'warnings': warnings,
            'summary': {
                'processes': len(self.process_ids),
                'resources': len(self.resource_ids), 
                'flows': len(self.flow_ids)
            }
        }


# 편의 함수
def validate_manufacturing_data(data: Dict[str, Any]) -> Tuple[bool, List[str], List[str]]:
    """
    제조 데이터 검증 편의 함수
    
    Args:
        data: 검증할 데이터
        
    Returns:
        Tuple[bool, List[str], List[str]]: (검증성공여부, 에러목록, 경고목록)
    """
    validator = ManufacturingDataValidator()
    return validator.validate_all(data)


if __name__ == "__main__":
    # 테스트용 코드
    print("=== Manufacturing Data Validator 테스트 ===")
    
    # 샘플 데이터로 테스트
    sample_data = {
        "simulation_info": {
            "simulation_name": "테스트 시뮬레이션",
            "simulation_time": 100
        },
        "processes": [
            {
                "process_id": "TEST_P1",
                "process_name": "테스트 프로세스",
                "process_type": "manufacturing",
                "processing_time": 10.0,
                "required_machines": ["TEST_M1"]
            }
        ],
        "resources": [
            {
                "resource_id": "TEST_M1",
                "name": "테스트 머신",
                "resource_type": "machine",
                "capacity": 1
            }
        ],
        "flows": [
            {
                "flow_id": "TEST_F1",
                "flow_name": "테스트 플로우",
                "flow_type": "process_chain",
                "process_sequence": ["TEST_P1"]
            }
        ]
    }
    
    validator = ManufacturingDataValidator()
    report = validator.get_validation_report(sample_data)
    
    print(f"검증 결과: {'성공' if report['is_valid'] else '실패'}")
    print(f"에러 {report['error_count']}개, 경고 {report['warning_count']}개")
    
    if report['errors']:
        print("에러 목록:")
        for error in report['errors']:
            print(f"  - {error}")
    
    if report['warnings']:
        print("경고 목록:")
        for warning in report['warnings']:
            print(f"  - {warning}")
    
    print("✅ 테스트 완료")