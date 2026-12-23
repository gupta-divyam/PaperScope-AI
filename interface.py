HTML = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>PaperScope</title>
<style>
:root { --paper:#faf9f5; --ink:#252824; --muted:#64675f; --line:#dcded5; --accent:#315a45; }
* { box-sizing:border-box; }
[hidden] { display:none !important; }
body { margin:0; background:var(--paper); color:var(--ink); font-family:"Geist","Instrument Sans","Avenir Next","Helvetica Neue",Arial,sans-serif; font-size:15px; font-weight:400; line-height:1.55; }
button,input,textarea,select { font:inherit; }
button { cursor:pointer; font-weight:600; border:1px solid transparent; border-radius:5px; }
button:disabled { cursor:wait; opacity:.55; }
button:focus-visible,input:focus-visible,textarea:focus-visible,select:focus-visible,a:focus-visible { outline:2px solid var(--accent); outline-offset:3px; }
h1,h2,h3,p { margin:0; }
h1,h2,h3 { font-weight:600; line-height:1.18; }
h1 { font-size:clamp(2.3rem,4.6vw,4.1rem); letter-spacing:-.065em; }
h2 { font-size:26px; letter-spacing:-.035em; }
h3 { font-size:16px; }
small,.muted { color:var(--muted); }
.mono { font-family:"JetBrains Mono","Geist Mono","SFMono-Regular",Consolas,monospace; font-size:12px; }
header { border-bottom:1px solid var(--line); }
.header-inner { max-width:1240px; margin:auto; padding:23px 38px; display:flex; align-items:center; justify-content:space-between; gap:16px; }
.brand { font-size:23px; letter-spacing:-.055em; font-weight:600; }
.brand span { font-weight:400; }
.header-inner .muted { font-size:13px; }
.shell { max-width:1240px; margin:auto; padding:54px 38px 65px; }
.intro { display:grid; grid-template-columns:1.45fr 1fr; align-items:end; gap:64px; padding-bottom:36px; border-bottom:1px solid var(--line); }
.intro p { color:var(--muted); max-width:320px; font-size:16px; padding-bottom:5px; }
.workspace { display:grid; grid-template-columns:270px minmax(0,1fr); gap:46px; padding-top:34px; }
aside { border-right:1px solid var(--line); padding-right:30px; }
.aside-heading { font-size:17px; margin-bottom:18px; }
.file-name { font-size:15px; overflow-wrap:anywhere; margin-bottom:14px; }
.primary { background:var(--accent); color:#fff; padding:11px 18px; }
.primary:hover { background:#244735; }
.secondary { background:transparent; border-color:var(--line); color:var(--accent); padding:10px 14px; }
.secondary:hover { border-color:var(--accent); }
.full { width:100%; }
#file { display:none; }
.metadata { margin-top:30px; }
.metadata div { display:flex; align-items:center; justify-content:space-between; border-top:1px solid var(--line); padding:12px 0; }
.metadata div:last-child { border-bottom:1px solid var(--line); }
.metadata dt { color:var(--muted); font-size:14px; }
.metadata dd { margin:0; }
.link { color:var(--accent); background:none; padding:0; border:0; text-align:left; font-weight:400; }
.link:hover { text-decoration:underline; }
.clear { margin-top:18px; font-size:13px; }
.empty { min-height:325px; display:flex; flex-direction:column; align-items:flex-start; justify-content:center; border:1px dashed #bfc3b8; padding:40px; border-radius:5px; }
.empty p { color:var(--muted); max-width:360px; margin:12px 0 24px; }

.tabs { display:flex; gap:27px; border-bottom:1px solid var(--line); margin-bottom:29px; overflow:auto; }
.tabs button { background:none; color:var(--muted); border-radius:0; padding:0 0 12px; border:0; border-bottom:2px solid transparent; white-space:nowrap; }
.tabs button[aria-selected="true"] { color:var(--accent); border-bottom-color:var(--accent); }
.section-head { display:flex; justify-content:space-between; align-items:center; gap:15px; margin-bottom:20px; }
.prose { white-space:pre-wrap; overflow-wrap:anywhere; max-width:76ch; line-height:1.78; font-size:16px; }
.summary-section { border-top:1px solid var(--line); padding:21px 0 23px; }
.summary-section h3 { margin-bottom:9px; }
.summary-section p { margin:0; white-space:pre-wrap; overflow-wrap:anywhere; line-height:1.78; max-width:76ch; }
fieldset { border:0; padding:0; margin:0; }
textarea { display:block; width:100%; min-height:112px; resize:vertical; padding:14px; color:var(--ink); border:1px solid #c9cdc2; border-radius:5px; background:#fff; margin:9px 0 12px; }
.answer { margin-top:30px; padding-top:24px; border-top:1px solid var(--line); }
.answer h3 { margin-bottom:12px; }
.reader-controls { display:flex; gap:12px; align-items:center; margin-bottom:23px; }
.reader-controls select { padding:8px 12px; border:1px solid var(--line); border-radius:5px; background:#fff; color:var(--ink); }
.status { padding:12px 0; color:var(--muted); font-size:14px; }
.status.error { color:var(--ink); border-left:2px solid var(--ink); padding-left:12px; margin-top:12px; }
footer { max-width:1240px; margin:auto; padding:20px 38px 32px; font-size:12px; color:var(--muted); }
@media(max-width:780px) {
  .header-inner { padding:18px 22px; }
  .shell { padding:30px 22px 38px; }
  .intro { grid-template-columns:1fr; gap:14px; padding-bottom:23px; }
  .workspace { grid-template-columns:1fr; gap:26px; padding-top:24px; }
  aside { border-right:0; border-bottom:1px solid var(--line); padding:0 0 23px; }
  .empty { padding:28px; min-height:260px; }
  .section-head { align-items:flex-start; flex-wrap:wrap; }
  footer { padding:12px 22px 24px; }
}
</style>
</head>
<body>
<header><div class="header-inner"><div class="brand">Paper<span>Scope</span></div><div class="muted">Research paper analyzer</div></div></header>
<main class="shell">
  <section class="intro"><h1>Understand your<br>research paper.</h1><p>Upload a paper to read its findings, investigate its methodology and ask questions grounded in the document.</p></section>
  <div class="workspace">
    <aside>
      <h2 class="aside-heading">Document</h2>
      <div id="file-name" class="file-name muted">No document selected</div>
      <input id="file" type="file" accept=".pdf,application/pdf" aria-label="Choose PDF">
      <button id="choose" class="primary full" type="button" hidden>Replace PDF</button>
      <p class="status">PDF · up to 25 MB / 250 pages</p>
      <dl id="metadata" class="metadata" hidden>
        <div><dt>Pages</dt><dd class="mono" id="pages-count"></dd></div>
        <div><dt>Words</dt><dd class="mono" id="word-count"></dd></div>
        <div><dt>Size</dt><dd class="mono" id="file-size"></dd></div>
      </dl>
      <button id="clear" class="link clear" hidden>Remove document</button>
    </aside>
    <section aria-label="Analysis workspace">
      <div id="empty" class="empty">
        
        <h2>Start with a paper</h2><p>Choose a text-based PDF to generate a structured overview and explore its contents.</p>
        <button class="primary" id="empty-choose">Choose PDF</button>
      </div>
      <div id="loaded" hidden>
        <nav class="tabs" aria-label="Analysis views" role="tablist">
          <button id="tab-summary" role="tab" aria-selected="true" aria-controls="summary" data-tab="summary">Overview</button>
          <button id="tab-questions" role="tab" aria-selected="false" aria-controls="questions" data-tab="questions">Ask the paper</button>
          <button id="tab-reader" role="tab" aria-selected="false" aria-controls="reader" data-tab="reader">Source text</button>
        </nav>
        <section id="summary" role="tabpanel" aria-labelledby="tab-summary">
          <div class="section-head"><h2>Paper overview</h2><button id="download" class="secondary">Export notes</button></div>
          <div id="summary-text"></div>
        </section>
        <section id="questions" role="tabpanel" aria-labelledby="tab-questions" hidden>
          <div class="section-head"><h2>Ask a question</h2></div>
          <form id="question-form"><fieldset id="question-fields"><label for="question">What would you like to understand?</label><textarea id="question" maxlength="2000" required placeholder="What are the main limitations of the study?"></textarea><button type="submit" class="primary">Find answer</button></fieldset></form>
          <div id="answer-box" class="answer" hidden><h3>Answer</h3><div id="answer-text" class="prose"></div></div>
        </section>
        <section id="reader" role="tabpanel" aria-labelledby="tab-reader" hidden>
          <div class="section-head"><h2>Original text</h2></div>
          <div class="reader-controls"><label for="page">Page</label><select id="page"></select></div>
          <div id="page-text" class="prose"></div>
        </section>
      </div>
      <p id="status" class="status" role="status" aria-live="polite"></p>
    </section>
  </div>
</main>

<script>
const $ = id => document.getElementById(id);
const token = "__TOKEN__";
let doc = null;
let busy = false;
const headers = {"X-PaperScope-Token":token};
async function request(path, options) {
  const response = await fetch(path, {...options, headers:{...headers,...(options?.headers || {})}});
  const result = await response.json();
  if (!response.ok) throw new Error(result.error || "Request failed.");
  return result;
}
function message(text, error=false) {
  $("status").textContent=text;
  $("status").classList.toggle("error",error);
}
function setBusy(value) {
  busy=value;
  for (const id of ["choose","empty-choose","clear","question-fields"]) $(id).disabled=value;
}
function tab(name) {
  for (const id of ["summary","questions","reader"]) {
    $(id).hidden=id!==name;
    $("tab-"+id).setAttribute("aria-selected",String(id===name));
  }
}
document.querySelectorAll("[data-tab]").forEach(button=>button.addEventListener("click",()=>tab(button.dataset.tab)));
function renderSummary(text) {
  const root=$("summary-text");
  root.replaceChildren();
  const labels=/^(Research objective|Methodology|Key findings|Limitations|Conclusion)\s*:?\s*$/i;
  let article=document.createElement("div");
  article.className="summary-section";
  root.append(article);
  let paragraph=document.createElement("p");
  article.append(paragraph);
  for (const line of text.split("\n")) {
    if (labels.test(line.trim())) {
      if (!article.textContent.trim()) article.remove();
      article=document.createElement("section");
      article.className="summary-section";
      const heading=document.createElement("h3");
      heading.textContent=line.trim().replace(/:$/,"");
      paragraph=document.createElement("p");
      article.append(heading,paragraph);
      root.append(article);
    } else {
      paragraph.textContent+=(paragraph.textContent?"\n":"")+line;
    }
  }
}
function renderDocument() {
  $("empty").hidden=!!doc;
  $("loaded").hidden=!doc;
  $("metadata").hidden=!doc;
  $("clear").hidden=!doc;
  $("file-name").textContent=doc?doc.name:"No document selected";
  $("choose").hidden=!doc;
  if (!doc) return;
  $("pages-count").textContent=doc.pages.length;
  $("word-count").textContent=doc.words.toLocaleString();
  $("file-size").textContent=(doc.size/1024/1024).toFixed(2)+" MB";
  renderSummary(doc.summary);
  $("page").replaceChildren();
  doc.pages.forEach((_,i)=>{const option=document.createElement("option");option.value=i;option.textContent=i+1;$("page").append(option);});
  $("page-text").textContent=doc.pages[0] || "No selectable text on this page.";
  $("question").value="";
  $("answer-box").hidden=true;
  tab("summary");
}
for (const id of ["choose","empty-choose"]) $(id).onclick=()=>$("file").click();
$("file").onchange=async()=>{
  const file=$("file").files[0];
  $("file").value="";
  if (!file || busy) return;
  if (!file.name.toLowerCase().endsWith(".pdf") || file.size>25*1024*1024) {message("Choose a PDF under 25 MB.",true);return;}
  setBusy(true);
  message("Reading the PDF and generating its overview…");
  try {
    const previous=doc;
    doc=await request("/api/upload?name="+encodeURIComponent(file.name),{method:"POST",body:file});
    renderDocument();
    if (previous) await request("/api/remove",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({id:previous.id})}).catch(()=>{});
    message("");
  } catch(error) {message(error.message,true);}
  finally {setBusy(false);}
};
$("question-form").onsubmit=async event=>{
  event.preventDefault();
  if(!doc || busy) return;
  const question=$("question").value.trim();
  if(!question) return;
  setBusy(true);message("Reading the evidence…");$("answer-box").hidden=true;
  try {
    const result=await request("/api/ask",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({id:doc.id,question})});
    $("answer-text").textContent=result.answer;
    $("answer-box").hidden=false;message("");
  } catch(error) {message(error.message,true);}
  finally {setBusy(false);}
};
$("page").onchange=()=>{$("page-text").textContent=doc.pages[Number($("page").value)] || "No selectable text on this page.";};
$("clear").onclick=async()=>{
  if(!doc || busy)return;
  setBusy(true);
  try {await request("/api/remove",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({id:doc.id})});doc=null;renderDocument();message("");}
  catch(error){message(error.message,true);}
  finally{setBusy(false);}
};
$("download").onclick=()=>{
  if(!doc)return;
  const url=URL.createObjectURL(new Blob([doc.name+"\n\n"+doc.summary],{type:"text/plain;charset=utf-8"}));
  const a=document.createElement("a");a.href=url;a.download="paper-notes.txt";a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
};
</script>
</body>
</html>"""
