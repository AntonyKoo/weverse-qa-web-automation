"""
시나리오 1: 새 아이디 생성
Weverse에 접속하여 새 계정을 생성하고 email, password, wid를 반환합니다.

참고사항:
- 이 스크립트는 이메일 인증코드 입력 단계는 수동입니다.
- WID 추출은 현재까지는 best-effort 수준이며, 향후 네트워크 로그를 활용해 개선 가능합니다.
- 실제 프로젝트에서는 API/테스트 계정 풀을 두고 관리하는 게 더 적절하지만,
  과제 환경에서는 해당 정보를 알 수 없어 UI 기반으로 구현했습니다.
"""
import time
from playwright.sync_api import sync_playwright, Page


HEADLESS = False


def open_home(page: Page):
    """Weverse 메인 페이지 접속"""
    print("[1단계] Weverse 메인 페이지 접속 중...")
    try:
        page.goto("https://weverse.io/", wait_until="domcontentloaded", timeout=60000)
        time.sleep(2)
        try:
            page.wait_for_load_state("networkidle", timeout=10000)
        except:
            pass
        print("✓ 접속 완료\n")
    except Exception as e:
        try:
            print("  ⚠️  domcontentloaded 타임아웃, load로 재시도 중...")
            page.goto("https://weverse.io/", wait_until="load", timeout=60000)
            time.sleep(2)
            print("✓ 접속 완료\n")
        except Exception as e2:
            print(f"  ❌ 페이지 접속 실패: {e2}")
            raise


def close_banner_if_exists(page: Page):
    """배너가 있으면 닫기"""
    print("[1-1단계] 배너 확인 중...")
    try:
        banner_content = page.locator("div.image-modal-_-content")
        if banner_content.is_visible(timeout=5000):
            print("배너가 발견되었습니다.")
            banner_content.scroll_into_view_if_needed()
            
            close_button = None
            try:
                close_button = page.get_by_role("button", name="오늘 하루 보지 않기", exact=False)
                close_button.wait_for(state="visible", timeout=3000)
                close_button.click(timeout=5000)
                print("  ✓ get_by_role로 버튼을 찾았습니다.")
            except:
                try:
                    close_button = page.locator("button:has-text('오늘 하루 보지 않기')")
                    close_button.wait_for(state="visible", timeout=3000)
                    close_button.click(timeout=5000)
                    print("  ✓ button:has-text로 버튼을 찾았습니다.")
                except:
                    try:
                        close_button = page.locator("//button[contains(., '오늘 하루 보지 않기')]")
                        close_button.wait_for(state="visible", timeout=3000)
                        close_button.click(timeout=5000)
                        print("  ✓ 텍스트 기반 XPath로 버튼을 찾았습니다.")
                    except:
                        pass
            
            if close_button:
                print("✓ 배너 닫기 완료\n")
            else:
                print("⚠️  배너 닫기 버튼을 찾을 수 없습니다. 수동으로 닫아주세요.\n")
        else:
            print("배너가 없습니다.\n")
    except Exception as e:
        print(f"배너 확인 중 오류 (무시): {e}\n")


