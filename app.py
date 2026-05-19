import gradio as gr
from config import create_config, AppConfig
from ai_analyzer import AIAnalyzer
from report_generator import generate_markdown, export_report


def analyze_submission(content: str, provider: str, api_key: str) -> tuple:
    if not content.strip():
        return "请输入事件描述内容", None, None

    if not api_key.strip():
        return "请输入API Key", None, None

    try:
        config = create_config(provider=provider, api_key=api_key.strip())
        analyzer = AIAnalyzer(config)
        result = analyzer.analyze(content.strip())

        md_report = generate_markdown(result)

        txt_path = export_report(result, fmt="txt")
        word_path = export_report(result, fmt="word")

        return md_report, txt_path, word_path
    except Exception as e:
        return f"分析出错：{str(e)}", None, None


def build_ui():
    with gr.Blocks(title="AI辅助投稿分析工具") as app:
        gr.Markdown(
            "# 🔍 AI辅助投稿分析工具\n"
            "粘贴事件描述，AI自动完成分类、摘要和影响评估"
        )

        with gr.Row():
            with gr.Column(scale=2):
                gr.Markdown("### 📝 输入事件描述")
                gr.Markdown(
                    "支持直接粘贴微信/小红书/抖音等平台复制的内容"
                )
                input_text = gr.Textbox(
                    label="事件描述",
                    placeholder="请粘贴或输入事件描述内容...",
                    lines=10,
                    max_lines=20,
                )

                with gr.Row():
                    provider = gr.Dropdown(
                        choices=["deepseek", "qwen", "glm", "kimi"],
                        value="deepseek",
                        label="AI模型",
                    )
                    api_key = gr.Textbox(
                        label="API Key",
                        placeholder="输入你的API Key",
                        type="password",
                        scale=2,
                    )

                analyze_btn = gr.Button(
                    "🚀 开始分析", variant="primary", size="lg"
                )

            with gr.Column(scale=3):
                gr.Markdown("### 📊 分析报告")
                report_output = gr.Markdown(
                    value="*等待分析...*", elem_id="report"
                )
                with gr.Row():
                    txt_file = gr.File(label="📄 导出TXT")
                    word_file = gr.File(label="📝 导出Word")

        analyze_btn.click(
            fn=analyze_submission,
            inputs=[input_text, provider, api_key],
            outputs=[report_output, txt_file, word_file],
        )

    return app


if __name__ == "__main__":
    app = build_ui()
    app.launch(server_name="127.0.0.1", server_port=7862, share=False)
