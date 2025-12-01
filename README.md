# Weverse 자동화 테스트

Python과 Playwright를 사용한 Weverse 웹 자동화 테스트 프로젝트입니다.

## 설치 방법

1. Python 가상환경 생성 및 활성화 (선택사항)
```bash
python3 -m venv venv
source venv/bin/activate  # Mac/Linux
```

2. 필요한 패키지 설치
```bash
pip install -r requirements.txt
```

3. Playwright 브라우저 설치
```bash
playwright install chromium
```

## 사용 방법

### 시나리오 1: 계정 생성 및 WID 추출
```bash
python create_account_and_extract_wid.py
```
- Weverse에 새 계정을 생성합니다
- 이메일, 비밀번호, WID를 반환합니다
- **주의**: 인증코드는 수동으로 입력해야 합니다

### 시나리오 2: 커뮤니티 가입 및 포스트 CRUD
```bash
python community_post_crud.py
```
- 시나리오1에서 받은 계정 정보를 프롬프트로 입력받습니다
- 랜덤 커뮤니티를 선택하여 가입합니다
- 프로필 피드에 포스트를 생성합니다 (텍스트 + 이미지)
- 포스트를 수정합니다 (텍스트 수정, 이미지 삭제, 비디오 업로드)
- 포스트를 삭제합니다
- "아직 작성한 포스트가 없습니다." 메시지를 확인합니다


## 제약사항 및 설계 결정

### UI 기반 계정 생성에 대한 설명

**원칙적으로는:**
- 테스트 자동화에서 계정 생성은 보통 테스트 전용 API 등을 사용하는 것이 이상적입니다.
- UI를 통한 계정 생성은 느리고, 깨지기 쉽고, 장애가 있으면 테스트 전체가 멈추기 때문에 "대안"에 가깝습니다.

**하지만 과제 환경에서는:**
- Weverse의 가입 API 문서나 테스트용 백도어에 대한 정보를 알 수 없었습니다.
- 따라서 실제 사용자가 하는 행동 그대로 브라우저를 조작하는 UI 기반 자동화를 선택했습니다.


### 반자동 단계

1. **이메일 인증코드 입력**: 이메일에서 받은 인증코드를 수동으로 입력해야 합니다.
   - 완전 자동화를 위해서는 이메일 API 연동이나 테스트용 이메일 서비스가 필요합니다.

2. **WID 추출**: 현재는 쿠키나 페이지 소스에서 정규식으로 추출을 시도하지만, 100% 신뢰할 수는 없습니다.
   - 향후 개선: 네트워크 로그를 활용하여 API 응답에서 WID를 추출하는 방식으로 개선 가능합니다.


## 파일 구조

```
.
├── create_account_and_extract_wid.py  # 시나리오 1: 계정 생성 및 WID 추출
├── community_post_crud.py             # 시나리오 2: 커뮤니티 가입 및 포스트 CRUD
├── utils/
│   └── email_verification.py         # 이메일 인증코드 유틸리티
├── requirements.txt                   # 필요한 패키지 목록
└── README.md                          # 이 파일
```