def move_to_email_signup(page: Page):
    """회원가입 페이지로 이동 (로그인 버튼 → 회원가입 → 이메일로 가입하기)"""
    print("[2단계] 회원가입 페이지로 이동 중...")
    
    try:
        login_button = page.get_by_role("button", name="로그인", exact=False)
        login_button.wait_for(state="visible", timeout=5000)
        login_button.click(timeout=5000)
    except:
        try:
            login_button = page.locator("div.global-menu-sign-in-_--only-expanded-container > button")
            login_button.wait_for(state="visible", timeout=5000)
            login_button.click(timeout=5000)
        except:
            login_button = page.locator("button:has-text('로그인')").first
            login_button.wait_for(state="visible", timeout=5000)
            login_button.click(timeout=5000)
    
    page.wait_for_load_state("networkidle", timeout=5000)
    
    try:
        signup_button = page.get_by_role("button", name="회원가입", exact=False)
        signup_button.wait_for(state="visible", timeout=5000)
        signup_button.click(timeout=3000)
        print("  ✓ 회원가입 버튼을 찾았습니다.")
    except:
        try:
            signup_button = page.locator("div.common-card_content_wrapper__1bFbS > div > div > div > p > button")
            signup_button.wait_for(state="visible", timeout=5000)
            signup_button.click(timeout=3000)
            print("  ✓ 회원가입 버튼을 찾았습니다 (CSS 클래스).")
        except:
            signup_button = page.locator("button:has-text('회원가입')").first
            signup_button.wait_for(state="visible", timeout=5000)
            signup_button.click(timeout=3000)
            print("  ✓ 회원가입 버튼을 찾았습니다 (텍스트).")
    
    page.wait_for_load_state("networkidle", timeout=5000)
    
    try:
        email_signup_button = page.get_by_role("button", name="이메일로 가입하기", exact=False)
        email_signup_button.wait_for(state="visible", timeout=5000)
        email_signup_button.click(timeout=3000)
        print("  ✓ 이메일로 가입하기 버튼을 클릭했습니다.")
    except:
        try:
            email_signup_button = page.locator("div.common-card_content_wrapper__1bFbS > div > div > div > ul > li:nth-child(1) > button")
            email_signup_button.wait_for(state="visible", timeout=5000)
            email_signup_button.click(timeout=3000)
            print("  ✓ 이메일로 가입하기 버튼을 클릭했습니다 (CSS 클래스).")
        except:
            email_signup_button = page.locator("button:has-text('이메일로 가입하기')").first
            email_signup_button.wait_for(state="visible", timeout=5000)
            email_signup_button.click(timeout=3000)
            print("  ✓ 이메일로 가입하기 버튼을 클릭했습니다 (텍스트).")
    
    page.wait_for_load_state("networkidle", timeout=5000)
    print("✓ 회원가입 페이지 이동 완료\n")


def fill_email_and_send_code(page: Page, email: str):
    """이메일 입력 및 인증코드 발송"""
    print("[3단계] 이메일 입력 중...")
    
    try:
        email_input = page.get_by_placeholder("이메일")
        email_input.wait_for(state="visible", timeout=5000)
        email_input.fill(email)
        print("  ✓ get_by_placeholder로 이메일 입력창을 찾았습니다.")
    except:
        try:
            email_input = page.locator("#\\:r8\\:")
            email_input.wait_for(state="visible", timeout=5000)
            email_input.fill(email)
            print("  ✓ 동적 ID(#:r8:)로 이메일 입력창을 찾았습니다.")
        except:
            email_input = page.locator('input[type="email"]').first
            email_input.wait_for(state="visible", timeout=5000)
            email_input.fill(email)
            print("  ✓ input[type='email']로 이메일 입력창을 찾았습니다.")
    
    print(f"✓ 이메일 입력 완료: {email}\n")
    
    print("[4단계] 인증코드 발송 중...")
    try:
        send_code_button = page.get_by_role("button", name="인증코드 발송", exact=False)
        send_code_button.wait_for(state="visible", timeout=5000)
        send_code_button.click(timeout=3000)
        print("  ✓ get_by_role로 인증코드 발송 버튼을 찾았습니다.")
    except:
        try:
            send_code_button = page.locator("div.AuthFormWidgetUI_button_wrapper__Y_f_u > button")
            send_code_button.wait_for(state="visible", timeout=5000)
            send_code_button.click(timeout=3000)
            print("  ✓ 클래스 기반 CSS로 인증코드 발송 버튼을 찾았습니다.")
        except:
            send_code_button = page.locator("button:has-text('인증코드 발송')")
            send_code_button.wait_for(state="visible", timeout=5000)
            send_code_button.click(timeout=3000)
            print("  ✓ 텍스트 기반 CSS로 인증코드 발송 버튼을 찾았습니다.")
    
    print("✓ 인증코드 발송 완료\n")


class CodeInputTimeoutError(Exception):
    """인증코드 입력 필드가 나타나지 않을 때 발생하는 예외"""
    pass


