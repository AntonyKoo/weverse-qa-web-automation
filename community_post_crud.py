"""
시나리오 2: 커뮤니티 가입, 포스트 생성, 수정, 삭제
시나리오1에서 생성한 계정으로 로그인 후,
랜덤 커뮤니티를 선택하여 가입하고 포스트를 생성, 수정, 삭제합니다.
"""
import time
from playwright.sync_api import sync_playwright
from pathlib import Path
from utils.email_verification import get_verification_code_manual

# 포스트에 입력할 텍스트 (아티스트 이름이 동적으로 추가됨)
POST_TEXT_TEMPLATE = "{} 항상 응원합니다."

# 업로드할 이미지 파일 경로 (프로젝트 루트 기준 상대 경로)
IMAGE_PATH = "./test_data/기죽지마.jpeg"

# 업로드할 비디오 파일 경로 (프로젝트 루트 기준 상대 경로)
VIDEO_PATH = "./test_data/테스트용비디오.mov"

# 확인할 메시지 텍스트 (삭제 후)
EMPTY_MESSAGE = "아직 작성한 포스트가 없습니다."

# 브라우저를 보이게 할지 여부
HEADLESS = False

# 대기 시간 (초)
WAIT_TIME = 2


def login(page, email, password):
    """로그인 함수"""
    print("[로그인] 로그인 페이지로 이동 중...")
    page.goto("https://weverse.io/", wait_until="domcontentloaded")
    time.sleep(WAIT_TIME + 2)
    
    # 배너 확인 및 처리
    print("[로그인] 배너 확인 중...")
    try:
        banner_content = page.locator("div.image-modal-_-content")
        if banner_content.is_visible(timeout=5000):
            print("  배너가 발견되었습니다. 닫는 중...")
            banner_content.scroll_into_view_if_needed()
            time.sleep(1)
            
            # 배너 닫기 버튼 찾기 (XPath 우선)
            close_button = None
            try:
                close_button = page.locator("//*[@id='operational-popup']/div/div/div[2]/button[1]")
                if close_button.is_visible(timeout=3000):
                    close_button.click()
                    time.sleep(1)
                    print("  ✓ 배너 닫기 완료")
                else:
                    close_button = None
            except:
                close_button = None
            
            # 대체 방법들
            if not close_button:
                try:
                    close_button = page.get_by_text("오늘 하루 보지 않기", exact=True)
                    if close_button.is_visible(timeout=2000):
                        close_button.click()
                        time.sleep(1)
                        print("  ✓ 배너 닫기 완료")
                except:
                    pass
    except:
        pass
    
    # 메인 페이지 로그인 버튼 클릭
    print("[로그인] 로그인 버튼 클릭 중...")
    # XPath: //*[@id="root"]/div[2]/div[1]/div/div/div/div/div[1]/div[1]/button
    login_button = page.locator("//*[@id='root']/div[2]/div[1]/div/div/div/div/div[1]/div[1]/button")
    login_button.click(timeout=5000)
    time.sleep(WAIT_TIME)
    
    # 이메일로 로그인 버튼 클릭
    print("[로그인] 이메일로 로그인 버튼 클릭 중...")
    # XPath: //*[@id="__next"]/div[1]/div[1]/div/div/div[2]/div/div/div/ul/li[1]/button
    email_login_button = page.locator("//*[@id='__next']/div[1]/div[1]/div/div/div[2]/div/div/div/ul/li[1]/button")
    email_login_button.click(timeout=5000)
    time.sleep(WAIT_TIME + 1)
    
    # 이메일 입력창 찾기 (동적 ID 사용)
    print(f"[로그인] 이메일 입력 중: {email}")
    email_input = None
    dynamic_ids = [':r4:', ':r5:', ':r6:', ':r7:', ':r8:']
    for dynamic_id in dynamic_ids:
        try:
            test_input = page.locator(f"//*[@id='{dynamic_id}']")
            if test_input.is_visible(timeout=2000):
                input_type = test_input.get_attribute("type")
                placeholder = test_input.get_attribute("placeholder") or ""
                if input_type == "email" or "이메일" in placeholder or "email" in placeholder.lower():
                    email_input = test_input
                    print(f"  ✓ 동적 ID {dynamic_id}로 이메일 입력창을 찾았습니다.")
                    break
        except:
            continue
    
    if not email_input:
        raise Exception("이메일 입력창을 찾을 수 없습니다.")
    
    email_input.fill(email)
    time.sleep(1)
    
    # 비밀번호 입력창 찾기 (동적 ID 사용)
    print("[로그인] 비밀번호 입력 중...")
    password_input = None
    dynamic_ids = [':r4:', ':r5:', ':r6:', ':r7:', ':r8:']
    for dynamic_id in dynamic_ids:
        try:
            test_input = page.locator(f"//*[@id='{dynamic_id}']")
            if test_input.is_visible(timeout=2000):
                input_type = test_input.get_attribute("type")
                placeholder = test_input.get_attribute("placeholder") or ""
                if input_type == "password" or "비밀번호" in placeholder or "password" in placeholder.lower():
                    password_input = test_input
                    print(f"  ✓ 동적 ID {dynamic_id}로 비밀번호 입력창을 찾았습니다.")
                    break
        except:
            continue
    
    if not password_input:
        raise Exception("비밀번호 입력창을 찾을 수 없습니다.")
    
    password_input.fill(password)
    time.sleep(1)
    
    # 로그인 버튼 클릭
    print("[로그인] 로그인 버튼 클릭 중...")
    # XPath: //*[@id="__next"]/div[1]/div[1]/div/div/div[2]/div/div/form/button[2]
    login_submit = page.locator("//*[@id='__next']/div[1]/div[1]/div/div/div[2]/div/div/form/button[2]")
    login_submit.click(timeout=5000)
    time.sleep(WAIT_TIME * 2)
    
    # 인증코드 필요 여부 확인
    # XPath: //*[@id="__next"]/div[1]/div[1]/div/div/div[2]/div/div/form/div[4]/div[1]/label 위치에서 "인증코드" 텍스트 확인
    print("[로그인] 인증코드 필요 여부 확인 중...")
    needs_verification = False
    
    try:
        verification_label = page.locator("//*[@id='__next']/div[1]/div[1]/div/div/div[2]/div/div/form/div[4]/div[1]/label")
        if verification_label.is_visible(timeout=3000):
            label_text = verification_label.inner_text()
            if "인증코드" in label_text:
                needs_verification = True
                print("  ✓ 인증코드 입력이 필요합니다.")
    except:
        pass
    
    # 인증코드 처리 (필요한 경우만)
    if needs_verification:
        print("[로그인] 인증코드 입력 처리 시작...")
        
        # 인증코드 입력창 찾기 (동적 ID 사용)
        code_input = None
        dynamic_ids = [':r4:', ':r5:', ':r6:', ':r7:', ':r8:', ':r9:']
        for dynamic_id in dynamic_ids:
            try:
                test_input = page.locator(f"//*[@id='{dynamic_id}']")
                if test_input.is_visible(timeout=2000):
                    input_type = test_input.get_attribute("type")
                    placeholder = test_input.get_attribute("placeholder") or ""
                    if (input_type == "text" and 
                        ("인증코드" in placeholder or "코드" in placeholder or "code" in placeholder.lower())):
                        code_input = test_input
                        print(f"  ✓ 동적 ID {dynamic_id}로 인증코드 입력창을 찾았습니다.")
                        break
            except:
                continue
        
        if not code_input:
            raise Exception("인증코드 입력창을 찾을 수 없습니다.")
        
        # 프롬프트로 인증코드 입력받기
        verification_code = get_verification_code_manual(timeout=120)
        
        if not verification_code:
            raise Exception("인증코드 입력이 취소되었거나 타임아웃되었습니다.")
        
        # 인증코드 입력
        print(f"[로그인] 인증코드 입력 중: {verification_code}")
        code_input.fill(verification_code)
        time.sleep(1)
        
        # 인증하기 버튼 클릭
        # XPath: //*[@id="__next"]/div[1]/div[1]/div/div/div[2]/div/div/form/button[2]
        print("[로그인] 인증하기 버튼 클릭 중...")
        verify_button = page.locator("//*[@id='__next']/div[1]/div[1]/div/div/div[2]/div/div/form/button[2]")
        verify_button.click(timeout=5000)
        time.sleep(WAIT_TIME)
        print("✓ 인증코드 확인 완료\n")
        
        # 최종 확인 버튼 클릭 (인증 완료 후)
        print("[로그인] 최종 확인 버튼 클릭 중...")
        # XPath: //*[@id="wev-common-dialog"]/div/div/div[2]/div/div/button
        try:
            final_confirm_button = page.locator("//*[@id='wev-common-dialog']/div/div/div[2]/div/div/button")
            if final_confirm_button.is_visible(timeout=5000):
                final_confirm_button.click(timeout=5000)
                time.sleep(WAIT_TIME)
                print("✓ 최종 확인 완료\n")
            else:
                print("  최종 확인 버튼이 없습니다. (이미 처리되었을 수 있음)\n")
        except Exception as e:
            print(f"  최종 확인 버튼 클릭 실패: {e}\n")
    else:
        print("✓ 인증코드 없이 로그인 완료\n")


