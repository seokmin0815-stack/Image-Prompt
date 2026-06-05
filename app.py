import streamlit as st
import google.generativeai as genai
from PIL import Image

# 1. 페이지 설정
st.set_page_config(page_title="이미지 프롬프트 분석기", page_icon="🖼️", layout="wide")
st.title("🖼️ 이미지 ➡️ 생성 프롬프트 변환기")

# 2. 사이드바 API 키
with st.sidebar:
    st.header("⚙️ 설정")
    api_key = st.text_input("Gemini API Key를 입력하세요", type="password")

# 3. 프롬프트 세팅
SYSTEM_PROMPT = """첨부한 샘플 이미지를 이미지 생성 프롬프트 제작용으로 상세 분석해줘.

이 분석의 목적은 샘플 이미지와 최대한 유사한 결과물을 생성할 수 있도록,  
이미지의 시각적 특징을 구조화된 JSON 데이터로 변환하는 것이야.

분석 시 실제 이미지 메타데이터, 픽셀 수치, 파일 정보 등은 제외하고,  
사람이 직접 수정하고 재사용할 수 있는 시각적 설명 중심으로 작성해줘.

아래 JSON 구조를 반드시 사용해줘.

{
  "subject": {
    "type": "",
    "main_subject_description": "",
    "shape_features": "",
    "texture": "",
    "color": "",
    "details": "",
    "pose_or_arrangement": "",
    "material_or_surface": "",
    "attire": ""
  },
  "camera": {
    "device_type": "",
    "lens": "",
    "focal_length": "",
    "camera_angle": "",
    "shooting_distance": "",
    "focus": "",
    "depth_of_field": "",
    "exposure": "",
    "color_profile": ""
  },
  "lighting": {
    "type": "",
    "direction": "",
    "position": "",
    "intensity": "",
    "color_temperature": "",
    "shadow": "",
    "highlight": ""
  },
  "composition": {
    "aspect_ratio": "",
    "framing": "",
    "viewpoint": "",
    "subject_position": "",
    "negative_space": "",
    "layout": "",
    "visual_balance": ""
  },
  "style": {
    "overall_tone": "",
    "mood": "",
    "visual_style": "",
    "contrast": "",
    "sharpness": "",
    "grain_or_texture": "",
    "post_processing": "",
    "color_grading": ""
  },
  "background": {
    "environment": "",
    "background_elements": "",
    "color": "",
    "texture": "",
    "depth": "",
    "relationship_with_subject": ""
  },
  "additional": {
    "key_visual_points": "",
    "must_keep": "",
    "avoid": "",
    "prompt_notes": ""
  }
}

출력 조건:
- 한국어 버전과 영어 버전을 각각 별도의 JSON 코드블록으로 작성해줘.
- 복사 붙여넣기 쉽도록 마크다운 표나 엑셀 형식은 사용하지 마.
- 불필요한 해설은 생략하고 JSON만 출력해줘.
- 각 항목은 단어 나열이 아니라, 이미지 생성에 바로 활용 가능한 구체적인 문장으로 작성해줘.
- 샘플 이미지의 분위기, 구도, 조명, 질감, 색감이 최대한 재현되도록 핵심 특징을 놓치지 말고 분석해줘.
"""

# 4. 이미지 업로드 및 실행부
uploaded_file = st.file_uploader("분석할 이미지를 업로드하세요 (JPG, PNG, WEBP)", type=["jpg", "jpeg", "png", "webp"])

if uploaded_file is not None:
    image = Image.open(uploaded_file)
    st.image(image, caption="업로드된 이미지", width=400)

    if st.button("이 이미지 분석하기 (JSON 추출)", type="primary"):
        if not api_key:
            st.error("⚠️ 좌측 사이드바에 Gemini API Key를 입력해주세요.")
        else:
            try:
                genai.configure(api_key=api_key)
                
                # 모델 자동 탐색
                available_model = "gemini-1.5-flash-latest"
                for m in genai.list_models():
                    if 'generateContent' in m.supported_generation_methods:
                        if 'flash' in m.name.lower() or 'pro' in m.name.lower():
                            available_model = m.name.replace('models/', '')
                            break
                
                st.info(f"💡 자동 연결 모델: {available_model}")
                model = genai.GenerativeModel(available_model)

                # ✅ [핵심 추가] AI 자체 검열 안전 필터 완전히 해제
                safe = [
                    {"category": "HARM_CATEGORY_HARASSMENT", "threshold": "BLOCK_NONE"},
                    {"category": "HARM_CATEGORY_HATE_SPEECH", "threshold": "BLOCK_NONE"},
                    {"category": "HARM_CATEGORY_SEXUALLY_EXPLICIT", "threshold": "BLOCK_NONE"},
                    {"category": "HARM_CATEGORY_DANGEROUS_CONTENT", "threshold": "BLOCK_NONE"}
                ]

                with st.spinner("이미지를 분석 중입니다..."):
                    response = model.generate_content([SYSTEM_PROMPT, image], safety_settings=safe)
                    
                st.success("✅ 분석 완료!")
                st.markdown("### 📋 추출된 JSON 데이터")
                st.markdown(response.text)

            except Exception as e:
                # ✅ [핵심 수정] 구글 서버가 보내는 진짜 에러 원인을 화면에 출력
                st.error(f"🚨 에러가 발생했습니다. 아래 상세 오류 내역을 캡처해서 보여주세요:\n\n{e}")