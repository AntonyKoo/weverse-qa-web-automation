"""
이메일 인증코드 가져오기 유틸리티
현재: 수동 입력
향후: Gmail API를 통한 자동 가져오기 지원 예정
"""
import time
import re
import imaplib
import email
from email.header import decode_header
from typing import Optional


def get_verification_code_manual(timeout: int = 120) -> str:
    """
    수동으로 인증코드 입력받기 (프롬프트 사용)
    
    Args:
        timeout: 대기 시간 (초)
    
    Returns:
        인증코드 문자열
    """
    print("\n" + "=" * 60)
    print("⚠️  인증코드 입력 필요")
    print("=" * 60)
    print("이메일에서 인증코드를 확인하고 아래에 입력해주세요.")
    print(f"(최대 {timeout}초 대기, 'skip' 입력 시 건너뛰기)")
    print("=" * 60 + "\n")
    
    start_time = time.time()
    while time.time() - start_time < timeout:
        try:
            code = input("인증코드 입력: ").strip()
            if code.lower() == 'skip':
                print("인증코드 입력을 건너뜁니다.\n")
                return ""
            if code and code.isdigit():
                print(f"입력된 인증코드: {code}\n")
                return code
            elif code:
                print("⚠️  숫자만 입력해주세요. (예: 123456)\n")
        except KeyboardInterrupt:
            print("\n입력이 취소되었습니다.\n")
            return ""
        except EOFError:
            print("\n입력이 종료되었습니다.\n")
            return ""
    
    print(f"\n⚠️  타임아웃: {timeout}초 내에 인증코드를 입력하지 못했습니다.\n")
    return ""


def get_verification_code_from_gmail(
    email_address: str,
    app_password: str,
    sender: str = "noreply@weverse.io",
    timeout: int = 120
) -> Optional[str]:
    """
    Gmail에서 인증코드 자동 가져오기 (향후 구현)
    
    Args:
        email_address: Gmail 주소
        app_password: Gmail 앱 비밀번호
        sender: 발신자 이메일 주소
        timeout: 대기 시간 (초)
    
    Returns:
        인증코드 문자열 또는 None
    """
    # TODO: Gmail API 또는 IMAP을 사용한 구현
    # 현재는 미구현 상태
    print("⚠️  Gmail 자동 가져오기는 아직 구현되지 않았습니다.")
    print("⚠️  수동 입력을 사용합니다.")
    return get_verification_code_manual(timeout)


def extract_code_from_text(text: str) -> Optional[str]:
    """
    텍스트에서 인증코드 추출 (6자리 숫자)
    
    Args:
        text: 검색할 텍스트
    
    Returns:
        인증코드 문자열 또는 None
    """
    # 6자리 숫자 패턴 찾기
    patterns = [
        r'\b\d{6}\b',  # 6자리 숫자
        r'인증코드[:\s]*(\d{6})',  # "인증코드: 123456" 형식
        r'verification code[:\s]*(\d{6})',  # "verification code: 123456" 형식
        r'code[:\s]*(\d{6})',  # "code: 123456" 형식
    ]
    
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            code = match.group(1) if match.groups() else match.group(0)
            if len(code) == 6 and code.isdigit():
                return code
    
    return None

