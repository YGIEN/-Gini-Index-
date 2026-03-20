# 🏠 주택 자산 양극화 지수 대시보드

국토교통부 공시가격 데이터를 바탕으로 지역별 자산 양극화 정도(지니계수)를 시각화하는 웹 서비스입니다.

## 🚀 배포 방법 (Streamlit Cloud 기준)

이 프로젝트를 웹사이트로 배포하려면 다음 단계를 따르세요.

### 1. GitHub 저장소 생성 및 업로드
1. [GitHub](https://github.com/)에 새로운 저장소(Repository)를 생성합니다.
2. 아래 파일들을 GitHub 저장소에 업로드합니다.
   - `app.py`
   - `requirements.txt`
   - `data/` 폴더 전체 (안에 `housing_sample.csv` 포함)

### 2. Streamlit Cloud 연결
1. [Streamlit Cloud](https://share.streamlit.io/)에 접속하여 GitHub 계정으로 로그인합니다.
2. **'New app'** 버튼을 클릭합니다.
3. 방금 만든 GitHub 저장소, 브랜치(main), 메인 파일(`app.py`)을 선택합니다.
4. **'Deploy!'** 버튼을 클릭하면 배포가 완료됩니다!

## 🛠 사용된 기술
- Python 3.12
- Streamlit
- Pandas & NumPy
- Plotly (시각화)
