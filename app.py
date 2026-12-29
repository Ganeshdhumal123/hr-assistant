"""A small web page for the assistant.  Run:  python app.py   then open http://127.0.0.1:8000"""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer

from assistant import answer

PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Ask the HR handbook</title>
<style>
  :root { color-scheme: light dark; --bg:#eef2f1; --card:#fff; --ink:#14282b; --line:#c4d1cf; --accent:#0d6b63; }
  @media (prefers-color-scheme: dark) {
    :root { --bg:#10201f; --card:#172b2a; --ink:#e4efed; --line:#35504d; --accent:#5cc7ba; }
  }
  body { margin:0; background:var(--bg); color:var(--ink); font:17px/1.55 Georgia, serif; }
  main { max-width:640px; margin:0 auto; padding:32px 16px; }
  h1 { margin:0 0 4px; }
  form { display:flex; gap:8px; margin:20px 0; }
  input, button { font:inherit; padding:10px 12px; border-radius:6px; border:1px solid var(--line); }
  input { flex:1; min-width:0; background:var(--card); color:var(--ink); }
  button { background:var(--accent); color:var(--bg); border-color:var(--accent); cursor:pointer; }
  button:disabled { opacity:.5; }
  article { background:var(--card); border-left:5px solid var(--accent); padding:12px 16px; margin-bottom:12px; }
  article p { margin:4px 0; overflow-wrap:anywhere; }
  .question { font-weight:bold; }
  .section { color:var(--accent); font-size:15px; }
</style>
</head>
<body>
<main>
  <h1>Ask the HR handbook</h1>
  <p>Every answer shows its section, so you can check it.</p>
  <form id="form">
    <input id="question" placeholder="How many days of earned leave do I get?" aria-label="Your question" required autofocus>
    <button id="button">Ask</button>
  </form>
  <div id="answers" aria-live="polite"></div>
</main>
<script>
const form = document.getElementById("form");
const input = document.getElementById("question");
const button = document.getElementById("button");

function line(box, name, text) {
  const p = document.createElement("p");
  p.className = name;
  p.textContent = text;   // textContent: typed text is never run as HTML
  box.appendChild(p);
  return p;
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const question = input.value.trim();
  if (!question) return;
  button.disabled = true;
  const box = document.createElement("article");
  document.getElementById("answers").prepend(box);
  line(box, "question", question);
  const reply = line(box, "answer", "Searching the handbook...");
  try {
    const response = await fetch("/ask", { method: "POST", body: JSON.stringify({ question }) });
    if (!response.ok) throw new Error();
    const result = await response.json();
    reply.textContent = result.answer;
    if (result.section) line(box, "section", "Section " + result.section);
    input.value = "";
  } catch {
    reply.textContent = "Could not get an answer. Check the PowerShell window, then ask again.";
  }
  button.disabled = false;
});
</script>
</body>
</html>"""


class Handler(BaseHTTPRequestHandler):
    def send(self, content, kind):
        data = content.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", f"{kind}; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == "/":
            self.send(PAGE, "text/html")
        else:
            self.send_error(404)

    def do_POST(self):
        try:
            body = self.rfile.read(int(self.headers["Content-Length"]))
            question = str(json.loads(body)["question"])[:500]
            self.send(json.dumps(answer(question)), "application/json")
        except Exception as error:  # show the reason in the terminal
            print("Error:", error)
            self.send_error(500)


if __name__ == "__main__":
    print("Open http://127.0.0.1:8000  (Ctrl+C to stop)")
    HTTPServer(("127.0.0.1", 8000), Handler).serve_forever()