def join_random_community(page):
    """첫 번째 커뮤니티 선택 및 가입"""
    print("[커뮤니티 가입] 커뮤니티 찾기 시작...")
    
    # 커뮤니티 찾기 버튼 클릭
    # XPath: //*[@id="root"]/div[2]/div[1]/div/div/div[1]/div/div[2]/div[1]/ul/li[1]/button
    print("[커뮤니티 가입] 커뮤니티 찾기 버튼 클릭 중...")
    find_community_button = page.locator("//*[@id='root']/div[2]/div[1]/div/div/div[1]/div/div[2]/div[1]/ul/li[1]/button")
    find_community_button.click(timeout=5000)
    time.sleep(WAIT_TIME * 2)
    
    # 커뮤니티 목록이 나타날 때까지 대기
    print("[커뮤니티 가입] 커뮤니티 목록 로딩 대기 중...")
    # XPath: //*[@id="root"]/div[2]/div[2]/div/div/div[2]/div/ul (커뮤니티 목록 컨테이너)
    community_list = page.locator("//*[@id='root']/div[2]/div[2]/div/div/div[2]/div/ul")
    if not community_list.is_visible(timeout=5000):
        raise Exception("커뮤니티 목록을 찾을 수 없습니다.")
    print("✓ 커뮤니티 목록이 로드되었습니다.\n")
    
    # 첫 번째 커뮤니티 링크 클릭 (커뮤니티 페이지로 이동)
    # XPath: //*[@id="root"]/div[2]/div[2]/div/div/div[2]/div/ul/li[1]/a
    print("[커뮤니티 가입] 첫 번째 커뮤니티로 이동 중...")
    first_community_link = page.locator("//*[@id='root']/div[2]/div[2]/div/div/div[2]/div/ul/li[1]/a")
    
    if not first_community_link.is_visible(timeout=5000):
        raise Exception("첫 번째 커뮤니티 링크를 찾을 수 없습니다.")
    
    # 커뮤니티 이름 추출 시도 (선택적)
    try:
        community_name_element = page.locator("//*[@id='root']/div[2]/div[2]/div/div/div[2]/div/ul/li[1]")
        community_name = community_name_element.inner_text().strip()[:50] if community_name_element.inner_text() else "첫 번째 커뮤니티"
        print(f"  선택된 커뮤니티: {community_name}")
    except:
        print("  첫 번째 커뮤니티 선택")
    
    first_community_link.click(timeout=5000)
    time.sleep(WAIT_TIME * 2)  # 커뮤니티 페이지로 이동 대기
    
    # 아티스트 이름 추출 (커뮤니티 페이지로 이동한 후)
    print("[커뮤니티 가입] 아티스트 이름 추출 중...")
    artist_name = None
    try:
        # XPath: //*[@id="iwma"]/div[1]
        artist_element = page.locator("//*[@id='iwma']/div[1]")
        if artist_element.is_visible(timeout=5000):
            artist_name = artist_element.inner_text().strip()
            print(f"  ✓ 아티스트 이름 추출 완료: {artist_name}")
        else:
            print("  ⚠️  아티스트 이름을 찾을 수 없습니다.")
    except Exception as e:
        print(f"  ⚠️  아티스트 이름 추출 실패: {e}")
    
    # 가입하기 버튼 클릭
    # XPath: //*[@id="iwma"]/div[2]/button
    print("[커뮤니티 가입] 가입하기 버튼 클릭 중...")
    join_button = page.locator("//*[@id='iwma']/div[2]/button")
    
    if not join_button.is_visible(timeout=5000):
        print("⚠️  가입 버튼을 찾을 수 없습니다. 이미 가입된 커뮤니티일 수 있습니다.\n")
        return artist_name
    
    join_button.click(timeout=5000)
    time.sleep(WAIT_TIME)
    
    # 가입하기 확인 버튼 클릭
    print("[커뮤니티 가입] 가입하기 확인 버튼 클릭 중...")
    # XPath: //*[@id="community-join-required-modal"]/div/div/div[3]/div/div/button
    confirm_button = page.locator("//*[@id='community-join-required-modal']/div/div/div[3]/div/div/button")
    if confirm_button.is_visible(timeout=5000):
        confirm_button.click()
        time.sleep(WAIT_TIME)
        print("✓ 커뮤니티 가입 완료\n")
    else:
        print("✓ 가입 완료 (확인 버튼 없음)\n")
    
    return artist_name


