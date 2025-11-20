import gradio as gr
import os
import json
from docx import Document
from markitdown import MarkItDown
from langchain_text_splitters import MarkdownHeaderTextSplitter, RecursiveCharacterTextSplitter

# ==================== 설정 ====================
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200
HEADERS_TO_SPLIT = [
    ("#", "Header1"),
    ("##", "Header2"),
    ("###", "Header3"),
]

# ==================== 파싱 함수 ====================

def parse_with_python_docx(file_path):
    """python-docx로 Word 문서 파싱"""
    doc = Document(file_path)

    # 단락 추출
    paragraphs = []
    for para in doc.paragraphs:
        if para.text.strip():
            paragraphs.append(para.text)

    full_text = '\n\n'.join(paragraphs)

    # 테이블 추출
    tables_text = []
    for i, table in enumerate(doc.tables):
        table_data = [f"\n[테이블 {i+1}]"]
        for row in table.rows:
            row_data = [cell.text.strip() for cell in row.cells]
            table_data.append(' | '.join(row_data))
        tables_text.append('\n'.join(table_data))

    if tables_text:
        full_text = full_text + '\n\n' + '\n\n'.join(tables_text)

    return full_text


def fix_broken_tables(text):
    """깨진 테이블 복구 - || 패턴을 줄바꿈으로 변경"""
    import re

    # 핵심: ||를 \n|로 교체하여 테이블 행을 구분
    # 예: | A || B || C | -> | A |\n| B |\n| C |
    fixed_text = text.replace('||', '|\n|')

    return fixed_text


def parse_with_markitdown(file_path):
    """MarkItDown으로 문서 파싱 (마크다운 출력)"""
    md = MarkItDown()
    result = md.convert(file_path)

    # 로깅: 처리 전 저장
    log_dir = "logs"
    os.makedirs(log_dir, exist_ok=True)

    filename = os.path.basename(file_path)
    before_path = os.path.join(log_dir, f"{filename}_before_fix.txt")
    after_path = os.path.join(log_dir, f"{filename}_after_fix.txt")

    # 처리 전 저장
    with open(before_path, 'w', encoding='utf-8') as f:
        f.write(result.text_content)
    print(f"[LOG] 처리 전 저장: {before_path}")

    # 테이블 복구 처리
    fixed_text = fix_broken_tables(result.text_content)

    # 처리 후 저장
    with open(after_path, 'w', encoding='utf-8') as f:
        f.write(fixed_text)
    print(f"[LOG] 처리 후 저장: {after_path}")

    return fixed_text


# ==================== 청킹 함수 ====================

def preserve_table_blocks(text):
    """테이블 블록을 보호하기 위해 특수 마커로 치환"""
    lines = text.split('\n')
    result = []
    table_blocks = []
    in_table = False
    current_table = []

    for line in lines:
        stripped = line.strip()

        # 테이블 행 감지
        if stripped.startswith('|') and stripped.endswith('|'):
            if not in_table:
                in_table = True
                current_table = []
            current_table.append(line)
        else:
            # 테이블 종료
            if in_table:
                # 테이블 블록 저장
                table_text = '\n'.join(current_table)
                table_marker = f"<<<TABLE_BLOCK_{len(table_blocks)}>>>"
                table_blocks.append(table_text)
                result.append(table_marker)
                in_table = False
                current_table = []

            result.append(line)

    # 마지막 테이블 처리
    if in_table and current_table:
        table_text = '\n'.join(current_table)
        table_marker = f"<<<TABLE_BLOCK_{len(table_blocks)}>>>"
        table_blocks.append(table_text)
        result.append(table_marker)

    protected_text = '\n'.join(result)
    return protected_text, table_blocks


def restore_table_blocks(text, table_blocks):
    """특수 마커를 원래 테이블로 복원"""
    for i, table in enumerate(table_blocks):
        marker = f"<<<TABLE_BLOCK_{i}>>>"
        text = text.replace(marker, table)
    return text


def chunk_only_markdown(text):
    """마크다운 헤더 기반 청킹 (테이블 보존)"""
    # 테이블 보호
    protected_text, table_blocks = preserve_table_blocks(text)

    markdown_splitter = MarkdownHeaderTextSplitter(
        headers_to_split_on=HEADERS_TO_SPLIT,
        strip_headers=False
    )
    chunks = markdown_splitter.split_text(protected_text)

    # 테이블 복원
    from langchain_core.documents import Document
    restored_chunks = []
    for chunk in chunks:
        if isinstance(chunk, Document):
            restored_content = restore_table_blocks(chunk.page_content, table_blocks)
            restored_chunks.append(Document(page_content=restored_content, metadata=chunk.metadata))
        else:
            restored_content = restore_table_blocks(str(chunk), table_blocks)
            restored_chunks.append(Document(page_content=restored_content))

    return restored_chunks


