"""
Resource Mapping 모듈: 프로세스의 Input 자원과 Buffer 간의 매핑을 정의합니다.

이 모듈은 프로세스가 필요로 하는 자원이 어느 버퍼에서 얼마나 가져와야 하는지
명시하는 매핑 클래스를 제공합니다.
"""

from typing import Any, Optional
from dataclasses import dataclass
from src.Resource.buffer import Buffer


@dataclass
class ResourceMapping:
    """
    프로세스의 입력 자원과 물리적 버퍼 간의 매핑을 정의하는 클래스
    
    이 클래스는 프로세스가 실행되기 전에 어느 버퍼에서 얼마나 많은 자원을
    가져와야 하는지 명시합니다.
    """
    
    resource_id: str  # 자원 ID (input_resources에서 정의된 자원과 매칭)
    buffer: Buffer    # 자원을 가져올 물리적 버퍼
    required_quantity: int  # 필요한 자원 수량
    resource_name: Optional[str] = None  # 자원 이름 (선택적)
    
    def __post_init__(self):
        """매핑 생성 후 검증"""
        if self.required_quantity <= 0:
            raise ValueError(f"required_quantity는 0보다 커야 합니다: {self.required_quantity}")
        
        if not isinstance(self.buffer, Buffer):
            raise ValueError(f"buffer는 Buffer 인스턴스여야 합니다: {type(self.buffer)}")
        
        if self.resource_name is None:
            self.resource_name = self.resource_id
    
    def is_available(self) -> bool:
        """
        버퍼에 필요한 만큼의 자원이 준비되어 있는지 확인
        
        Returns:
            bool: 자원이 충분히 준비되어 있으면 True
        """
        current_quantity = len(self.buffer.store.items)
        return current_quantity >= self.required_quantity
    
    def get_availability_info(self) -> dict:
        """
        자원 가용성 정보를 반환
        
        Returns:
            dict: 현재 상태 정보
        """
        current_quantity = len(self.buffer.store.items)
        return {
            'resource_id': self.resource_id,
            'resource_name': self.resource_name,
            'buffer_id': self.buffer.resource_id,
            'required_quantity': self.required_quantity,
            'current_quantity': current_quantity,
            'is_available': self.is_available(),
            'shortage': max(0, self.required_quantity - current_quantity)
        }
    
    def __str__(self) -> str:
        """문자열 표현"""
        return f"ResourceMapping({self.resource_id} -> {self.buffer.resource_id}: {self.required_quantity}개)"
    
    def __repr__(self) -> str:
        """개발자용 문자열 표현"""
        return (f"ResourceMapping(resource_id='{self.resource_id}', "
                f"buffer='{self.buffer.resource_id}', "
                f"required_quantity={self.required_quantity})")
