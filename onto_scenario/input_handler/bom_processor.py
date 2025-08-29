# -*- coding: utf-8 -*-
"""
BOM (Bill of Materials) 처리 모듈

제품의 부품 구성정보를 분석하고 
제조 공정의 입력/출력 관계를 자동으로 추론합니다.
"""

from typing import Dict, List, Any, Optional, Set, Tuple
from collections import defaultdict, deque
import networkx as nx


class BOMProcessor:
    """BOM 정보를 처리하고 제조 공정과의 관계를 분석하는 클래스"""
    
    def __init__(self):
        """BOM 처리기 초기화"""
        self.products: Dict[str, Dict[str, Any]] = {}
        self.bom_graph = nx.DiGraph()
        self.process_flow_graph = nx.DiGraph()
    
    def load_products(self, resources: List[Dict[str, Any]]) -> None:
        """
        리소스 리스트에서 제품 정보를 로드합니다.
        
        Args:
            resources: 리소스 리스트
        """
        self.products.clear()
        
        for resource in resources:
            if resource.get('resource_type') == 'product':
                product_id = resource.get('resource_id')
                if product_id:
                    self.products[product_id] = resource
                    
                    # BOM 그래프에 노드 추가
                    self.bom_graph.add_node(product_id, **resource)
                    
                    # BOM 관계 추가
                    bom_components = resource.get('bom_components', [])
                    for component in bom_components:
                        component_id = component.get('component_id')
                        quantity = component.get('quantity', 1)
                        
                        if component_id:
                            # 컴포넌트도 노드에 추가 (이미 있으면 무시됨)
                            self.bom_graph.add_node(component_id)
                            # 간선 추가 (component -> product)
                            self.bom_graph.add_edge(component_id, product_id, quantity=quantity)
        
        print(f"✓ 제품 {len(self.products)}개 로드 완료")
    
    def build_process_flow_graph(self, processes: List[Dict[str, Any]]) -> None:
        """
        프로세스 정보로부터 공정 흐름 그래프를 구축합니다.
        
        Args:
            processes: 프로세스 리스트
        """
        self.process_flow_graph.clear()
        
        for process in processes:
            process_id = process.get('process_id')
            if not process_id:
                continue
            
            # 프로세스 노드 추가
            self.process_flow_graph.add_node(process_id, **process)
            
            # 입력/출력 관계 분석
            input_resources = process.get('input_resources', {})
            output_resources = process.get('output_resources', {})
            
            # 다른 프로세스와의 연결 관계 찾기
            for other_process in processes:
                other_id = other_process.get('process_id')
                if other_id == process_id or not other_id:
                    continue
                
                other_input = other_process.get('input_resources', {})
                other_output = other_process.get('output_resources', {})
                
                # 현재 프로세스의 출력이 다른 프로세스의 입력인 경우
                for output_product_id in output_resources.keys():
                    if output_product_id in other_input:
                        self.process_flow_graph.add_edge(process_id, other_id, 
                                                       connection_type='sequential',
                                                       shared_product=output_product_id)
        
        print(f"✓ 공정 흐름 그래프 구축 완료 (노드: {len(self.process_flow_graph.nodes)}, 간선: {len(self.process_flow_graph.edges)})")
    
    def get_product_hierarchy(self) -> Dict[str, List[str]]:
        """
        제품 계층 구조를 분석합니다.
        
        Returns:
            Dict[str, List[str]]: 제품 타입별 제품 리스트
        """
        hierarchy = defaultdict(list)
        
        for product_id, product_info in self.products.items():
            product_type = product_info.get('product_type', 'unknown')
            hierarchy[product_type].append(product_id)
        
        return dict(hierarchy)
    
    def get_manufacturing_sequence(self) -> List[List[str]]:
        """
        제조 순서를 추론합니다.
        
        Returns:
            List[List[str]]: 제조 레벨별 제품 그룹들
        """
        if not self.bom_graph.nodes:
            return []
        
        # 위상 정렬을 사용해서 제조 순서 결정
        try:
            # 역방향으로 정렬 (원재료부터 완제품 순)
            reversed_graph = self.bom_graph.reverse()
            topo_order = list(nx.topological_sort(reversed_graph))
            
            # 레벨별로 그룹화
            levels = []
            remaining = set(topo_order)
            
            while remaining:
                current_level = []
                for node in topo_order:
                    if node not in remaining:
                        continue
                    
                    # 현재 노드의 모든 선행 조건이 이미 처리되었는지 확인
                    predecessors = set(reversed_graph.predecessors(node))
                    if predecessors.issubset(set().union(*levels) if levels else set()):
                        current_level.append(node)
                
                if current_level:
                    levels.append(current_level)
                    remaining -= set(current_level)
                else:
                    # 순환 참조 등의 문제로 무한루프 방지
                    levels.append(list(remaining))
                    break
            
            return levels
            
        except nx.NetworkXError:
            # 순환 참조가 있는 경우 제품 타입별로 정렬
            hierarchy = self.get_product_hierarchy()
            sequence = []
            for product_type in ['raw_material', 'semi_finished', 'finished_product']:
                if product_type in hierarchy:
                    sequence.append(hierarchy[product_type])
            return sequence
    
    def find_missing_processes(self, processes: List[Dict[str, Any]]) -> List[Dict[str, str]]:
        """
        BOM 정보를 바탕으로 누락된 프로세스를 찾습니다.
        
        Args:
            processes: 현재 정의된 프로세스 리스트
            
        Returns:
            List[Dict[str, str]]: 누락된 프로세스 정보 리스트
        """
        missing_processes = []
        
        # 현재 프로세스에서 처리되는 제품들 수집
        processed_products = set()
        for process in processes:
            input_resources = process.get('input_resources', {})
            output_resources = process.get('output_resources', {})
            processed_products.update(input_resources.keys())
            processed_products.update(output_resources.keys())
        
        # BOM에서 필요한 변환 과정 찾기
        for product_id, product_info in self.products.items():
            bom_components = product_info.get('bom_components', [])
            
            if bom_components:  # 조립이 필요한 제품
                component_ids = [comp.get('component_id') for comp in bom_components]
                
                # 해당 조립 프로세스가 존재하는지 확인
                assembly_process_found = False
                for process in processes:
                    output_resources = process.get('output_resources', {})
                    if product_id in output_resources:
                        assembly_process_found = True
                        break
                
                if not assembly_process_found:
                    missing_processes.append({
                        'suggested_process_id': f"ASSEMBLY_{product_id}",
                        'suggested_process_name': f"{product_info.get('name', product_id)} 조립공정",
                        'suggested_process_type': 'assembly',
                        'target_product': product_id,
                        'required_components': component_ids,
                        'reason': f"제품 {product_id}의 BOM에 정의된 조립 공정이 없음"
                    })
        
        return missing_processes
    
    def suggest_buffer_allocations(self, processes: List[Dict[str, Any]]) -> Dict[str, List[str]]:
        """
        공정 흐름을 바탕으로 중간 버퍼 할당을 제안합니다.
        
        Args:
            processes: 프로세스 리스트
            
        Returns:
            Dict[str, List[str]]: 버퍼 타입별 제안 버퍼 ID 리스트
        """
        suggestions = defaultdict(list)
        
        # 공정 흐름 그래프 구축
        self.build_process_flow_graph(processes)
        
        # 순차 연결된 프로세스들 사이에 중간 버퍼 제안
        for edge in self.process_flow_graph.edges(data=True):
            from_process, to_process, edge_data = edge
            
            if edge_data.get('connection_type') == 'sequential':
                shared_product = edge_data.get('shared_product')
                buffer_id = f"BUFFER_{from_process}_{to_process}"
                
                suggestions['intermediate'].append({
                    'buffer_id': buffer_id,
                    'buffer_name': f"{from_process} → {to_process} 중간버퍼",
                    'from_process': from_process,
                    'to_process': to_process,
                    'shared_product': shared_product,
                    'suggested_capacity': 25,
                    'buffer_type': 'intermediate'
                })
        
        return dict(suggestions)
    
    def analyze_material_flow(self) -> Dict[str, Any]:
        """
        자재 흐름을 분석합니다.
        
        Returns:
            Dict[str, Any]: 자재 흐름 분석 결과
        """
        analysis = {
            'total_products': len(self.products),
            'product_hierarchy': self.get_product_hierarchy(),
            'manufacturing_sequence': self.get_manufacturing_sequence(),
            'bom_complexity': {
                'total_edges': len(self.bom_graph.edges),
                'max_components_per_product': 0,
                'products_with_bom': 0
            },
            'flow_metrics': {
                'total_processes': len(self.process_flow_graph.nodes),
                'sequential_connections': len(self.process_flow_graph.edges)
            }
        }
        
        # BOM 복잡도 계산
        max_components = 0
        products_with_bom = 0
        
        for product_id, product_info in self.products.items():
            bom_components = product_info.get('bom_components', [])
            if bom_components:
                products_with_bom += 1
                max_components = max(max_components, len(bom_components))
        
        analysis['bom_complexity']['max_components_per_product'] = max_components
        analysis['bom_complexity']['products_with_bom'] = products_with_bom
        
        return analysis
    
    def get_process_recommendations(self, processes: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        BOM 분석을 바탕으로 프로세스 개선 권장사항을 제공합니다.
        
        Args:
            processes: 현재 프로세스 리스트
            
        Returns:
            Dict[str, Any]: 권장사항
        """
        recommendations = {
            'missing_processes': self.find_missing_processes(processes),
            'suggested_buffers': self.suggest_buffer_allocations(processes),
            'material_flow_analysis': self.analyze_material_flow(),
            'optimization_suggestions': []
        }
        
        # 최적화 제안
        manufacturing_sequence = self.get_manufacturing_sequence()
        if len(manufacturing_sequence) > 2:
            recommendations['optimization_suggestions'].append({
                'type': 'parallel_processing',
                'description': f"{len(manufacturing_sequence)}레벨의 제조 단계가 있어 병렬 처리 가능성 검토 필요",
                'affected_levels': len(manufacturing_sequence)
            })
        
        if len(self.process_flow_graph.edges) < len(self.process_flow_graph.nodes) - 1:
            recommendations['optimization_suggestions'].append({
                'type': 'process_connectivity',
                'description': "일부 프로세스들 간의 연결 관계가 명확하지 않음. 입력/출력 리소스 검토 필요",
                'isolated_processes': [
                    node for node in self.process_flow_graph.nodes 
                    if self.process_flow_graph.degree(node) == 0
                ]
            })
        
        return recommendations


# 편의 함수들
def process_bom_data(resources: List[Dict[str, Any]], processes: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    BOM 데이터 처리 편의 함수
    
    Args:
        resources: 리소스 리스트
        processes: 프로세스 리스트
        
    Returns:
        Dict[str, Any]: BOM 처리 결과
    """
    processor = BOMProcessor()
    processor.load_products(resources)
    recommendations = processor.get_process_recommendations(processes)
    
    return {
        'analysis': processor.analyze_material_flow(),
        'recommendations': recommendations
    }


if __name__ == "__main__":
    # 테스트용 코드
    print("=== BOM Processor 테스트 ===")
    
    # 샘플 데이터
    sample_resources = [
        {
            'resource_id': 'RAW_A',
            'name': '원자재 A',
            'resource_type': 'product',
            'product_type': 'raw_material'
        },
        {
            'resource_id': 'RAW_B',
            'name': '원자재 B',
            'resource_type': 'product',
            'product_type': 'raw_material'
        },
        {
            'resource_id': 'SEMI_C',
            'name': '반제품 C',
            'resource_type': 'product',
            'product_type': 'semi_finished',
            'bom_components': [
                {'component_id': 'RAW_A', 'quantity': 2},
                {'component_id': 'RAW_B', 'quantity': 1}
            ]
        },
        {
            'resource_id': 'FINAL_D',
            'name': '완제품 D',
            'resource_type': 'product',
            'product_type': 'finished_product',
            'bom_components': [
                {'component_id': 'SEMI_C', 'quantity': 1},
                {'component_id': 'RAW_A', 'quantity': 1}
            ]
        }
    ]
    
    sample_processes = [
        {
            'process_id': 'PROCESS_1',
            'process_name': '프로세스 1',
            'input_resources': {'RAW_A': 2, 'RAW_B': 1},
            'output_resources': {'SEMI_C': 1}
        }
    ]
    
    # 테스트 실행
    processor = BOMProcessor()
    processor.load_products(sample_resources)
    
    print("제품 계층 구조:")
    hierarchy = processor.get_product_hierarchy()
    for product_type, products in hierarchy.items():
        print(f"  {product_type}: {products}")
    
    print("\n제조 순서:")
    sequence = processor.get_manufacturing_sequence()
    for i, level in enumerate(sequence):
        print(f"  레벨 {i+1}: {level}")
    
    print("\n권장사항:")
    recommendations = processor.get_process_recommendations(sample_processes)
    missing = recommendations.get('missing_processes', [])
    print(f"  누락된 프로세스: {len(missing)}개")
    for process in missing:
        print(f"    - {process['suggested_process_name']}")
    
    print("\n✅ 테스트 완료")