def chunk_markdown_recursive(text):
    """마크다운 헤더 + Recursive 청킹 (테이블 보존)"""
    # 테이블 보호
    protected_text, table_blocks = preserve_table_blocks(text)

    # 1단계: 헤더 기반
    markdown_splitter = MarkdownHeaderTextSplitter(
        headers_to_split_on=HEADERS_TO_SPLIT,
        strip_headers=False
    )
    md_chunks = markdown_splitter.split_text(protected_text)

    # 2단계: Recursive (테이블 마커는 분리하지 않도록)
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n\n", "\n", " ", ""]
    )
    final_chunks = text_splitter.split_documents(md_chunks)

    # 테이블 복원
    from langchain_core.documents import Document
    restored_chunks = []
    for chunk in final_chunks:
        restored_content = restore_table_blocks(chunk.page_content, table_blocks)
        restored_chunks.append(Document(page_content=restored_content, metadata=chunk.metadata))

    return restored_chunks


def chunk_recursive_only(text):
    """Recursive 청킹만 (테이블 보존)"""
    # 테이블 보호
    protected_text, table_blocks = preserve_table_blocks(text)

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n\n", "\n", ". ", " ", ""]
    )
    chunks = text_splitter.split_text(protected_text)

    # 테이블 복원
    from langchain_core.documents import Document
    restored_chunks = []
    for chunk in chunks:
        restored_content = restore_table_blocks(chunk, table_blocks)
        restored_chunks.append(Document(page_content=restored_content))

    return restored_chunks


# ==================== 출력 포맷팅 ====================

def format_plain_text(chunks):
    """Plain Text 형식으로 출력 (마크다운 문법 그대로)"""
    output = []

    for i, chunk in enumerate(chunks):
        output.append("=" * 80)
        output.append(f"**청크 #{i+1}**")

        # metadata 처리
        metadata = getattr(chunk, 'metadata', {})
        if metadata:
            output.append(f"메타데이터: {metadata}")

        content = getattr(chunk, 'page_content', chunk)
        output.append(f"크기: {len(content)} 글자")
        output.append("-" * 80)
        output.append(content)
        output.append("=" * 80)
        output.append("")

    return "\n".join(output)


def format_markdown(chunks):
    """Markdown 형식으로 출력 (Gradio가 자동 렌더링)"""
    output = []

    for i, chunk in enumerate(chunks):
        output.append("---")
        output.append(f"### 📄 청크 #{i+1}")

        metadata = getattr(chunk, 'metadata', {})
        content = getattr(chunk, 'page_content', chunk)

        output.append(f"**크기:** {len(content)} 글자")

        if metadata:
            meta_str = ", ".join([f"{k}: {v}" for k, v in metadata.items()])
            output.append(f"**메타데이터:** {meta_str}")

        output.append("")
        output.append(content)
        output.append("")

    return "\n".join(output)


# ==================== 메인 처리 함수 ====================

def process_document(file, parser_choice, chunking_choice, output_format):
    """문서 처리 메인 함수 - 청크 생성"""
    if file is None:
        return [], "파일을 업로드해주세요."

    try:
        # 파싱
        if parser_choice == "python_docx":
            text = parse_with_python_docx(file.name)
        else:  # markitdown
            text = parse_with_markitdown(file.name)

        # 청킹
        if chunking_choice == "only markdown":
            chunks = chunk_only_markdown(text)
        elif chunking_choice == "markdown + recursive":
            chunks = chunk_markdown_recursive(text)
        else:  # recursive
            chunks = chunk_recursive_only(text)

        # 청킹 결과 로깅
        log_dir = "logs"
        filename = os.path.basename(file.name)
        chunks_path = os.path.join(log_dir, f"{filename}_{chunking_choice}_chunks.txt")
        with open(chunks_path, 'w', encoding='utf-8') as f:
            for i, chunk in enumerate(chunks):
                content = getattr(chunk, 'page_content', chunk)
                f.write(f"\n{'='*80}\n")
                f.write(f"청크 #{i+1}\n")
                f.write(f"{'='*80}\n")
                f.write(content)
                f.write(f"\n")
        print(f"[LOG] 청킹 결과 저장: {chunks_path}")

        # 선택된 출력 형식으로 출력
        if output_format == "Markdown":
            result = format_markdown(chunks)
        else:
            result = format_plain_text(chunks)

        return chunks, result

    except Exception as e:
        return [], f"오류 발생: {str(e)}"


def update_format(chunks, output_format):
    """출력 형식만 변경"""
    if not chunks:
        return "먼저 문서를 파싱하고 청킹해주세요."

    try:
        if output_format == "Markdown":
            return format_markdown(chunks)
        else:  # Plain Text
            return format_plain_text(chunks)
    except Exception as e:
        return f"포맷 변경 오류: {str(e)}"