def wait_for_manual_code_input(page: Page):
    """인증코드 입력 (터미널에서 입력받아 자동 입력)
    
    Returns:
        None: 정상적으로 인증코드 입력 완료
        
    Raises:
        CodeInputTimeoutError: 인증코드 입력 필드가 나타나지 않을 때
    """
    print("[5단계] 인증코드 입력 중...")
    print("⚠️  이메일로 전송된 인증코드를 확인한 뒤 아래에 입력해주세요.\n")
    
    code_input = None
    try:
        code_input = page.get_by_placeholder("인증코드")
        code_input.wait_for(state="visible", timeout=60000)
    except:
        try:
            code_input = page.locator('input[type="text"]').first
            code_input.wait_for(state="visible", timeout=60000)
        except:
            print("⚠️  인증코드 입력 필드가 나타나지 않았습니다.")
            print("⚠️  이메일 입력부터 다시 시작합니다.\n")
            raise CodeInputTimeoutError("인증코드 입력 필드가 나타나지 않음")
    
    code = input("인증코드: ")
    
    try:
        code_input.fill(code)
        print("  ✓ 인증코드를 입력했습니다.\n")
    except Exception as e:
        print(f"  ⚠️  인증코드 입력 중 오류: {e}")
        print("  ℹ️  페이지가 전환되었을 수 있습니다. 계속 진행합니다.\n")
    
    verify_clicked = False
    try:
        verify_button = page.locator("div.AuthFormWidgetUI_button_wrapper__Y_f_u > button")
        if verify_button.is_visible(timeout=3000):
            verify_button.click(timeout=3000)
            verify_clicked = True
            print("  ✓ 클래스 기반 CSS로 인증코드 확인 버튼을 클릭했습니다.")
    except:
        try:
            verify_button = page.get_by_role("button", name="확인", exact=False)
            if verify_button.is_visible(timeout=3000):
                verify_button.click(timeout=3000)
                verify_clicked = True
                print("  ✓ get_by_role로 확인 버튼을 클릭했습니다.")
        except:
            try:
                verify_button = page.get_by_role("button", name="Verify", exact=False)
                if verify_button.is_visible(timeout=3000):
                    verify_button.click(timeout=3000)
                    verify_clicked = True
                    print("  ✓ get_by_role로 Verify 버튼을 클릭했습니다.")
            except:
                pass
    
    if not verify_clicked:
        print("  ℹ️  인증코드 확인 버튼을 찾을 수 없습니다. (자동 처리되었을 수 있음)")
    
    try:
        page.wait_for_load_state("networkidle", timeout=10000)
        import time
        time.sleep(2)
    except:
        pass
    
    print("✓ 인증코드 확인 완료\n")


def fill_password(page: Page, password: str):
    """비밀번호 및 비밀번호 확인 입력 (닉네임은 자동 생성됨)"""
    print("[6단계] 비밀번호 입력 중...")
    password_input = None
    password_filled = False
    try:
        password_input = page.locator("#\\:r9\\:")
        password_input.wait_for(state="visible", timeout=5000)
        password_input.fill(password)
        time.sleep(0.5)
        password_filled = True
        print("  ✓ 동적 ID(#:r9:)로 비밀번호 입력창을 찾았습니다.")
    except Exception as e:
        try:
            password_inputs = page.locator('input[type="password"]')
            password_input = password_inputs.nth(0)
            password_input.wait_for(state="visible", timeout=5000)
            password_input.fill(password)
            time.sleep(0.5)
            password_filled = True
            print("  ✓ input[type='password'] 첫 번째로 비밀번호 입력창을 찾았습니다.")
        except Exception as e2:
            print(f"  ⚠️  비밀번호 입력창을 찾을 수 없습니다. (오류: {e2})")
    
    if password_filled:
        print("✓ 비밀번호 입력 완료\n")
    else:
        raise Exception("비밀번호 입력에 실패했습니다. 입력창을 찾을 수 없습니다.")
    
    time.sleep(1)
    print("[6-1단계] 비밀번호 확인 입력 중...")
    password_confirm_input = None
    password_confirm_filled = False
    last_error = None
    
    try:
        password_confirm_input = page.locator("#\\:ra\\:")
        password_confirm_input.wait_for(state="visible", timeout=5000)
        password_confirm_input.fill(password)
        time.sleep(0.5)
        password_confirm_filled = True
        print("  ✓ 동적 ID(#:ra:)로 비밀번호 확인 입력창을 찾았습니다.")
    except Exception as e:
        last_error = e
        print(f"  ⚠️  동적 ID(#:ra:)로 찾기 실패: {e}")
        try:
            password_inputs = page.locator('input[type="password"]')
            if password_inputs.count() >= 2:
                password_confirm_input = password_inputs.nth(1)
                password_confirm_input.wait_for(state="visible", timeout=5000)
                password_confirm_input.fill(password)
                time.sleep(0.5)
                password_confirm_filled = True
                print("  ✓ input[type='password'] 두 번째로 비밀번호 확인 입력창을 찾았습니다.")
            else:
                print(f"  ⚠️  password 타입 input이 {password_inputs.count()}개만 발견되었습니다. (2개 필요)")
        except Exception as e2:
            last_error = e2
            print(f"  ⚠️  input[type='password'] 두 번째로 찾기 실패: {e2}")
            try:
                password_confirm_input = page.get_by_placeholder("비밀번호 확인")
                password_confirm_input.wait_for(state="visible", timeout=5000)
                password_confirm_input.fill(password)
                time.sleep(0.5)
                password_confirm_filled = True
                print("  ✓ get_by_placeholder로 비밀번호 확인 입력창을 찾았습니다.")
            except Exception as e3:
                last_error = e3
                print(f"  ⚠️  get_by_placeholder로 찾기 실패: {e3}")
    
    if password_confirm_filled:
        print("✓ 비밀번호 확인 입력 완료\n")
    else:
        error_msg = f"비밀번호 확인 입력에 실패했습니다. 입력창을 찾을 수 없습니다."
        if last_error:
            error_msg += f" (마지막 오류: {last_error})"
        raise Exception(error_msg)
    
    print("[7단계] 닉네임 확인 중...")
    print("  ℹ️  닉네임은 자동 생성됩니다.\n")


