
import html
import subprocess
import sys
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent

command = [
    sys.executable,
    "-m",
    "rag_pipeline.test_multilingual_answer_generation"
]

print("Running multilingual answer generation test...")

result = subprocess.run(
    command,
    cwd=PROJECT_DIR,
    capture_output=True,
    text=True,
    encoding="utf-8",
    errors="replace"
)

output = result.stdout + "\n" + result.stderr

html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Multilingual Smart Farming Assistant Demo</title>
<style>
body {{
    font-family: "Nirmala UI", "Noto Sans", sans-serif;
    max-width: 1100px;
    margin: 35px auto;
    padding: 20px;
    background: #f5f7fa;
    color: #202938;
}}
h1 {{ color: #176b45; }}
pre {{
    background: white;
    padding: 25px;
    border-radius: 10px;
    border: 1px solid #ddd;
    white-space: pre-wrap;
    overflow-wrap: anywhere;
    font-family: "Nirmala UI", "Noto Sans", sans-serif;
    font-size: 18px;
    line-height: 2;
}}
.status {{
    padding: 12px;
    background: #e2f5e9;
    border-radius: 8px;
}}
</style>
</head>
<body>
<h1>AI-Driven Smart Farming Assistant</h1>
<h2>Multilingual Answer Generation Test</h2>
<p class="status">Test exit code: {result.returncode}</p>
<pre>{html.escape(output)}</pre>
</body>
</html>
"""

output_file = PROJECT_DIR / "multilingual_demo.html"
output_file.write_text(html_content, encoding="utf-8")

print("HTML report created successfully.")
print(f"Report location: {output_file}")