def test_table_rendering():
    """테이블 렌더링 테스트"""
    test_markdown = """
# 테이블 렌더링 테스트

## 간단한 테이블

| 모델명 | 점수 | 가격 |
|--------|------|------|
| GPT-5 | 91.2% | $10 |
| Claude 4 | 90.5% | $15 |
| Gemini 2.5 | 89.8% | $1.25 |

## 복잡한 테이블

| 모델명 | 지식 (MMLU) | 추론 (GPQA) | 코딩 (SWE-bench) | 속도 (tokens/sec) | 가격 (Input/Output per 1M) | 최적 활용 분야 |
|--------|-------------|-------------|------------------|-------------------|---------------------------|----------------|
| GPT-5 | 91.2% | 88.4% | 69.1% | 85 | $10 / $40 | 범용, 고급 추론 |
| Claude 4 Opus | 90.5% | 78.2% | 72.5% | 74 | $15 / $75 | 소프트웨어 개발 |
| Gemini 2.5 Pro | 89.8% | 84.0% | 63.8% | 86 | $1.25 / $10 | 균형잡힌 성능/비용 |

## 불릿 포인트

- 첫 번째 항목
- 두 번째 항목
  - 중첩된 항목
- 세 번째 항목

## 코드 블록

```python
def hello():
    print("Hello, World!")
```

**굵은 텍스트**와 *기울임 텍스트*도 테스트
"""
    return test_markdown


# ==================== Gradio UI ====================

with gr.Blocks(title="Word Parser & Chunker") as demo:
    gr.Markdown("# Word 문서 파서 & 청커")
    gr.Markdown("두 가지 다른 설정으로 문서를 파싱하고 청킹한 결과를 비교할 수 있습니다.")

    # 테스트 섹션
    with gr.Accordion("🧪 마크다운 렌더링 테스트", open=False):
        test_button = gr.Button("테이블 렌더링 테스트 실행")
        test_output = gr.Markdown(label="테스트 결과")
        test_button.click(fn=test_table_rendering, outputs=test_output, queue=False)

    # 파일 업로드
    file_input = gr.File(label="DOCX 파일 업로드", file_types=[".docx"])

    with gr.Row():
        # 왼쪽 영역
        with gr.Column():
            gr.Markdown("### 왼쪽 설정")
            parser_left = gr.Dropdown(
                choices=["python_docx", "markitdown"],
                value="python_docx",
                label="파싱 방법"
            )
            chunking_left = gr.Dropdown(
                choices=["only markdown", "markdown + recursive", "recursive"],
                value="recursive",
                label="청킹 방법"
            )
            run_left = gr.Button("🚀 파싱 & 청킹 실행", variant="primary", size="lg")

            gr.Markdown("---")
            gr.Markdown("**출력 형식** (즉시 변경됨)")
            format_left = gr.Radio(
                choices=["Markdown", "Plain Text"],
                value="Plain Text",
                label="",
                show_label=False
            )
            output_left = gr.Markdown(label="결과")
            chunks_left = gr.State([])  # 청크 데이터 저장

        # 오른쪽 영역
        with gr.Column():
            gr.Markdown("### 오른쪽 설정")
            parser_right = gr.Dropdown(
                choices=["python_docx", "markitdown"],
                value="markitdown",
                label="파싱 방법"
            )
            chunking_right = gr.Dropdown(
                choices=["only markdown", "markdown + recursive", "recursive"],
                value="markdown + recursive",
                label="청킹 방법"
            )
            run_right = gr.Button("🚀 파싱 & 청킹 실행", variant="primary", size="lg")

            gr.Markdown("---")
            gr.Markdown("**출력 형식** (즉시 변경됨)")
            format_right = gr.Radio(
                choices=["Markdown", "Plain Text"],
                value="Markdown",
                label="",
                show_label=False
            )
            output_right = gr.Markdown(label="결과")
            chunks_right = gr.State([])  # 청크 데이터 저장

    # 이벤트 핸들러 (큐 없이 직접 실행)
    # 왼쪽: 실행 버튼 - 파싱 & 청킹
    run_left.click(
        fn=process_document,
        inputs=[file_input, parser_left, chunking_left, format_left],
        outputs=[chunks_left, output_left],
        api_name=False,
        queue=False
    )

    # 왼쪽: 출력 형식 변경 - 즉시 반영
    format_left.change(
        fn=update_format,
        inputs=[chunks_left, format_left],
        outputs=output_left,
        api_name=False,
        queue=False
    )

    # 오른쪽: 실행 버튼 - 파싱 & 청킹
    run_right.click(
        fn=process_document,
        inputs=[file_input, parser_right, chunking_right, format_right],
        outputs=[chunks_right, output_right],
        api_name=False,
        queue=False
    )

    # 오른쪽: 출력 형식 변경 - 즉시 반영
    format_right.change(
        fn=update_format,
        inputs=[chunks_right, format_right],
        outputs=output_right,
        api_name=False,
        queue=False
    )

if __name__ == "__main__":
    # Python 3.14 호환성을 위해 큐 비활성화
    demo.launch(server_name="127.0.0.1", server_port=7860, share=False)