def agree_terms(page: Page):
    """약관 동의"""
    print("[8단계] 약관 동의 중...")
    try:
        terms_checkbox = page.locator('input[type="checkbox"]').first
        if terms_checkbox.is_visible(timeout=3000):
            terms_checkbox.check(timeout=3000)
            print("  ✓ 약관 체크박스를 선택했습니다.")
        else:
            print("  ℹ️  약관 체크박스가 없습니다. (이미 동의되었거나 불필요할 수 있음)")
    except Exception as e:
        print(f"  ℹ️  약관 동의 처리 중 오류 (무시): {e}")
    print("✓ 약관 동의 완료\n")


def submit_signup(page: Page):
    """회원가입 완료 버튼 클릭 (다음 버튼)"""
    print("[9단계] 회원가입 완료 중...")
    signup_button_clicked = False
    try:
        try:
            signup_button = page.get_by_role("button", name="다음", exact=False)
            signup_button.wait_for(state="visible", timeout=5000)
            signup_button.click(timeout=3000)
            signup_button_clicked = True
            print("  ✓ get_by_role로 '다음' 버튼을 찾았습니다.")
        except:
            try:
                signup_button = page.get_by_role("button", name="가입하기", exact=False)
                signup_button.wait_for(state="visible", timeout=5000)
                signup_button.click(timeout=3000)
                signup_button_clicked = True
                print("  ✓ get_by_role로 '가입하기' 버튼을 찾았습니다.")
            except:
                pass
    except:
        try:
            signup_button = page.locator("div.common-card_bottom_button_area__MIVbH > div > button")
            signup_button.wait_for(state="visible", timeout=5000)
            signup_button.click(timeout=3000)
            signup_button_clicked = True
            print("  ✓ 클래스 기반 CSS로 '다음' 버튼을 찾았습니다.")
        except:
            try:
                signup_button = page.locator("button:has-text('다음')")
                signup_button.wait_for(state="visible", timeout=5000)
                signup_button.click(timeout=3000)
                signup_button_clicked = True
                print("  ✓ 텍스트 기반 CSS로 '다음' 버튼을 찾았습니다.")
            except:
                try:
                    signup_button = page.locator("button[type='submit']").first
                    signup_button.wait_for(state="visible", timeout=5000)
                    signup_button.click(timeout=3000)
                    signup_button_clicked = True
                    print("  ✓ button[type='submit']로 버튼을 찾았습니다.")
                except:
                    pass
    
    if not signup_button_clicked:
        raise Exception("회원가입 완료 버튼을 찾을 수 없습니다.")
    
    print("[9-1단계] 회원가입 처리 대기 중...")
    try:
        page.wait_for_load_state("networkidle", timeout=15000)
        time.sleep(3)
        print("  ✓ 페이지 전환 완료")
    except Exception as e:
        print(f"  ⚠️  네트워크 대기 중 타임아웃 (추가 대기 후 계속 진행): {e}")
        time.sleep(3)
    
    print("✓ 회원가입 완료\n")


