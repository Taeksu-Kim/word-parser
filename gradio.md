# Gradio GUI 요구사항

## UI 레이아웃

```
┌─────────────────────────────────────────────────────────────┐
│  파일 업로드 영역                                              │
├──────────────────────┬──────────────────────────────────────┤
│   왼쪽 영역           │   오른쪽 영역                          │
│                      │                                      │
│ [파싱 선택 ▼]        │ [파싱 선택 ▼]                         │
│                      │                                      │
│ [청킹 선택 ▼]        │ [청킹 선택 ▼]                         │
│                      │                                      │
│ [실행 버튼]          │ [실행 버튼]                           │
│                      │                                      │
│ [출력 형식]          │ [출력 형식]                           │
│ ◯━━━◉ HTML/Plain    │ ◯━━━◉ HTML/Plain                     │
│                      │                                      │
│ [결과 표시 영역]     │ [결과 표시 영역]                      │
│ (스크롤 가능)        │ (스크롤 가능)                         │
│                      │                                      │
└──────────────────────┴──────────────────────────────────────┘
```

## 기능 명세

### 1. 파일 업로드
- 입력: `.docx` 파일
- 업로드 후 양쪽 영역에서 각각 독립적으로 처리

### 2. 파싱 옵션
- `python_docx`: python-docx 라이브러리 사용
- `markitdown`: MarkItDown 라이브러리 사용 (마크다운 출력)

### 3. 청킹 옵션
- `only markdown`: MarkdownHeaderTextSplitter만 사용 (헤더 기반)
- `markdown + recursive`: MarkdownHeaderTextSplitter → RecursiveCharacterTextSplitter
- `recursive`: RecursiveCharacterTextSplitter만 사용

### 4. 출력 형식
- **HTML**: 마크다운을 HTML로 렌더링 (markitdown 파싱 시)
- **Plain Text**: 텍스트 그대로 표시

### 5. 결과 표시
- 각 청크를 구분선과 함께 표시
- 청크 번호, 메타데이터, 내용 포함
- 스크롤 가능한 영역

## 출력 포맷

### Plain Text
```
========================================
청크 #1
크기: 500 글자
메타데이터: {'Header1': '제목', 'Header2': '소제목'}
----------------------------------------
[청크 내용]
========================================
```

### HTML
```html
<div class="chunk">
  <h4>청크 #1</h4>
  <p><strong>크기:</strong> 500 글자</p>
  <p><strong>메타데이터:</strong> Header1: 제목, Header2: 소제목</p>
  <hr>
  <div class="content">[렌더링된 마크다운/HTML]</div>
</div>
```

## 구현 체크리스트

- [ ] Gradio 인터페이스 생성 (2-column layout)
- [ ] 파일 업로드 컴포넌트
- [ ] 각 영역별 파싱 선택 드롭다운
- [ ] 각 영역별 청킹 선택 드롭다운
- [ ] 각 영역별 실행 버튼
- [ ] 각 영역별 HTML/Plain Text 토글 (Radio 버튼)
- [ ] 결과 표시 영역 (스크롤 가능)
- [ ] python_docx 파싱 함수
- [ ] markitdown 파싱 함수
- [ ] MarkdownHeaderTextSplitter 청킹 함수
- [ ] RecursiveCharacterTextSplitter 청킹 함수
- [ ] 조합별 파이프라인 처리 로직
- [ ] 출력 포맷팅 함수 (Plain Text)
- [ ] 출력 포맷팅 함수 (HTML)

## 파라미터 설정

```python
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200
HEADERS_TO_SPLIT = [
    ("#", "Header1"),
    ("##", "Header2"),
    ("###", "Header3"),
]
```