def go_to_profile_feed(page):
    """내 프로필 피드 페이지로 이동"""
    print("[프로필 이동] 내 프로필 피드로 이동 중...")
    
    # 내 프로필 피드로 이동 버튼 클릭
    # XPath: //*[@id="root"]/div[1]/div/div/div[2]/div[1]/a
    profile_feed_button = page.locator("//*[@id='root']/div[1]/div/div/div[2]/div[1]/a")
    profile_feed_button.click(timeout=5000)
    time.sleep(WAIT_TIME * 2)
    
    print("✓ 프로필 피드 페이지 이동 완료\n")


def create_post(page, text, image_path):
    """포스트 생성 (텍스트 + 이미지)"""
    print("[포스트 생성] 포스트 작성 시작...")
    
    # 포스팅 에디터 열기 버튼 클릭
    # XPath: //*[@id="root"]/div[3]/div/main/div/div/div[2]/div[2]/div[1]/div[1]/div[2]
    print("[포스트 생성] 포스팅 에디터 열기 중...")
    editor_open_button = page.locator("//*[@id='root']/div[3]/div/main/div/div/div[2]/div[2]/div[1]/div[1]/div[2]")
    editor_open_button.click(timeout=5000)
    time.sleep(WAIT_TIME)
    
    # 에디터 입력창 클릭 및 텍스트 입력
    print(f"[포스트 생성] 텍스트 입력 중: {text}")
    # XPath: //*[@id="wev-editor"]
    editor_input = page.locator("//*[@id='wev-editor']")
    editor_input.click(timeout=5000)
    time.sleep(0.5)
    editor_input.fill(text)
    time.sleep(1)
    print("✓ 텍스트 입력 완료\n")
    
    # 이미지 업로드
    if image_path and Path(image_path).exists():
        print(f"[포스트 생성] 이미지 업로드 중: {image_path}")
        
        # 에디터가 완전히 로드될 때까지 대기
        time.sleep(WAIT_TIME)
        
        # 이미지 피커 input ID로 파일 입력창 찾기
        file_input = None
        try:
            file_input = page.locator("//*[@id='weuii']")
            if file_input.count() > 0:
                print("  ✓ 이미지 피커 input ID(weuii)로 파일 입력창을 찾았습니다.")
            else:
                file_input = None
        except Exception as e:
            file_input = None
        
        if file_input:
            try:
                file_input.set_input_files(image_path)
                time.sleep(WAIT_TIME * 2)  # 파일 설정 후 대기
                print("  ✓ 파일이 설정되었습니다.")
                
                # 이미지 업로드 후 확인 버튼 클릭
                # XPath: //*[@id="post_editor_media_upload"]/div/div/div/div/div[2]/button[2]
                print("[포스트 생성] 이미지 업로드 확인 버튼 클릭 중...")
                try:
                    confirm_button = page.locator("//*[@id='post_editor_media_upload']/div/div/div/div/div[2]/button[2]")
                    if confirm_button.is_visible(timeout=5000):
                        confirm_button.click(timeout=5000)
                        time.sleep(WAIT_TIME * 2)  # 확인 버튼 클릭 후 대기
                        print("✓ 이미지 업로드 확인 완료\n")
                    else:
                        print("⚠️  확인 버튼을 찾을 수 없습니다. 이미지가 자동으로 업로드되었을 수 있습니다.\n")
                except Exception as e:
                    print(f"⚠️  확인 버튼 클릭 실패: {e}\n")
                    print("⚠️  이미지가 자동으로 업로드되었을 수 있습니다.\n")
                
            except Exception as e:
                print(f"⚠️  파일 설정 실패: {e}\n")
        else:
            print("⚠️  이미지 파일 입력창을 찾을 수 없습니다.\n")
    else:
        print("⚠️  이미지 파일을 찾을 수 없습니다. 텍스트만 업로드합니다.\n")
        print(f"  이미지 경로: {image_path}\n")
    
    # 포스트 등록 버튼 클릭
    print("[포스트 생성] 포스트 등록 중...")
    time.sleep(WAIT_TIME)
    
    # post_editor 내부의 활성화된 등록 버튼 찾기
    submit_button = None
    try:
        buttons = page.locator("//*[@id='post_editor']//button").all()
        for btn in buttons:
            try:
                if btn.is_visible(timeout=1000) and not btn.is_disabled():
                    btn_text = btn.inner_text().strip()
                    if btn_text in ["등록", "Post", "게시", "공개", "Publish"]:
                        submit_button = btn
                        print(f"  ✓ post_editor 내부에서 활성화된 버튼을 찾았습니다: '{btn_text}'")
                        break
            except:
                continue
    except:
        pass
    
    if submit_button:
        try:
            submit_button.scroll_into_view_if_needed()
            time.sleep(0.5)
            submit_button.click(timeout=5000)
            time.sleep(WAIT_TIME * 2)
            print("✓ 포스트 등록 완료\n")
        except Exception as e:
            print(f"⚠️  등록 버튼 클릭 실패: {e}\n")
    else:
        print("⚠️  등록 버튼을 찾을 수 없습니다.\n")


