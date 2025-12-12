import os
import time
import random
import glob
from moviepy import *

# ==========================================
# 📂 [설정] 경로
# ==========================================
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
DOWNLOAD_DIR = os.path.join(CURRENT_DIR, "downloads")
OUTPUT_DIR = os.path.join(CURRENT_DIR, "remixed_videos")
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ==========================================
# 🎨 [디자인] 카테고리별 짧은 멘트 (3단어 이하)
# ==========================================
HOOK_TEXTS = {
    "Satisfying": ["힐링 그 자체", "마음이 편안", "멍하니 보게됨", "스트레스 순삭"],
    "Funny": ["현웃 터짐 ㅋㅋ", "표정 봐 ㅋㅋ", "대참사 발생", "배꼽 조심"],
    "Animal": ["심장 아파 ㅠㅠ", "나만 없어 고양이", "지구 뿌셔", "너무 귀여워"],
    "Skill": ["와 미쳤다", "사람 맞음?", "레전드 갱신", "입이 쩍"],
    "LifeHack": ["이거 꿀팁임", "생활의 지혜", "당장 저장해", "천재네 ㄷㄷ"],
    "Default": ["끝까지 보세요", "충격 반전", "실화냐? ㅋㅋ", "대박 사건"]
}

# ==========================================
# 🛠️ [기능] 자막바 생성 함수 (가독성 UP)
# ==========================================
def create_text_bar(text, position, video_w, video_h, duration):
    # 폰트 설정 (Mac 기본)
    font_name = "AppleGothic"
    
    # 1. 텍스트 (크기 줄임 70 -> 50, 노란색 강조)
    txt_clip = TextClip(
        font=font_name,
        text=text,
        font_size=50,           # 너무 크지 않게 조절
        color='#FFD700',        # 골드/노랑 (가독성 최고)
        stroke_color='black',   # 검은 테두리
        stroke_width=3,         # 테두리 두껍게
        size=(video_w - 60, None), # 여백 확보
        method='caption',
        text_align='center'
    )
    
    # 2. 배경 박스 (검정 반투명, 글자 크기에 맞춤)
    padding_y = 30
    bg_w = video_w
    bg_h = txt_clip.h + padding_y * 2
    
    bg_clip = ColorClip(size=(bg_w, bg_h), color=(0, 0, 0))\
              .with_opacity(0.6) # 너무 어둡지 않게
    
    # 3. 위치 잡기 (상단 / 하단)
    # 영상 내용 가리지 않게 조금 더 가장자리로 밀착
    if position == 'top':
        final_pos = ('center', 120) 
    else:
        final_pos = ('center', video_h - 220)
        
    # 4. 합성
    bar = CompositeVideoClip([
        bg_clip.with_position('center'), 
        txt_clip.with_position('center')
    ]).with_position(final_pos).with_duration(duration)
    
    return bar

# ==========================================
# 🏭 [메인] 일괄 편집 로직
# ==========================================
def batch_remix_videos():
    # downloads 폴더의 모든 mp4 파일 찾기
    video_files = glob.glob(os.path.join(DOWNLOAD_DIR, "*.mp4"))
    
    if not video_files:
        print("❌ 다운로드된 영상이 없습니다! '01_hunter.py'를 먼저 실행하세요.")
        return

    print(f"🔥 [Factory] 총 {len(video_files)}개의 영상을 편집합니다...")
    
    success_count = 0
    
    for input_path in video_files:
        filename = os.path.basename(input_path)
        print(f"\n🎬 편집 시작: {filename}")
        
        try:
            # 1. 영상 로드
            video = VideoFileClip(input_path)
            w, h = video.size
            
            # 2. 9:16 크롭 (꽉 찬 화면)
            target_ratio = 9 / 16
            current_ratio = w / h
            if current_ratio > target_ratio:
                new_w = h * target_ratio
                crop_x1 = (w/2) - (new_w/2)
                crop_x2 = (w/2) + (new_w/2)
                video = video.cropped(x1=crop_x1, x2=crop_x2)
            
            # 3. 리사이즈 (1080x1920)
            video = video.resized((1080, 1920))
            
            # 4. 카테고리별 멘트 선정
            # 파일명 앞글자(Funny, Animal 등)를 보고 카테고리 파악
            category = "Default"
            for key in HOOK_TEXTS.keys():
                if filename.startswith(key):
                    category = key
                    break
            
            # 랜덤 멘트 뽑기
            top_text = random.choice(HOOK_TEXTS[category])
            bottom_text = "👉 [구독] 누르고 더보기" # 하단은 고정 멘트 (행동 유도)
            
            # 5. 자막바 추가
            top_bar = create_text_bar(top_text, 'top', 1080, 1920, video.duration)
            bottom_bar = create_text_bar(bottom_text, 'bottom', 1080, 1920, video.duration)
            
            # 6. 최종 합성
            final_video = CompositeVideoClip([video, top_bar, bottom_bar])
            
            # 7. 저장
            output_filename = f"Remix_{category}_{int(time.time())}.mp4"
            output_path = os.path.join(OUTPUT_DIR, output_filename)
            
            print(f"   💾 렌더링 중... [{category}]")
            # 속도를 위해 preset='ultrafast' 적용
            final_video.write_videofile(
                output_path, 
                fps=30, 
                codec='libx264', 
                audio_codec='aac', 
                preset='ultrafast', 
                logger=None
            )
            
            print(f"   ✅ 완료: {output_filename}")
            success_count += 1
            
        except Exception as e:
            print(f"   ❌ 실패 ({filename}): {e}")

    print(f"\n🎉 [최종 리포트] {success_count}/{len(video_files)}개 영상 편집 완료!")
    os.system(f"open '{OUTPUT_DIR}'")

if __name__ == "__main__":
    batch_remix_videos()