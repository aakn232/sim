from src.Resource.resource_base import Resource, ResourceType


class Product(Resource):
    """SimPy 시뮬레이션을 위한 제품 모델을 정의하는 클래스입니다."""

    def __init__(self, resource_name: str, resource_id: str = None,
                 resource_type: ResourceType = ResourceType.SEMI_FINISHED,
                 resource_manager=None):
        """제품을 초기화합니다.
        
        Args:
            resource_name (str): 제품의 이름 (필수)
            resource_id (str): 제품의 고유 ID (선택적, 제공된 경우에만 사용)
            resource_type (ResourceType): 제품의 자원 타입 (원자재/반제품/완제품, 선택적, 기본값: ResourceType.SEMI_FINISHED)
            resource_manager: 리소스매니저 (선택적, 제공되면 자동 등록)
        """
        self.resource_id = resource_id  
        self.resource_name = resource_name
        self.resource_type = resource_type
        
        # Resource 기본 클래스 초기화
        super().__init__(
            resource_id=resource_id,
            resource_name=resource_name,
            resource_type=resource_type
        )
        
        # 리소스매니저에 자동 등록
        if resource_manager:
            # resource_id에 'register_product'가 포함된 경우에만 register_product_template 사용
            if 'register_product' in resource_id:
                resource_manager.register_product_template(
                    product_name=resource_name,
                    product_instance=self  # 자기 자신을 템플릿으로 등록
                )
                print(f"[시간 0.0] Product 템플릿 등록 완료: {resource_name} (ID: {resource_id})")
            else:
                # 그 외의 경우 아무것도 하지 않음
                pass

    def __str__(self):
        """제품 정보를 문자열로 반환합니다."""
        return f"제품[{self.resource_id}] {self.resource_name}"
                
    def __repr__(self):
        """제품의 상세 정보를 반환합니다."""
        return f"Product(id='{self.resource_id}', resource_name='{self.resource_name}')"