def edit_post(page, video_path):
    """포스트 수정 (텍스트 수정, 이미지 삭제, 비디오 업로드)"""
    print("\n" + "=" * 60)
    print("[포스트 수정] 포스트 수정 시작...")
    print("=" * 60 + "\n")
    
    # 포스트 등록 후 페이지가 로드될 때까지 대기
    time.sleep(WAIT_TIME * 2)
    
    # 더보기 버튼 클릭 (첫 번째 포스트의 더보기 버튼)
    # XPath: //*[@id="root"]/div[3]/div/main/div/div/div[2]/div[2]/div[3]/ul/li/div/div/div[1]/div[2]/div/button/span
    print("[포스트 수정] 더보기 버튼 클릭 중...")
    try:
        # 첫 번째 포스트의 더보기 버튼 찾기 (span 요소 포함)
        more_button = page.locator("//*[@id='root']/div[3]/div/main/div/div/div[2]/div[2]/div[3]/ul/li/div/div/div[1]/div[2]/div/button/span")
        if more_button.is_visible(timeout=5000):
            more_button.click(timeout=5000)
            time.sleep(WAIT_TIME)
            print("✓ 더보기 버튼 클릭 완료\n")
        else:
            raise Exception("더보기 버튼을 찾을 수 없습니다.")
    except Exception as e:
        print(f"⚠️  더보기 버튼 클릭 실패: {e}\n")
        raise
    
    # 수정하기 버튼 클릭
    # XPath: //*[@id="root"]/div[3]/div/main/div/div/div[2]/div[2]/div[3]/ul/li/div/div/div[1]/div[2]/div/div/div/button[1]
    print("[포스트 수정] 수정하기 버튼 클릭 중...")
    try:
        edit_button = page.locator("//*[@id='root']/div[3]/div/main/div/div/div[2]/div[2]/div[3]/ul/li/div/div/div[1]/div[2]/div/div/div/button[1]")
        if edit_button.is_visible(timeout=5000):
            edit_button.click(timeout=5000)
            time.sleep(WAIT_TIME * 2)
            print("✓ 수정하기 버튼 클릭 완료\n")
        else:
            raise Exception("수정하기 버튼을 찾을 수 없습니다.")
    except Exception as e:
        print(f"⚠️  수정하기 버튼 클릭 실패: {e}\n")
        raise
    
    # 디지털 멤버시 구독 안내 닫기 버튼 클릭 (있는 경우)
    # XPath: //*[@id="post_editor"]/div/div/div[3]/div[1]/button[2]/span/svg
    print("[포스트 수정] 디지털 멤버시 구독 안내 닫기 버튼 확인 중...")
    try:
        close_button = page.locator("//*[@id='post_editor']/div/div/div[3]/div[1]/button[2]/span/svg")
        if close_button.is_visible(timeout=3000):
            close_button_parent = page.locator("//*[@id='post_editor']/div/div/div[3]/div[1]/button[2]")
            close_button_parent.click(timeout=5000)
            time.sleep(WAIT_TIME)
            print("✓ 디지털 멤버시 구독 안내 닫기 완료\n")
        else:
            print("  디지털 멤버시 구독 안내가 없습니다. (정상)\n")
    except Exception as e:
        print(f"  디지털 멤버시 구독 안내 닫기 실패 (무시): {e}\n")
    
    # 이미지 삭제
    print("[포스트 수정] 이미지 삭제 중...")
    try:
        all_buttons = page.locator("//*[@id='post_editor']//div/div/button[2]").all()
        for btn in all_buttons:
            try:
                if btn.is_visible(timeout=2000):
                    btn.click(timeout=5000)
                    time.sleep(WAIT_TIME)
                    print("✓ 이미지 삭제 완료\n")
                    break
            except:
                continue
        else:
            print("⚠️  이미지 삭제 버튼을 찾을 수 없습니다. 이미지가 없을 수 있습니다.\n")
    except Exception as e:
        print(f"⚠️  이미지 삭제 실패: {e}\n")
    
    # 이미지 삭제 후 텍스트 수정
    print("[포스트 수정] 텍스트 수정 중: '응원합니다.' 제거하고 '사랑합니다!!' 추가")
    try:
        text_area = page.locator("//*[@id='wev-editor']")
        if text_area.is_visible(timeout=5000):
            # 에디터 클릭하여 커서 활성화 (텍스트 수정을 위해 포커스 필요)
            print("[포스트 수정] 에디터 클릭하여 커서 활성화 중...")
            text_area.click(timeout=5000)
            time.sleep(0.5)  # 첫 번째 클릭 후 대기
            
            # 추가 클릭으로 커서 확실히 활성화
            text_area.click(timeout=5000)
            time.sleep(0.5)
            
            # JavaScript로 포커스 강제 설정
            page.evaluate("""
                () => {
                    const editor = document.getElementById('wev-editor');
                    if (editor) {
                        editor.focus();
                        // 커서를 끝으로 이동
                        if (editor.setSelectionRange) {
                            const length = editor.value ? editor.value.length : 0;
                            editor.setSelectionRange(length, length);
                        } else if (editor.createTextRange) {
                            const range = editor.createTextRange();
                            range.collapse(false);
                            range.select();
                        }
                    }
                }
            """)
            time.sleep(0.5)  # 포커스가 적용될 때까지 대기
            print("✓ 에디터 클릭 및 커서 활성화 완료\n")
            
            # 기존 텍스트 가져오기
            current_text = ""
            try:
                current_text = text_area.inner_text()
            except:
                try:
                    current_text = page.evaluate("""
                        () => {
                            const editor = document.getElementById('wev-editor');
                            if (editor) {
                                return editor.innerText || editor.textContent || editor.value || '';
                            }
                            return '';
                        }
                    """)
                except:
                    pass
            
            print(f"  기존 텍스트: {current_text}")
            
            # "응원합니다." 제거하고 "사랑합니다!!" 추가
            new_text = current_text.replace("응원합니다.", "사랑합니다!!")
            # 만약 "응원합니다."가 없었다면 끝에 추가
            if "응원합니다." not in current_text:
                new_text = current_text + " 사랑합니다!!"
            
            print(f"  수정할 텍스트: {new_text}")
            
            # JavaScript로 텍스트 수정
            try:
                page.evaluate("""
                    (text) => {
                        const editor = document.getElementById('wev-editor');
                        if (editor) {
                            if (editor.setSelectionRange) {
                                editor.setSelectionRange(0, editor.value ? editor.value.length : 0);
                            }
                            if (editor.contentEditable === 'true' || editor.isContentEditable) {
                                editor.textContent = text;
                                editor.innerText = text;
                            } else {
                                editor.value = text;
                            }
                            editor.dispatchEvent(new Event('input', { bubbles: true }));
                            editor.dispatchEvent(new Event('change', { bubbles: true }));
                            editor.dispatchEvent(new KeyboardEvent('keyup', { bubbles: true }));
                        }
                    }
                """, new_text)
                time.sleep(1)
                print("  ✓ JavaScript로 텍스트 수정 완료")
            except Exception as e:
                print(f"  ⚠️  텍스트 수정 실패: {e}")
            
            # 텍스트 수정 검증
            print("[포스트 수정] 텍스트 수정 검증 중...")
            time.sleep(1)
            
            verified_text = ""
            try:
                verified_text = text_area.inner_text()
            except:
                try:
                    verified_text = page.evaluate("""
                        () => {
                            const editor = document.getElementById('wev-editor');
                            if (editor) {
                                return editor.innerText || editor.textContent || editor.value || '';
                            }
                            return '';
                        }
                    """)
                except:
                    pass
            
            print(f"  검증 시 읽은 텍스트: {verified_text}")
            
            # 검증: "사랑합니다!!"가 포함되어 있고 "응원합니다."가 제거되었는지 확인
            validation_passed = True
            validation_errors = []
            
            if "사랑합니다!!" not in verified_text:
                validation_passed = False
                validation_errors.append("'사랑합니다!!'가 텍스트에 없습니다.")
            
            if "응원합니다." in verified_text:
                validation_passed = False
                validation_errors.append("'응원합니다.'가 아직 텍스트에 남아있습니다.")
            
            if validation_passed:
                print(f"  ✓ 텍스트 수정 검증 성공")
                print(f"  검증된 텍스트: {verified_text}")
                print("✓ 텍스트 수정 완료\n")
            else:
                print(f"  ⚠️  텍스트 수정 검증 실패:")
                for error in validation_errors:
                    print(f"    - {error}")
                print(f"  검증된 텍스트: {verified_text}")
                print("⚠️  텍스트가 올바르게 수정되지 않았을 수 있습니다.\n")
        else:
            print("⚠️  텍스트 입력창을 찾을 수 없습니다.\n")
    except Exception as e:
        print(f"⚠️  텍스트 수정 실패: {e}\n")
        import traceback
        traceback.print_exc()
    
    # 텍스트 수정 후 비디오 업로드
    if video_path and Path(video_path).exists():
        print(f"[포스트 수정] 비디오 업로드 중: {video_path}")
        
        # 텍스트 수정 후 비디오 피커가 나타날 때까지 대기
        time.sleep(WAIT_TIME * 2)
        time.sleep(WAIT_TIME)
        
        # 비디오 피커 input ID로 파일 입력창 찾기
        file_input = None
        try:
            file_input = page.locator("//*[@id='weuvi']")
            if file_input.count() > 0:
                print("  ✓ 비디오 피커 input ID(weuvi)로 파일 입력창을 찾았습니다.")
            else:
                file_input = None
        except Exception as e:
            file_input = None
        
        if file_input:
            try:
                file_input.set_input_files(video_path)
                time.sleep(8)  # 비디오 업로드는 로딩이 걸려 8초 대기
                print("  ✓ 비디오 파일이 설정되었습니다.")
                
                # 비디오 업로드 후 확인 버튼 클릭
                # XPath: //*[@id="post_editor_media_upload"]/div/div/div/div/div[2]/button[2]
                print("[포스트 수정] 비디오 업로드 확인 버튼 클릭 중...")
                try:
                    confirm_button = page.locator("//*[@id='post_editor_media_upload']/div/div/div/div/div[2]/button[2]")
                    if confirm_button.is_visible(timeout=5000):
                        confirm_button.click(timeout=5000)
                        time.sleep(WAIT_TIME * 2)
                        print("✓ 비디오 업로드 확인 완료\n")
                    else:
                        print("⚠️  확인 버튼을 찾을 수 없습니다. 비디오가 자동으로 업로드되었을 수 있습니다.\n")
                except Exception as e:
                    print(f"⚠️  확인 버튼 클릭 실패: {e}\n")
                    print("⚠️  비디오가 자동으로 업로드되었을 수 있습니다.\n")
                
            except Exception as e:
                print(f"⚠️  파일 설정 실패: {e}\n")
        else:
            print("⚠️  비디오 파일 입력창을 찾을 수 없습니다.\n")
    else:
        print("⚠️  비디오 파일을 찾을 수 없습니다. 비디오 없이 수정합니다.\n")
        print(f"  비디오 경로: {video_path}\n")
    
    # 비디오 업로드 후 배너 닫기
    print("[포스트 수정] 비디오 업로드 후 배너 닫기 중...")
    try:
        # XPath: //*[@id="post_editor"]/div/div/div[3]/div[1]/button[2]
        banner_close_button = page.locator("//*[@id='post_editor']/div/div/div[3]/div[1]/button[2]")
        if banner_close_button.is_visible(timeout=5000):
            banner_close_button.click(timeout=5000)
            time.sleep(WAIT_TIME)
            print("✓ 배너 닫기 완료\n")
        else:
            print("  배너가 없습니다. (정상)\n")
    except Exception as e:
        print(f"  배너 닫기 실패 (무시): {e}\n")
    
    # 수정 완료 버튼 클릭
    print("[포스트 수정] 수정 완료 중...")
    time.sleep(WAIT_TIME)
    
    submit_button = None
    try:
        submit_button = page.locator("//*[@id='post_editor']/div/div/div[3]/div[2]/button[2]")
        if submit_button.is_visible(timeout=2000):
            print("  ✓ 제공된 XPath로 등록 버튼을 찾았습니다.")
        else:
            submit_button = None
    except:
        submit_button = None
    
    if submit_button:
        try:
            submit_button.scroll_into_view_if_needed()
            time.sleep(0.5)
            submit_button.click(timeout=5000)
            time.sleep(WAIT_TIME * 2)
            print("✓ 포스트 수정 완료\n")
        except Exception as e:
            print(f"⚠️  수정 완료 버튼 클릭 실패: {e}\n")
    else:
        print("⚠️  수정 완료 버튼을 찾을 수 없습니다.\n")