def agree_terms_page(page: Page):
    """이용 약관 동의 페이지 처리 (다음 버튼 클릭 후 나타나는 페이지)"""
    print("[9-2단계] 이용 약관 동의 페이지 처리 중...")
    
    try:
        page.wait_for_url("**/signup/social**", timeout=10000)
        print("  ✓ 약관 동의 페이지로 이동했습니다.")
    except:
        print("  ℹ️  URL 확인 생략 (이미 약관 동의 페이지일 수 있음)")
    
    print("  [9-2-1단계] 모두 동의 버튼 클릭 중...")
    agree_all_clicked = False
    try:
        agree_all_button = page.locator("#__next > div.V4LayoutUI_wrap__AjDHj > div.V4LayoutUI_inner__eWn2c > div > div > div.common-card_content_wrapper__1bFbS > div > div > div > div:nth-child(1) > div > div > button")
        agree_all_button.wait_for(state="visible", timeout=5000)
        agree_all_button.click(timeout=3000)
        agree_all_clicked = True
        print("    ✓ 모두 동의 버튼을 클릭했습니다.")
    except Exception as e:
        try:
            agree_all_button = page.get_by_role("button", name="모두 동의", exact=False)
            agree_all_button.wait_for(state="visible", timeout=5000)
            agree_all_button.click(timeout=3000)
            agree_all_clicked = True
            print("    ✓ 모두 동의 버튼을 클릭했습니다 (텍스트 기반).")
        except Exception as e2:
            print(f"    ⚠️  모두 동의 버튼을 찾을 수 없습니다. (오류: {e2})")
    
    if agree_all_clicked:
        time.sleep(1)
    
    print("  [9-2-2단계] 가입하기 버튼 클릭 중...")
    signup_final_clicked = False
    try:
        signup_final_button = page.locator("#__next > div.V4LayoutUI_wrap__AjDHj > div.V4LayoutUI_inner__eWn2c > div > div > div.common-card_bottom_button_area__MIVbH > div > div > button")
        signup_final_button.wait_for(state="visible", timeout=5000)
        signup_final_button.click(timeout=3000)
        signup_final_clicked = True
        print("    ✓ 가입하기 버튼을 클릭했습니다.")
    except Exception as e:
        try:
            signup_final_button = page.get_by_role("button", name="가입하기", exact=False)
            signup_final_button.wait_for(state="visible", timeout=5000)
            signup_final_button.click(timeout=3000)
            signup_final_clicked = True
            print("    ✓ 가입하기 버튼을 클릭했습니다 (텍스트 기반).")
        except Exception as e2:
            try:
                signup_final_button = page.locator("div.common-card_bottom_button_area__MIVbH > div > div > button")
                signup_final_button.wait_for(state="visible", timeout=5000)
                signup_final_button.click(timeout=3000)
                signup_final_clicked = True
                print("    ✓ 가입하기 버튼을 클릭했습니다 (클래스 기반).")
            except Exception as e3:
                print(f"    ⚠️  가입하기 버튼을 찾을 수 없습니다. (오류: {e3})")
    
    if not signup_final_clicked:
        raise Exception("가입하기 버튼을 찾을 수 없습니다.")
    
    print("  [9-2-3단계] 광고성 정보 수신동의 다이얼로그 처리 중...")
    try:
        ad_dialog = page.locator("#AdAgreementNoticeDialog")
        ad_dialog.wait_for(state="visible", timeout=5000)
        print("    ✓ 광고성 정보 수신동의 다이얼로그가 나타났습니다.")
        
        confirm_button = page.locator("#AdAgreementNoticeDialog > div > div > div.common-modal_button_area__G3GH1 > div > div > button")
        confirm_button.wait_for(state="visible", timeout=3000)
        confirm_button.click(timeout=3000)
        print("    ✓ 확인 버튼을 클릭했습니다.")
        
        ad_dialog.wait_for(state="hidden", timeout=3000)
        time.sleep(1)
    except Exception as e:
        print(f"    ℹ️  광고성 정보 수신동의 다이얼로그가 없습니다. (오류: {e})")
    
    print("  [9-2-4단계] 최종 가입 처리 대기 중...")
    try:
        page.wait_for_load_state("networkidle", timeout=15000)
        time.sleep(2)
        print("    ✓ 최종 가입 처리 완료")
    except Exception as e:
        print(f"    ⚠️  네트워크 대기 중 타임아웃 (추가 대기 후 계속 진행): {e}")
        time.sleep(2)
    
    print("  [9-2-5단계] 시작하기 버튼 클릭 중...")
    start_button_clicked = False
    try:
        start_button = page.locator("#__next > div.V4LayoutUI_wrap__AjDHj > div.V4LayoutUI_inner__eWn2c > div > div > div.common-card_bottom_button_area__MIVbH > button")
        start_button.wait_for(state="visible", timeout=5000)
        start_button.click(timeout=3000)
        start_button_clicked = True
        print("    ✓ 시작하기 버튼을 클릭했습니다.")
    except Exception as e:
        try:
            start_button = page.get_by_role("button", name="시작하기", exact=False)
            start_button.wait_for(state="visible", timeout=5000)
            start_button.click(timeout=3000)
            start_button_clicked = True
            print("    ✓ 시작하기 버튼을 클릭했습니다 (텍스트 기반).")
        except Exception as e2:
            try:
                start_button = page.locator("div.common-card_bottom_button_area__MIVbH > button")
                start_button.wait_for(state="visible", timeout=5000)
                start_button.click(timeout=3000)
                start_button_clicked = True
                print("    ✓ 시작하기 버튼을 클릭했습니다 (클래스 기반).")
            except Exception as e3:
                print(f"    ⚠️  시작하기 버튼을 찾을 수 없습니다. (오류: {e3})")
    
    if start_button_clicked:
        try:
            page.wait_for_load_state("networkidle", timeout=10000)
            time.sleep(2)
            print("    ✓ 페이지 전환 완료")
        except Exception as e:
            print(f"    ⚠️  페이지 전환 대기 중 타임아웃: {e}")
            time.sleep(2)
    
    print("✓ 이용 약관 동의 완료\n")


