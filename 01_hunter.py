import os
import yt_dlp

# ==========================================
# 📂 [설정] 저장 경로
# ==========================================
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
DOWNLOAD_DIR = os.path.join(CURRENT_DIR, "downloads")
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

def download_5_viral_shorts():
    print("\n🔥 [Hunter] 5대 카테고리 쇼츠 '전체 사냥'을 시작합니다!")
    
    # 🎯 5가지 핵심 카테고리
    # (키워드 : 저장될 파일명 접두사)
    targets = {
        "oddly satisfying video shorts": "Satisfying",
        "funny fails shorts": "Funny",
        "cute cat dog shorts": "Animal",
        "insane skills shorts": "Skill",
        "life hacks shorts": "LifeHack"
    }
    
    success_count = 0
    
    for keyword, file_prefix in targets.items():
        print(f"\n------------------------------------------------")
        print(f"🎯 타겟 조준: [{file_prefix}] ({keyword})")
        
        # 1단계: 검색 (1등 영상 찾기)
        search_opts = {
            'quiet': True,
            'extract_flat': True,
            'force_generic_extractor': False
        }
        
        target_url = None
        target_title = None
        
        try:
            with yt_dlp.YoutubeDL(search_opts) as ydl:
                # ytsearch1: 맨 위에 거 1개만
                info = ydl.extract_info(f"ytsearch1:{keyword}", download=False)
                
                if 'entries' in info and len(info['entries']) > 0:
                    entry = info['entries'][0]
                    target_title = entry.get('title', 'No Title')
                    target_url = entry.get('url')
                    print(f"   ✨ 포착됨: {target_title}")
                else:
                    print("   ❌ 검색 결과 없음. 패스합니다.")
                    continue
                    
        except Exception as e:
            print(f"   ❌ 검색 에러: {e}")
            continue

        # 2단계: 다운로드
        if target_url:
            print(f"   ⬇️ 다운로드 시작...")
            
            # 파일명: 카테고리이름_video.mp4 (예: Funny_video.mp4)
            save_name = f"{file_prefix}_video.%(ext)s"
            
            down_opts = {
                'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]',
                'outtmpl': os.path.join(DOWNLOAD_DIR, save_name),
                'noplaylist': True,
                'quiet': True,
                'overwrites': True, # 덮어쓰기 허용 (매번 최신 트렌드로 교체)
            }
            
            try:
                with yt_dlp.YoutubeDL(down_opts) as ydl:
                    ydl.download([target_url])
                print(f"   ✅ [완료] 저장됨 -> downloads/{file_prefix}_video.mp4")
                success_count += 1
            except Exception as e:
                print(f"   ❌ 다운로드 실패: {e}")

    print(f"\n" + "="*40)
    print(f"🎉 총 {success_count}/5 개의 영상 확보 완료!")
    print(f"📂 저장 폴더: {DOWNLOAD_DIR}")
    print(f"="*40)

if __name__ == "__main__":
    download_5_viral_shorts()