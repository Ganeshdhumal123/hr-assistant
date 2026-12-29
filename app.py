"""Web page: upload a PDF, turn it into Markdown, ask questions.  Run:  python app.py"""
import io
import json
import os
import re
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

from pypdf import PdfReader

from assistant import answer
from assistant.chunking import split_sections
from assistant.qa import load_handbook

FOLDER = Path(__file__).parent / "uploads"
HEADING = re.compile(r"\d+\.\d+\s+[A-Z].{0,70}[^.,:;]$")  # like "4.2 Earned leave"


def pdf_to_markdown(data):
    """Numbered lines become section headings. Without any, each page is a section."""
    pages = [page.extract_text() or "" for page in PdfReader(io.BytesIO(data)).pages]
    if not "".join(pages).strip():
        raise ValueError("No text found. A scanned PDF (photos of pages) does not work.")
    lines = [line.strip() for page in pages for line in page.splitlines()]
    if any(HEADING.match(line) for line in lines):
        return "\n".join(f"### {line}" if HEADING.match(line) else line for line in lines)
    return "\n\n".join(f"### 1.{n} Page {n}\n{text}" for n, text in enumerate(pages, 1) if text.strip())


def upload(data):
    markdown = pdf_to_markdown(data)
    FOLDER.mkdir(exist_ok=True)
    path = FOLDER / "document.md"
    path.write_text(markdown, encoding="utf-8")
    os.environ["HANDBOOK_PATH"] = str(path)  # the assistant now reads this file
    return {"sections": len(split_sections(markdown))}


def ask(data):
    result = answer(str(json.loads(data)["question"])[:500])
    result["source"] = ""
    if result["section"]:
        for section in split_sections(load_handbook()):
            if section["section"] == result["section"]:
                result["source"] = section["text"]
    return result


PAGE = """<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>Ask your document</title>
<style>
:root{color-scheme:dark;--bg:#0a0e12;--panel:#10161d;--line:#27313b;--ink:#eef3f6;--dim:#98a4ad;--go:#4ed58a}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 system-ui,sans-serif;display:grid;grid-template-columns:260px 1fr 320px;height:100vh}
aside{background:var(--panel);border:solid var(--line);border-width:0 1px;padding:22px;overflow:auto}
main{display:flex;flex-direction:column;min-height:0;padding:20px}
h1{font-size:28px;line-height:1.15}
li{margin:8px 0;color:var(--dim)}
#chat{flex:1;overflow:auto}
.msg{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:14px;margin-bottom:12px;white-space:pre-wrap;overflow-wrap:anywhere}
.me{margin-left:20%;border-color:var(--go)}
form{display:flex;gap:8px}
input,button{font:inherit;color:inherit;background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:14px}
#q{flex:1;min-width:0}
button{background:var(--go);color:#062012;font-weight:700;cursor:pointer}
input[type=file]{width:100%}
#source{white-space:pre-wrap;overflow-wrap:anywhere;color:var(--dim)}
@media(max-width:850px){body{display:block;height:auto}#chat{min-height:50vh}}
</style></head><body>
<aside><h1>Document<br>Q&amp;A</h1>
<p>Upload a PDF, then ask. Answers come only from the document.</p>
<input type="file" id="file" accept=".pdf" aria-label="Upload a PDF"><p id="status">Using the HR handbook.</p>
<ol><li>PDF to Markdown</li><li>Split into sections</li><li>Search</li><li>Model answers</li><li>Check the answer</li></ol></aside>
<main><div id="chat" aria-live="polite"><div class="msg">How can I help? Ask a question about the document.</div></div>
<form id="form"><input id="q" placeholder="Ask a question..." aria-label="Your question" required><button id="send">Ask</button></form></main>
<aside><h2>Source</h2><p id="section">No question yet.</p><div id="source"></div></aside>
<script>
const $ = (id) => document.getElementById(id);
function say(text, name) {
  const box = document.createElement("div");
  box.className = "msg " + name;
  box.textContent = text;
  $("chat").appendChild(box);
  box.scrollIntoView();
  return box;
}
async function post(url, body) {
  const response = await fetch(url, { method: "POST", body });
  const result = await response.json();
  if (!response.ok) throw new Error(result.error);
  return result;
}
function busy(on) { $("send").disabled = on; $("file").disabled = on; }
$("file").onchange = async () => {
  if (!$("file").files[0]) return;
  busy(true);
  $("status").textContent = "Reading the PDF...";
  try {
    const result = await post("/upload", $("file").files[0]);
    $("status").textContent = "Ready: " + result.sections + " sections.";
    $("chat").textContent = "";
    $("section").textContent = "No question yet.";
    $("source").textContent = "";
  } catch (error) { $("status").textContent = error.message; }
  busy(false);
};
$("form").onsubmit = async (event) => {
  event.preventDefault();
  const question = $("q").value.trim();
  if (!question || $("send").disabled) return;
  busy(true);
  $("q").value = "";
  say(question, "me");
  const reply = say("Searching...", "");
  try {
    const result = await post("/ask", JSON.stringify({ question }));
    reply.textContent = result.answer;
    $("section").textContent = result.section || "No section";
    $("source").textContent = result.source;
  } catch (error) { reply.textContent = error.message; }
  busy(false);
};
</script></body></html>"""


class Handler(BaseHTTPRequestHandler):
    def reply(self, status, content, kind="application/json"):
        data = content.encode("utf-8", "replace")
        self.send_response(status)
        self.send_header("Content-Type", f"{kind}; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        self.reply(200, PAGE, "text/html")

    def do_POST(self):
        try:
            data = self.rfile.read(int(self.headers["Content-Length"]))
            action = upload if self.path == "/upload" else ask
            self.reply(200, json.dumps(action(data)))
        except Exception as error:
            self.reply(500, json.dumps({"error": f"Failed: {error}"}))


if __name__ == "__main__":
    print("Open http://127.0.0.1:8000  (Ctrl+C to stop)")
    HTTPServer(("127.0.0.1", 8000), Handler).serve_forever()
