# Word Parser Project

## 목표
문서(Word, PDF 등)를 파싱하여 테이블, 투컬럼 컨텐츠 등을 정확하게 추출

## 환경 설정

### Python 가상환경
```bash
# venv 생성 (Python 3.14)
python -m venv venv

# venv 활성화 (항상 실행 필요)
# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

### 필수 라이브러리
```bash
pip install markitdown jupyter pandas
```

## 프로젝트 구조
```
word_parser/
├── pdf/                # PDF 샘플 데이터
│   ├── 학술논문sample.pdf
│   ├── 계약서sample.pdf
│   └── 보고서sample.pdf
├── docx/               # Word 샘플 데이터
│   ├── 계약서sample.docx
│   └── 보고서sample.docx
├── venv/               # Python 3.14 가상환경
├── word_parse.ipynb    # 문서 파싱 노트북
└── CLAUDE.md           # 프로젝트 문서
```

## 작업 순서
1. markitdown으로 문서 파싱
2. 테이블 구조 분석
3. 투컬럼 레이아웃 처리
4. (향후) 청킹 구현

## 사용법
```bash
# 1. venv 활성화
venv\Scripts\activate

# 2. Jupyter 실행
jupyter notebook

# 3. 노트북에서 작업 시작
```

## 현재 상태
- [x] Python 3.14 가상환경 설정
- [x] 필수 라이브러리 설치 (markitdown, jupyter, pandas)
- [x] word_parse.ipynb 노트북 생성
- [ ] PDF/DOCX 문서 파싱 테스트
- [ ] 테이블 추출 검증
- [ ] 투컬럼 레이아웃 처리