def delete_post(page):
    """포스트 삭제"""
    print("\n" + "=" * 60)
    print("[포스트 삭제] 포스트 삭제 시작...")
    print("=" * 60 + "\n")
    
    # 포스트 수정 후 페이지가 로드될 때까지 대기
    time.sleep(WAIT_TIME * 2)
    
    # 더보기 버튼 클릭 (첫 번째 포스트의 더보기 버튼)
    # XPath: //*[@id="root"]/div[3]/div/main/div/div/div[2]/div[2]/div[3]/ul/li/div/div/div[1]/div[2]/div/button/span
    print("[포스트 삭제] 더보기 버튼 클릭 중...")
    try:
        # 첫 번째 포스트의 더보기 버튼 찾기 (span 요소 포함)
        more_button = page.locator("//*[@id='root']/div[3]/div/main/div/div/div[2]/div[2]/div[3]/ul/li/div/div/div[1]/div[2]/div/button/span")
        if more_button.is_visible(timeout=5000):
            more_button.click(timeout=5000)
            time.sleep(WAIT_TIME)
            print("✓ 더보기 버튼 클릭 완료\n")
        else:
            print("⚠️  더보기 버튼을 찾을 수 없습니다. 포스트가 없을 수 있습니다.\n")
            return False
    except Exception as e:
        print(f"⚠️  더보기 버튼 클릭 실패: {e}\n")
        return False
    
    # 삭제하기 버튼 클릭
    # XPath: //*[@id="root"]/div[3]/div/main/div/div/div[2]/div[2]/div[3]/ul/li/div/div/div[1]/div[2]/div/div/div/button[2]
    print("[포스트 삭제] 삭제하기 버튼 클릭 중...")
    try:
        delete_button = page.locator("//*[@id='root']/div[3]/div/main/div/div/div[2]/div[2]/div[3]/ul/li/div/div/div[1]/div[2]/div/div/div/button[2]")
        if delete_button.is_visible(timeout=5000):
            delete_button.click(timeout=5000)
            time.sleep(WAIT_TIME)
            print("✓ 삭제하기 버튼 클릭 완료\n")
        else:
            print("⚠️  삭제하기 버튼을 찾을 수 없습니다.\n")
            return False
    except Exception as e:
        print(f"⚠️  삭제하기 버튼 클릭 실패: {e}\n")
        return False
    
    # 삭제 확인 버튼 클릭
    # XPath: //*[@id="post_delete_modal"]/div/div/div[2]/div/div/button[2]
    print("[포스트 삭제] 삭제 확인 버튼 클릭 중...")
    try:
        confirm_button = page.locator("//*[@id='post_delete_modal']/div/div/div[2]/div/div/button[2]")
        if confirm_button.is_visible(timeout=5000):
            confirm_button.click(timeout=5000)
            time.sleep(WAIT_TIME * 2)
            print("✓ 삭제 확인 완료\n")
        else:
            # Fallback: 일반적인 확인 버튼 찾기
            try:
                confirm_button = page.locator("text=확인").or_(page.locator("text=Confirm")).or_(page.locator("text=삭제")).first()
                if confirm_button.is_visible(timeout=3000):
                    confirm_button.click(timeout=5000)
                    time.sleep(WAIT_TIME * 2)
                    print("✓ 삭제 확인 완료 (fallback)\n")
                else:
                    print("⚠️  삭제 확인 버튼을 찾을 수 없습니다.\n")
            except:
                print("⚠️  삭제 확인 버튼을 찾을 수 없습니다.\n")
    except Exception as e:
        print(f"⚠️  삭제 확인 버튼 클릭 실패: {e}\n")
        # 확인 버튼이 없어도 삭제가 완료되었을 수 있음
    
    print("✓ 포스트 삭제 완료\n")
    return True


