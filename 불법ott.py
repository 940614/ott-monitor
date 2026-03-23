import asyncio
import os
import shutil  # 폴더 삭제를 위한 라이브러리 추가
import requests
from playwright.async_api import async_playwright
from bs4 import BeautifulSoup
from urllib.parse import urljoin

# 1. 동적 페이지에서 이미지 주소를 긁어오는 함수
async def get_dynamic_images(url):
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36"
        )
        page = await context.new_page()

        print(f"URL 접속 중: {url}")
        try:
            await page.goto(url, wait_until="networkidle", timeout=60000)
            # 스크롤을 내려서 숨겨진 이미지 로딩 유도
            await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            await page.wait_for_timeout(2000) 

            content = await page.content()
            soup = BeautifulSoup(content, 'html.parser')
            
            img_tags = soup.find_all('img')
            image_urls = []
            for img in img_tags:
                img_url = img.get('src') or img.get('data-src') or img.get('srcset')
                if img_url:
                    full_url = urljoin(url, img_url.split(' ')[0])
                    image_urls.append(full_url)
            
            return image_urls
        except Exception as e:
            print(f"크롤링 중 오류 발생: {e}")
            return []
        finally:
            await browser.close()

# 2. 추출된 주소를 실제 파일로 저장하는 함수 (리셋 기능 포함)
def save_images(image_urls, folder_name="images"):
    # --- [폴더 리셋 로직 시작] ---
    if os.path.exists(folder_name):
        print(f"기존 '{folder_name}' 폴더를 삭제하고 초기화합니다...")
        shutil.rmtree(folder_name)  # 폴더와 내부 파일 모두 삭제
    os.makedirs(folder_name)        # 폴더 새로 생성
    # --- [폴더 리셋 로직 끝] ---
    
    print(f"\n--- [이미지 저장 시작: 총 {len(image_urls)}개] ---")
    saved_count = 0
    for i, url in enumerate(image_urls):
        try:
            if not url.startswith("http"): 
                continue
                
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                # 확장자 처리
                ext = "png"
                if ".jpg" in url.lower(): ext = "jpg"
                elif ".jpeg" in url.lower(): ext = "jpeg"
                elif ".gif" in url.lower(): ext = "gif"
                
                file_path = f"{folder_name}/img_{i+1}.{ext}"
                with open(file_path, "wb") as f:
                    f.write(response.content)
                saved_count += 1
        except Exception:
            pass # 실패한 이미지는 무시하고 진행
            
    print(f"저장 완료된 이미지: {saved_count}개")

# 3. 실제 실행 부분
if __name__ == "__main__":
    target_url = "https://tvroom.cc/" # <--- 원하는 주소로 변경
    
    images = asyncio.run(get_dynamic_images(target_url))
    
    if images:
        save_images(images)
        print(f"\n작업 완료! 현재 폴더의 '{os.getcwd()}/images'를 확인하세요.")
    else:
        print("추출된 이미지가 없습니다.")