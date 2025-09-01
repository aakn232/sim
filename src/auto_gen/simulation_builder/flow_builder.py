"""
Flow Builder Module

이 모듈은 생성된 공정 객체들을 ProcessChain으로 연결하고 자재 공급 패턴을 설정합니다.
"""

from typing import Dict, List, Any, Optional
from src.auto_gen.config_parser.object_factory import ObjectFactory
from src.Flow.process_chain import ProcessChain
from src.Flow.multi_group_flow import MultiProcessGroup
from src.Flow.advanced_workflow import AdvancedWorkflowManager
from src.Processes.supply import MaterialSupplyManager, SupplyRoute


class FlowBuilder:
    """
    시뮬레이션의 공정 흐름을 구성하는 클래스
    """
    
    def __init__(self, object_factory: ObjectFactory):
        """
        FlowBuilder 초기화
        
        Args:
            object_factory: 객체 생성을 담당하는 ObjectFactory 인스턴스
        """
        self.object_factory = object_factory
        self.process_chains = {}
        self.workflows = {}
        self.supply_network = {}
        
    def build_flow(self, config_data: Dict[str, Any], 
                   resources: Dict[str, Any], 
                   processes: Dict[str, Any]) -> Dict[str, Any]:
        """
        설정 데이터를 기반으로 공정 흐름을 빌드합니다.
        
        Args:
            config_data: config.yaml에서 파싱된 설정 데이터
            resources: ResourceBuilder에서 생성된 자원들
            processes: ProcessBuilder에서 생성된 공정들
            
        Returns:
            빌드된 공정 흐름의 딕셔너리
        """
        # config.yaml의 실제 구조에 맞게 수정
        if 'process_info' in config_data:
            process_info = config_data['process_info']
            
            # ProcessChain 구성
            if 'process_chains' in process_info:
                self._build_process_chains(process_info['process_chains'], resources, processes)
                
            # MultiGroupFlow 구성
            if 'multi_group_flows' in process_info:
                self._build_multi_group_flows(process_info['multi_group_flows'], resources, processes)
                
            # AdvancedWorkflow 구성
            if 'advanced_workflows' in process_info:
                self._build_advanced_workflows(process_info['advanced_workflows'], resources, processes)
            
            # Workflows 구성 (config.yaml의 workflows 섹션)
            if 'workflows' in process_info:
                # workflows를 process_chains로도 변환하여 처리
                self._build_process_chains_from_workflows(process_info['workflows'], resources, processes)
                # workflows를 AdvancedWorkflowManager로도 변환하여 처리
                self._build_workflows(process_info['workflows'], resources, processes)
                
            # 자재 공급 네트워크 구성
            if 'supply_system' in process_info:
                self._build_supply_network(process_info['supply_system'], resources, processes)
        
        # 기존 구조도 지원 (하위 호환성)
        else:
            # ProcessChain 구성
            if 'process_chains' in config_data:
                self._build_process_chains(config_data['process_chains'], resources, processes)
                
            # MultiGroupFlow 구성
            if 'multi_group_flows' in config_data:
                self._build_multi_group_flows(config_data['multi_group_flows'], resources, processes)
                
            # AdvancedWorkflow 구성
            if 'advanced_workflows' in config_data:
                self._build_advanced_workflows(config_data['advanced_workflows'], resources, processes)
                
            # 자재 공급 네트워크 구성
            if 'supply_network' in config_data:
                self._build_supply_network(config_data['supply_network'], resources, processes)
            
        return {
            'process_chains': self.process_chains,
            'workflows': self.workflows,
            'supply_network': self.supply_network
        }
    
    def _build_process_chains(self, chains_config: List[Dict[str, Any]], 
                             resources: Dict[str, Any], 
                             processes: Dict[str, Any]):
        """ProcessChain들을 구성합니다."""
        for chain_config in chains_config:
            chain_id = chain_config['id']
            chain = self._create_process_chain(chain_config, resources, processes)
            self.process_chains[chain_id] = chain
    
    def _create_process_chain(self, chain_config: Dict[str, Any], 
                             resources: Dict[str, Any], 
                             processes: Dict[str, Any]) -> ProcessChain:
        """개별 ProcessChain을 생성합니다."""
        # 체인의 기본 정보
        name = chain_config.get('name', f"Chain_{chain_config['id']}")
        description = chain_config.get('description', '')
        
        # 체인에 포함될 공정들
        process_sequence = chain_config.get('process_sequence', [])
        chain_processes = []
        
        for process_id in process_sequence:
            # 공정 타입별로 공정 찾기
            process = None
            for process_type, process_dict in processes.items():
                if process_id in process_dict:
                    process = process_dict[process_id]
                    break
            
            if process:
                chain_processes.append(process)
            else:
                print(f"경고: 공정 {process_id}를 찾을 수 없습니다.")
        
        # ProcessChain 생성
        chain = ProcessChain(processes=chain_processes)
        
        # 공정들을 체인에 추가
        for process in chain_processes:
            chain.add_process(process)
        
        return chain
    
    def _build_multi_group_flows(self, flows_config: List[Dict[str, Any]], 
                                resources: Dict[str, Any], 
                                processes: Dict[str, Any]):
        """MultiProcessGroup들을 구성합니다."""
        for flow_config in flows_config:
            flow_id = flow_config['id']
            flow = self._create_multi_process_group(flow_config, resources, processes)
            self.workflows[f"multi_group_{flow_id}"] = flow
    
    def _create_multi_process_group(self, flow_config: Dict[str, Any], 
                                   resources: Dict[str, Any], 
                                   processes: Dict[str, Any]) -> MultiProcessGroup:
        """개별 MultiProcessGroup을 생성합니다."""
        name = flow_config.get('name', f"MultiProcessGroup_{flow_config['id']}")
        description = flow_config.get('description', '')
        
        # 그룹 구성
        groups = flow_config.get('groups', [])
        group_processes = {}
        
        for group in groups:
            group_name = group['name']
            group_process_ids = group.get('processes', [])
            group_processes[group_name] = []
            
            for process_id in group_process_ids:
                # 공정 찾기
                process = None
                for process_type, process_dict in processes.items():
                    if process_id in process_dict:
                        process = process_dict[process_id]
                        break
                
                if process:
                    group_processes[group_name].append(process)
        
        # MultiProcessGroup 생성 (간단한 버전)
        # 실제 구현에서는 더 복잡한 로직이 필요할 수 있음
        flow = MultiProcessGroup()
        
        return flow
    
    def _build_advanced_workflows(self, workflows_config: List[Dict[str, Any]], 
                                 resources: Dict[str, Any], 
                                 processes: Dict[str, Any]):
        """AdvancedWorkflowManager들을 구성합니다."""
        for workflow_config in workflows_config:
            workflow_id = workflow_config['id']
            workflow = self._create_advanced_workflow_manager(workflow_config, resources, processes)
            self.workflows[f"advanced_{workflow_id}"] = workflow
    
    def _create_advanced_workflow_manager(self, workflow_config: Dict[str, Any], 
                                         resources: Dict[str, Any], 
                                         processes: Dict[str, Any]) -> AdvancedWorkflowManager:
        """개별 AdvancedWorkflowManager를 생성합니다."""
        name = workflow_config.get('name', f"AdvancedWorkflow_{workflow_config['id']}")
        description = workflow_config.get('description', '')
        
        # SimPy 환경 생성 (간단한 버전)
        import simpy
        env = simpy.Environment()
        
        # AdvancedWorkflowManager 생성
        workflow = AdvancedWorkflowManager(env=env)
        
        # 워크플로우 단계들
        steps = workflow_config.get('steps', [])
        
        for step in steps:
            step_name = step['name']
            step_process_ids = step.get('processes', [])
            step_processes = []
            
            for process_id in step_process_ids:
                # 공정 찾기
                process = None
                for process_type, process_dict in processes.items():
                    if process_id in process_dict:
                        process = process_dict[process_id]
                        break
                
                if process:
                    step_processes.append(process)
            
            # 공정들을 워크플로우에 등록
            for process in step_processes:
                workflow.register_process(process)
        
        return workflow
    
    def _build_process_chains_from_workflows(self, workflows_config: List[Dict[str, Any]], 
                                           resources: Dict[str, Any], 
                                           processes: Dict[str, Any]):
        """workflows 설정으로부터 ProcessChain들을 생성합니다."""
        for workflow_config in workflows_config:
            workflow_id = workflow_config['id']
            chain = self._create_process_chain_from_workflow(workflow_config, resources, processes)
            self.process_chains[workflow_id] = chain
    
    def _create_process_chain_from_workflow(self, workflow_config: Dict[str, Any], 
                                           resources: Dict[str, Any], 
                                           processes: Dict[str, Any]) -> ProcessChain:
        """workflow 설정으로부터 ProcessChain을 생성합니다."""
        workflow_id = workflow_config['id']
        workflow_name = workflow_config.get('name', f"Chain_{workflow_id}")
        
        # process_chain에서 공정들을 찾아서 체인에 추가
        process_chain = workflow_config.get('process_chain', [])
        chain_processes = []
        
        for process_info in process_chain:
            process_id = process_info['process_id']
            order = process_info.get('order', 0)
            
            # 공정 찾기
            process = None
            for process_type, process_dict in processes.items():
                if process_id in process_dict:
                    process = process_dict[process_id]
                    break
            
            if process:
                chain_processes.append(process)
            else:
                print(f"경고: 공정 {process_id}를 찾을 수 없습니다.")
        
        # ProcessChain 생성
        chain = ProcessChain(processes=chain_processes)
        
        # 공정들을 체인에 추가
        for process in chain_processes:
            chain.add_process(process)
        
        return chain
    
    def _build_workflows(self, workflows_config: List[Dict[str, Any]], 
                        resources: Dict[str, Any], 
                        processes: Dict[str, Any]):
        """workflows 설정으로부터 AdvancedWorkflowManager들을 생성합니다."""
        for workflow_config in workflows_config:
            workflow_id = workflow_config['id']
            workflow = self._create_workflow_from_config(workflow_config, resources, processes)
            self.workflows[f"workflow_{workflow_id}"] = workflow
    
    def _create_workflow_from_config(self, workflow_config: Dict[str, Any], 
                                    resources: Dict[str, Any], 
                                    processes: Dict[str, Any]) -> AdvancedWorkflowManager:
        """workflow 설정으로부터 AdvancedWorkflowManager를 생성합니다."""
        workflow_id = workflow_config['id']
        workflow_name = workflow_config.get('name', f"Workflow_{workflow_id}")
        
        # SimPy 환경 생성
        import simpy
        env = simpy.Environment()
        
        # AdvancedWorkflowManager 생성
        workflow = AdvancedWorkflowManager(env=env)
        
        # process_chain에서 공정들을 찾아서 워크플로우에 등록
        process_chain = workflow_config.get('process_chain', [])
        
        for process_info in process_chain:
            process_id = process_info['process_id']
            
            # 공정 찾기
            process = None
            for process_type, process_dict in processes.items():
                if process_id in process_dict:
                    process = process_dict[process_id]
                    break
            
            if process:
                workflow.register_process(process)
            else:
                print(f"경고: 공정 {process_id}를 찾을 수 없습니다.")
        
        return workflow
    
    def _build_supply_network(self, network_config: Dict[str, Any], 
                             resources: Dict[str, Any], 
                             processes: Dict[str, Any]):
        """자재 공급 네트워크를 구성합니다."""
        # MaterialSupplyManager 설정 (config.yaml의 supply_system에서 직접 가져옴)
        if 'material_supply_manager' in network_config:
            self.supply_network['manager'] = network_config['material_supply_manager']
        
        # SupplyRoute들 설정 (config.yaml의 supply_system에서 직접 가져옴)
        if 'material_supply_manager' in network_config:
            manager_config = network_config['material_supply_manager']
            if 'supply_routes' in manager_config:
                self.supply_network['routes'] = manager_config['supply_routes']
        
        # 자재 공급 패턴 설정
        if 'supply_patterns' in network_config:
            self._configure_supply_patterns(network_config['supply_patterns'], 
                                          resources, processes)
    
    def _configure_supply_patterns(self, patterns_config: List[Dict[str, Any]], 
                                   resources: Dict[str, Any], 
                                   processes: Dict[str, Any]):
        """자재 공급 패턴을 설정합니다."""
        for pattern in patterns_config:
            pattern_type = pattern.get('type', 'just_in_time')
            
            if pattern_type == 'just_in_time':
                self._setup_just_in_time_supply(pattern, resources, processes)
            elif pattern_type == 'kanban':
                self._setup_kanban_supply(pattern, resources, processes)
            elif pattern_type == 'mrp':
                self._setup_mrp_supply(pattern, resources, processes)
    
    def _setup_just_in_time_supply(self, pattern_config: Dict[str, Any], 
                                   resources: Dict[str, Any], 
                                   processes: Dict[str, Any]):
        """JIT 공급 패턴을 설정합니다."""
        # JIT 관련 설정 구현
        pass
    
    def _setup_kanban_supply(self, pattern_config: Dict[str, Any], 
                             resources: Dict[str, Any], 
                             processes: Dict[str, Any]):
        """카반 공급 패턴을 설정합니다."""
        # 카반 관련 설정 구현
        pass
    
    def _setup_mrp_supply(self, pattern_config: Dict[str, Any], 
                          resources: Dict[str, Any], 
                          processes: Dict[str, Any]):
        """MRP 공급 패턴을 설정합니다."""
        # MRP 관련 설정 구현
        pass
    
    def get_process_chain(self, chain_id: str) -> Optional[ProcessChain]:
        """특정 ProcessChain을 반환합니다."""
        return self.process_chains.get(chain_id)
    
    def get_workflow(self, workflow_id: str):
        """특정 워크플로우를 반환합니다."""
        return self.workflows.get(workflow_id)
    
    def get_supply_network(self) -> Dict[str, Any]:
        """자재 공급 네트워크를 반환합니다."""
        return self.supply_network
    
    def validate_flow(self) -> List[str]:
        """
        구성된 공정 흐름의 유효성을 검증합니다.
        
        Returns:
            검증 오류 메시지 리스트
        """
        errors = []
        
        # ProcessChain 검증
        for chain_id, chain in self.process_chains.items():
            if not chain.processes:
                errors.append(f"ProcessChain {chain_id}에 공정이 없습니다.")
        
        # 워크플로우 검증
        for workflow_id, workflow in self.workflows.items():
            if hasattr(workflow, 'processes') and not workflow.processes:
                errors.append(f"워크플로우 {workflow_id}에 공정이 없습니다.")
        
        # 자재 공급 네트워크 검증
        if not self.supply_network:
            errors.append("자재 공급 네트워크가 구성되지 않았습니다.")
        
        return errors
    
    def get_execution_order(self) -> List[str]:
        """
        공정 실행 순서를 반환합니다.
        
        Returns:
            실행 순서 리스트
        """
        execution_order = []
        
        # ProcessChain들을 순서대로 실행
        for chain_id in self.process_chains.keys():
            execution_order.append(f"chain:{chain_id}")
        
        # 워크플로우들을 순서대로 실행
        for workflow_id in self.workflows.keys():
            execution_order.append(f"workflow:{workflow_id}")
        
        return execution_order