def fetch_wid(page: Page):
    """WID 조회 시도 (네트워크 인터셉트 및 JavaScript 상태에서 추출)"""
    print("[10단계] WID 조회 중...")
    wid = None
    captured_responses = []
    
    def handle_response(response):
        try:
            if page.is_closed():
                return
            
            ct = response.headers.get("content-type", "")
            if "application/json" not in ct:
                return
            
            try:
                data = response.json()
            except:
                return
            
            def find_wid(obj):
                if isinstance(obj, dict):
                    if "wid" in obj:
                        return obj["wid"]
                    for k, v in obj.items():
                        if k.lower() == "wid":
                            return v
                        res = find_wid(v)
                        if res:
                            return res
                elif isinstance(obj, list):
                    for item in obj:
                        res = find_wid(item)
                        if res:
                            return res
                return None
            
            wid_value = find_wid(data)
            if wid_value:
                wid_str = str(wid_value)
                print(f"  [네트워크] {response.url} 응답에서 WID 발견: {wid_str}")
                captured_responses.append({
                    "url": response.url,
                    "status": response.status,
                    "wid": wid_str,
                })
        except Exception as e:
            if "closed" not in str(e).lower() and "target" not in str(e).lower():
                pass
    
    page.on("response", handle_response)
    
    try:
        print("  [10-1단계] 네트워크 요청 모니터링 중...")
        print("    페이지를 새로고침하여 API 요청을 트리거합니다...")
        
        try:
            page.reload(wait_until="domcontentloaded")
            
            try:
                page.wait_for_load_state("networkidle", timeout=10000)
            except:
                pass
            
            for attempt in range(5):
                time.sleep(1)
                if captured_responses:
                    print(f"    ✓ {len(captured_responses)}개의 WID를 포함한 API 응답을 캡처했습니다.")
                    for resp_info in captured_responses:
                        if 'wid' in resp_info:
                            wid_value = resp_info['wid']
                            if wid_value and len(str(wid_value)) < 50:
                                wid = wid_value
                                print(f"    ✓ 네트워크 응답에서 WID를 찾았습니다: {wid}")
                                break
                    if wid:
                        break
        except Exception as e:
            if "closed" not in str(e).lower() and "target" not in str(e).lower():
                print(f"    ⚠️  네트워크 모니터링 중 오류: {e}")
        
        if not wid and captured_responses:
            print(f"    최종 확인: {len(captured_responses)}개의 응답을 확인했습니다.")
            for resp_info in captured_responses:
                if 'wid' in resp_info:
                    wid = resp_info['wid']
                    print(f"    ✓ 네트워크 응답에서 WID를 찾았습니다: {wid}")
                    break
        
        if not wid:
            print("  [10-2단계] JavaScript 전역 상태 객체에서 WID 찾기 시도 중...")
            try:
                js_wid = page.evaluate("""
                    () => {
                        if (window.__WEVERSE_STATE__?.user?.me?.wid) {
                            return window.__WEVERSE_STATE__.user.me.wid;
                        }
                        if (window.__INITIAL_STATE__?.user?.me?.wid) {
                            return window.__INITIAL_STATE__.user.me.wid;
                        }
                        return null;
                    }
                """)
                
                if js_wid:
                    wid = str(js_wid)
                    print(f"    ✓ JavaScript 전역 상태에서 WID를 찾았습니다: {wid}")
            except Exception as e:
                print(f"    ⚠️  JavaScript 상태 조회 실패: {e}")
                
    except Exception as e:
        print(f"⚠️  WID 자동 조회 실패: {e}")
        print("⚠️  수동으로 브라우저 개발자 도구에서 확인해주세요.")
    finally:
        try:
            if not page.is_closed():
                page.off("response", handle_response)
        except:
            pass
    
    if wid:
        print(f"✓ WID 조회 완료: {wid}\n")
    else:
        print("⚠️  WID를 자동으로 찾을 수 없습니다. 수동 확인이 필요할 수 있습니다.\n")
    
    return wid