def check_empty_message(page, expected_message):
    """빈 포스트 메시지 확인"""
    print(f"[확인] '{expected_message}' 메시지 확인 중...")
    
    time.sleep(WAIT_TIME * 2)
    
    # 지정된 컨테이너 내의 <p> 태그에서 메시지 찾기
    # XPath: //*[@id="root"]/div[3]/div/main/div/div/div[2]/div[2]/div[3]
    try:
        # 컨테이너 찾기
        container = page.locator("//*[@id='root']/div[3]/div/main/div/div/div[2]/div[2]/div[3]")
        if container.is_visible(timeout=5000):
            # 컨테이너 내의 <p> 태그 찾기
            p_tags = container.locator("p").all()
            
            if len(p_tags) > 0:
                # 모든 <p> 태그의 텍스트 확인
                for i, p_tag in enumerate(p_tags):
                    try:
                        p_text = p_tag.inner_text().strip()
                        print(f"  <p> 태그 {i+1} 텍스트: '{p_text}'")
                        if expected_message in p_text or p_text == expected_message:
                            print(f"✓ 메시지 확인 완료: '{expected_message}' (<p> 태그에서 발견)\n")
                            return True
                    except Exception as e:
                        print(f"  <p> 태그 {i+1} 읽기 실패: {e}")
                        continue
                
                # 정확히 일치하지 않으면 부분 일치 확인
                container_text = container.inner_text()
                if expected_message in container_text:
                    print(f"✓ 메시지 확인 완료: '{expected_message}' (컨테이너 내용에서 발견)\n")
                    return True
            else:
                print("⚠️  컨테이너 내에 <p> 태그를 찾을 수 없습니다.\n")
                # <p> 태그가 없어도 컨테이너 텍스트 확인
                container_text = container.inner_text()
                if expected_message in container_text:
                    print(f"✓ 메시지 확인 완료: '{expected_message}' (컨테이너 내용에서 발견)\n")
                    return True
        else:
            print("⚠️  지정된 컨테이너를 찾을 수 없습니다.\n")
        
        # 범위 내에서 찾지 못한 경우 전체 페이지에서 찾기 (fallback)
        message_element = page.locator(f"text={expected_message}").first()
        if message_element.is_visible(timeout=3000):
            print(f"✓ 메시지 확인 완료: '{expected_message}' (전체 페이지에서 발견)\n")
            return True
        else:
            print(f"⚠️  메시지를 찾을 수 없습니다: '{expected_message}'\n")
            return False
    except Exception as e:
        print(f"⚠️  메시지 확인 실패: {e}\n")
        import traceback
        traceback.print_exc()
        return False


