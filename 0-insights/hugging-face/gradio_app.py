import gradio as gr
from text_summarizer import TextProcessor
import json
import asyncio

processor = TextProcessor()


async def process_file_stream(file_obj, max_length=130, min_length=50):
    if file_obj is None:
        yield gr.update(value="❌ No file provided.")
        return

    try:
        with open(file_obj.name, "r", encoding="utf-8") as f:
            text = f.read()
    except Exception as e:
        yield gr.update(value=f"❌ Error reading file: {str(e)}")
        return

    all_cards = ""  # נאגר כאן כל הפלט המצטבר

    async for item in processor.process_text_stream(text, max_length, min_length):
        obj = json.loads(item)
        card = (
            f"---\n"
            f"### 📝 Original\n{obj['original']}\n\n"
            f"### ✂️ Summary (EN)\n{obj['summary_en']}\n\n"
            f"### 🌍 תרגום לעברית\n{obj['summary_he']}\n"
        )
        all_cards += card + "\n\n"
        yield all_cards


# Build UI
with gr.Blocks(
    title="Text Summarizer & Translator",
    css="""
        .gradio-container {
            max-width: 850px;
            margin: auto;
        }
    """,
) as demo:
    gr.Markdown(
        "## 📄 Upload .txt file and get paragraph-wise summaries in English & Hebrew"
    )

    with gr.Column():
        file_input = gr.File(label="Upload .txt File", file_types=[".txt"])
        with gr.Column():
            max_length = gr.Slider(30, 200, value=130, label="Max Summary Length")
            min_length = gr.Slider(10, 100, value=50, label="Min Summary Length")
        submit_btn = gr.Button("🚀 Start Processing")

    output_area = gr.Markdown(label="Streamed Output")

    submit_btn.click(
        fn=process_file_stream,
        inputs=[file_input, max_length, min_length],
        outputs=output_area,
        show_progress=True,
    )

demo.launch()