def create_account():
    """
    새 계정을 생성하고 email, password, wid를 반환합니다.
    
    이메일, 비밀번호, 인증코드는 터미널에서 입력받습니다.
    """
    print("\n[시나리오 1] 새 아이디 생성 시작")
    print("=" * 60)
    email = input("가입에 사용할 이메일을 입력하세요: ")
    password = input("사용할 비밀번호를 입력하세요: ")
    print("=" * 60)
    print(f"이메일: {email}")
    print(f"비밀번호: {'*' * len(password)}")
    print("닉네임: 자동 생성됨\n")
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=HEADLESS)
        page = browser.new_page(viewport={"width": 1440, "height": 900})
        
        try:
            open_home(page)
            close_banner_if_exists(page)
            move_to_email_signup(page)
            
            max_retries = 3
            code_input_success = False
            
            for attempt in range(1, max_retries + 1):
                try:
                    if attempt > 1:
                        print(f"\n[재시도 {attempt}/{max_retries}] 이메일 입력부터 다시 시작합니다.\n")
                    
                    fill_email_and_send_code(page, email)
                    wait_for_manual_code_input(page)
                    code_input_success = True
                    break
                except CodeInputTimeoutError:
                    if attempt < max_retries:
                        print(f"⚠️  {attempt}번째 시도 실패. 다시 시도합니다...\n")
                        continue
                    else:
                        print(f"⚠️  {max_retries}번 시도했지만 인증코드 입력 필드가 나타나지 않았습니다.")
                        raise Exception("인증코드 입력 필드가 나타나지 않아 계정 생성을 완료할 수 없습니다.")
            
            if not code_input_success:
                raise Exception("인증코드 입력에 실패했습니다.")
            
            print("[인증코드 확인 후 대기 중...]")
            try:
                page.wait_for_load_state("networkidle", timeout=10000)
                import time
                time.sleep(2)
                print("✓ 페이지 전환 완료\n")
            except:
                print("⚠️  페이지 전환 대기 중 타임아웃 (계속 진행)\n")
            
            fill_password(page, password)
            agree_terms(page)
            submit_signup(page)
            agree_terms_page(page)
            wid = fetch_wid(page)
            
            print("=" * 60)
            print("[결과] 계정 생성 완료")
            print("=" * 60)
            print(f"이메일: {email}")
            print(f"비밀번호: {password}")
            print(f"WID: {wid if wid else '수동 확인 필요'}")
            print("=" * 60)
            
            return {
                "email": email,
                "password": password,
                "wid": wid
            }
            
        except Exception as e:
            print(f"\n❌ 오류 발생: {e}")
            import traceback
            traceback.print_exc()
            raise
        finally:
            print("\n브라우저는 수동으로 닫아주세요. (확인용)")


if __name__ == "__main__":
    result = create_account()
    print("\n최종 결과:")
    print(f"이메일: {result['email']}")
    print(f"비밀번호: {result['password']}")
    print(f"WID: {result['wid']}")