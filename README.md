# Word Parser & Chunker

Word 문서를 파싱하고 청킹하여 비교할 수 있는 Gradio 기반 웹 애플리케이션입니다.

## 주요 기능

### 📄 파싱 방법
- **python-docx**: Python-docx 라이브러리를 사용한 기본 파싱
- **markitdown**: MarkItDown 라이브러리를 사용한 마크다운 변환

### ✂️ 청킹 전략
- **only markdown**: 마크다운 헤더 기반 청킹 (헤더 단위로 분할)
- **markdown + recursive**: 헤더 기반 청킹 후 재귀적 문자 분할
- **recursive**: 재귀적 문자 분할만 사용

### 🎯 특별 기능
- **테이블 보존**: 청킹 과정에서 마크다운 테이블이 분할되지 않도록 보호
- **양쪽 비교**: 두 가지 다른 설정으로 동시에 처리하여 결과 비교
- **실시간 포맷 전환**: Markdown 렌더링 ↔ Plain Text 즉시 전환
- **테이블 렌더링 테스트**: 내장된 테스트 기능으로 렌더링 확인

## 설치 방법

### 1. Python 가상환경 생성
```bash
python -m venv venv
```

### 2. 가상환경 활성화
```bash
# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

### 3. 패키지 설치
```bash
pip install -r requirements.txt
```

## 사용 방법

### 애플리케이션 실행
```bash
python app.py
```

브라우저에서 `http://127.0.0.1:7860` 접속

### 기본 워크플로우

1. **파일 업로드**: `.docx` 파일을 업로드합니다
2. **파싱 방법 선택**: 왼쪽/오른쪽 각각 파싱 방법을 선택합니다
3. **청킹 전략 선택**: 원하는 청킹 전략을 선택합니다
4. **실행**: 각 영역의 실행 버튼을 클릭합니다
5. **결과 확인**: Markdown 또는 Plain Text 형식으로 결과를 확인합니다
6. **포맷 전환**: 언제든지 출력 형식을 변경할 수 있습니다

## 파라미터 설정

```python
CHUNK_SIZE = 1000        # 청크 최대 크기 (글자 수)
CHUNK_OVERLAP = 200      # 청크 간 중복 크기
HEADERS_TO_SPLIT = [
    ("#", "Header1"),    # H1 헤더
    ("##", "Header2"),   # H2 헤더
    ("###", "Header3"),  # H3 헤더
]
```

## 기술 스택

- **Gradio**: 웹 UI 프레임워크
- **python-docx**: Word 문서 파싱
- **MarkItDown**: 마크다운 변환
- **LangChain**: 텍스트 청킹
  - MarkdownHeaderTextSplitter
  - RecursiveCharacterTextSplitter

## 주요 알고리즘

### 테이블 보존 메커니즘

청킹 과정에서 마크다운 테이블이 분할되지 않도록 다음과 같은 방식으로 처리합니다:

1. **보호 단계**: 테이블을 특수 마커(`<<<TABLE_BLOCK_N>>>`)로 치환
2. **청킹 단계**: 마커가 포함된 텍스트를 청킹
3. **복원 단계**: 각 청크에서 마커를 원래 테이블로 복원

이를 통해 테이블이 항상 하나의 청크에 온전히 포함되도록 보장합니다.

## 로깅

애플리케이션은 디버깅을 위해 `logs/` 디렉토리에 다음 파일들을 생성합니다:

- `{filename}_before_fix.txt`: 테이블 복구 전 파싱 결과
- `{filename}_after_fix.txt`: 테이블 복구 후 파싱 결과
- `{filename}_{chunking_choice}_chunks.txt`: 청킹 결과

## Python 3.14 호환성

Python 3.14에서 Gradio의 queue 시스템과 호환성 문제가 있어 모든 이벤트 핸들러에 `queue=False` 옵션을 적용했습니다.

## 라이센스

MIT License

## 기여

이슈와 풀 리퀘스트를 환영합니다!
