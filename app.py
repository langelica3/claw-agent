from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from openai import OpenAI

app = FastAPI()
client = OpenAI()

html = """
<!DOCTYPE html>
<html>
<body>
<h2>My Agent</h2>
<input id="input" style="width:300px;" />
<button onclick="send()">Send</button>
<p id="output"></p>

<script>
async function send() {
    const text = document.getElementById("input").value;
    const res = await fetch(`/ask?q=${encodeURIComponent(text)}`);
    const data = await res.json();
    document.getElementById("output").innerText = data.answer;
}
</script>
</body>
</html>
"""

@app.get("/", response_class=HTMLResponse)
def home():
    return html

@app.get("/ask")
def ask(q: str):
    response = client.responses.create(
        model="gpt-4.1-mini",
        input=q
    )
    return {"answer": response.output[0].content[0].text}