def main():
    """메인 실행 함수"""
    print("\n" + "=" * 60)
    print("[시나리오 2] 커뮤니티 가입, 포스트 생성, 수정, 삭제")
    print("=" * 60 + "\n")
    
    # 계정 정보 입력받기
    print("시나리오 1에서 생성한 계정 정보를 입력해주세요.")
    email = input("이메일: ").strip()
    password = input("비밀번호: ").strip()
    print()
    
    if not email or not password:
        print("❌ 이메일과 비밀번호를 입력해주세요.")
        return
    
    # 이미지 파일 경로 확인
    if not Path(IMAGE_PATH).exists():
        print(f"⚠️  경고: 이미지 파일을 찾을 수 없습니다: {IMAGE_PATH}")
        print("⚠️  텍스트만으로 포스트를 생성합니다.\n")
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=HEADLESS)
        # 브라우저를 처음 열 때 맥북 전체 화면 크기로 설정
        page = browser.new_page(viewport={"width": 1440, "height": 900})
        
        try:
            # 1. 로그인
            login(page, email, password)
            
            # 2. 랜덤 커뮤니티 가입 (아티스트 이름 추출)
            artist_name = join_random_community(page)
            
            # 3. 포스트 텍스트 생성 (아티스트 이름 포함)
            if artist_name:
                post_text = POST_TEXT_TEMPLATE.format(artist_name)
            else:
                post_text = POST_TEXT_TEMPLATE.format("")
                print("⚠️  아티스트 이름이 없어 기본 텍스트를 사용합니다.\n")
            
            # 4. 프로필 피드로 이동
            go_to_profile_feed(page)
            
            # 5. 포스트 생성
            create_post(page, post_text, IMAGE_PATH)
            
            # 6. 포스트 수정 (텍스트 수정, 이미지 삭제, 비디오 업로드)
            edit_post(page, VIDEO_PATH)
            
            # 7. 포스트 삭제
            delete_success = delete_post(page)
            
            # 8. 빈 포스트 메시지 확인
            is_message_found = check_empty_message(page, EMPTY_MESSAGE)
            
            print("=" * 60)
            print("[완료] 시나리오 2 실행 완료!")
            print("=" * 60)
            print(f"아티스트 이름: {artist_name if artist_name else '없음'}")
            print(f"포스트 텍스트: {post_text}")
            print(f"이미지: {IMAGE_PATH if Path(IMAGE_PATH).exists() else '없음'}")
            print(f"비디오: {VIDEO_PATH if Path(VIDEO_PATH).exists() else '없음'}")
            print(f"포스트 삭제: {'성공' if delete_success else '실패'}")
            print(f"빈 메시지 확인: {'성공' if is_message_found else '실패'}")
            print("=" * 60)
            
            if is_message_found:
                print("\n✅ 테스트가 성공적으로 완료되었습니다!")
                print("✅ '아직 작성한 포스트가 없습니다.' 메시지를 확인했습니다.")
            else:
                print("\n⚠️  빈 메시지를 찾지 못했습니다. 수동으로 확인해주세요.")
            
        except Exception as e:
            print(f"\n❌ 오류 발생: {e}")
            import traceback
            traceback.print_exc()
            print("\n⚠️  오류가 발생했지만 브라우저는 열어둡니다.")
            print("⚠️  인증코드 창이나 다른 요소의 XPath를 확인할 수 있습니다.")
            print("⚠️  확인 후 터미널에서 Ctrl+C를 누르면 종료됩니다.")
            
            # 브라우저를 열어두고 대기 (수동 확인용)
            try:
                print("\n브라우저를 열어둡니다. 확인 후 터미널에서 Ctrl+C를 누르면 종료됩니다.")
                while True:
                    time.sleep(1)
            except KeyboardInterrupt:
                print("\n브라우저를 닫는 중...")
                browser.close()
        finally:
            # 정상 완료 시에도 브라우저를 열어둠 (등록 버튼 확인 및 수동 작업용)
            print("\n" + "=" * 60)
            print("브라우저는 열어둡니다.")
            print("- 등록 버튼을 수동으로 클릭하거나")
            print("- 다른 작업을 수행할 수 있습니다.")
            print("- 확인 후 터미널에서 Ctrl+C를 누르면 종료됩니다.")
            print("=" * 60)
            
            # 브라우저를 열어두고 대기
            try:
                while True:
                    time.sleep(1)
            except KeyboardInterrupt:
                print("\n브라우저를 닫는 중...")
                browser.close()


if __name__ == "__main__":
    main()

