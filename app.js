if("serviceWorker" in navigator){window.addEventListener("load",()=>navigator.serviceWorker.register("./sw.js").catch(()=>{}));}
const LEVELS=["ALL","N5","N4","N3","N2","N1"];
let words=[],translations={},level="ALL",visible=60,KANJI=[],GRAMMAR=[],ONOMATOPE=[];
let kanjiLevel="ALL",grammarLevel="ALL",kanjiDeck=[],cardIndex=0,cardBack=false,quizType="vocab",quizItems=[],quizAnswer=0;
const learned=new Set(JSON.parse(localStorage.getItem("nihongo-learned")||"[]")),kanjiLearned=new Set(JSON.parse(localStorage.getItem("nihongo-kanji-learned")||"[]")),grammarLearned=new Set(JSON.parse(localStorage.getItem("nihongo-grammar-learned")||"[]")),onoLearned=new Set(JSON.parse(localStorage.getItem("nihongo-onomatope-learned")||"[]"));
const $=id=>document.getElementById(id),esc=s=>String(s??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const meaningOf=w=>{const v=translations[w.id];return Array.isArray(v)?v.join("; "):String(v??(Array.isArray(w.meanings)?w.meanings.join("; "):w.meanings??"Belum ada terjemahan"));};
function setActive(tab){document.querySelectorAll("#tabs [data-tab]").forEach(b=>b.classList.toggle("active",b.dataset.tab===tab))}
function showTab(t){document.querySelectorAll("main>section").forEach(s=>s.hidden=s.id!==t);setActive(t);if(t==="kanji")renderKanji();if(t==="grammar")renderGrammar();if(t==="onomatope")renderOno();window.scrollTo({top:0,behavior:"smooth"})}
$("tabs").onclick=e=>{const b=e.target.closest("[data-tab]");if(!b)return;if(b.dataset.tab==="quiz"){openQuiz("vocab");return}showTab(b.dataset.tab)};
document.querySelectorAll("[data-go]").forEach(b=>b.onclick=()=>showTab(b.dataset.go));
async function load(){
 const fetchJson=async path=>{const r=await fetch(path);if(!r.ok)throw new Error(path+" ("+r.status+")");return r.json()};
 const results=await Promise.allSettled([
  fetchJson("kanji.json"),fetchJson("grammar.json"),fetchJson("onomatope.json"),
  ...["n5","n4","n3","n2","n1"].map(l=>fetchJson(l+".json"))
 ]);
 const names=["kanji.json","grammar.json","onomatope.json","n5.json","n4.json","n3.json","n2.json","n1.json"];
 const errors=[];
 results.forEach((r,i)=>{
  if(r.status==="rejected"){errors.push(names[i]);return}
  const data=r.value;
  if(i===0)KANJI=Array.isArray(data)?data:[];
  if(i===1)GRAMMAR=Array.isArray(data)?data:[];
  if(i===2)ONOMATOPE=Array.isArray(data)?data:[];
  if(i>=3&&Array.isArray(data))words.push(...data);
 });
 window.NIHONGO_GRAMMAR=GRAMMAR;
 window.NIHONGO_WORDS=words;
 window.dispatchEvent(new Event("nihongo-data-ready"));
 try{const tr=await fetch("translations-id.json");if(tr.ok)translations=await tr.json()}catch(_){}
 $("totalWords").textContent=words.length.toLocaleString("id-ID");
 $("learnedWords").textContent=learned.size;
 $("learnedKanji").textContent=kanjiLearned.size;
 $("learnedGrammar").textContent=grammarLearned.size;
 render();renderKanji();renderGrammar();renderOno();
 const status=errors.length?"Sebagian database gagal dimuat: "+errors.join(", "):"Database berhasil dimuat.";
 $("status").textContent=status;
 if($("grammarCount"))$("grammarCount").textContent=GRAMMAR.length?GRAMMAR.length+" pola":"Materi pola kalimat belum berhasil dimuat.";
 if(errors.length&&$("grammarList")&&!GRAMMAR.length)$("grammarList").innerHTML='<p class="notice">Materi pola kalimat belum dapat dimuat. Periksa koneksi saat membuka aplikasi pertama kali, lalu buka ulang aplikasi.</p>';
}

function openDetail(type,item){$("detailContent").innerHTML=type==="kanji"?'<div class="detail-kicker">KANJI · '+item.level+'</div><div class="detail-kanji">'+esc(item.kanji)+'</div><h2>'+esc(item.meaning)+'</h2><p><b>Cara baca:</b> '+esc(item.reading)+'</p><p><b>Onyomi:</b> '+esc((item.onyomi||[]).join("、"))+'</p><p><b>Kunyomi:</b> '+esc((item.kunyomi||[]).join("、"))+'</p><h3>Contoh penggunaan</h3><ul>'+(item.examples||[]).map(x=>'<li><b>'+esc(x.word)+'</b>（'+esc(x.reading)+'） — '+esc(x.meaning)+'</li>').join("")+'</ul><button class="learn '+(kanjiLearned.has(item.kanji)?"done":"")+'" data-detail-kanji="'+esc(item.kanji)+'">'+(kanjiLearned.has(item.kanji)?"✓ Sudah dikuasai":"Tandai dikuasai")+'</button>':'<div class="detail-kicker">POLA KALIMAT · '+item.level+'</div><h2>'+esc(item.pattern)+'</h2><p class="detail-meaning">'+esc(item.meaning)+'</p><h3>Rumus</h3><p>'+esc(item.form)+'</p><h3>Cara penggunaan</h3><p>'+esc(item.usage)+'</p><h3>Contoh kalimat</h3><p class="japanese-example">'+esc(item.example)+'</p><p>'+esc(item.reading)+'</p><p><b>Terjemahan:</b> '+esc(item.translation)+'</p><button class="learn '+(grammarLearned.has(item.pattern)?"done":"")+'" data-detail-grammar="'+esc(item.pattern)+'">'+(grammarLearned.has(item.pattern)?"✓ Sudah dikuasai":"Tandai dikuasai")+'</button>';$("detail").hidden=false;["home","vocab","kanji","grammar","onomatope","quizPanel","flashcardPanel"].forEach(id=>$(id).hidden=true);$("backBtn").onclick=()=>showTab(type);$("detailContent").onclick=e=>{const k=e.target.closest("[data-detail-kanji]"),g=e.target.closest("[data-detail-grammar]");if(k){kanjiLearned.add(k.dataset.detailKanji);localStorage.setItem("nihongo-kanji-learned",JSON.stringify([...kanjiLearned]));$("learnedKanji").textContent=kanjiLearned.size;k.textContent="✓ Sudah dikuasai";k.classList.add("done")}if(g){grammarLearned.add(g.dataset.detailGrammar);localStorage.setItem("nihongo-grammar-learned",JSON.stringify([...grammarLearned]));$("learnedGrammar").textContent=grammarLearned.size;g.textContent="✓ Sudah dikuasai";g.classList.add("done")}};window.scrollTo(0,0)}
function openFlashcards(){kanjiDeck=KANJI.filter(k=>kanjiLevel==="ALL"||k.level===kanjiLevel);if(!kanjiDeck.length){alert("Tidak ada kanji pada filter ini.");return}cardIndex=0;cardBack=false;showPanel("flashcardPanel");renderCard()}
function showPanel(id){document.querySelectorAll("main>section").forEach(s=>s.hidden=s.id!==id);setActive("kanji");window.scrollTo(0,0)}
function renderCard(){const k=kanjiDeck[cardIndex];$("cardCount").textContent=(cardIndex+1)+" / "+kanjiDeck.length+" · "+k.level;$("flashcard").classList.toggle("flipped",cardBack);$("flashcardFront").innerHTML='<small>KANJI</small><strong>'+esc(k.kanji)+'</strong><span>Ketuk kartu untuk melihat jawaban</span>';$("flashcardBack").innerHTML='<small>'+k.level+' · ARTI & BACAAN</small><strong>'+esc(k.meaning)+'</strong><span>'+esc(k.reading)+'</span><p>Onyomi: '+esc((k.onyomi||[]).join("、"))+'</p><p>Kunyomi: '+esc((k.kunyomi||[]).join("、"))+'</p>';$("cardMastered").textContent=kanjiLearned.has(k.kanji)?"✓ Sudah dikuasai":"Tandai dikuasai"}
$("flashcard").onclick=()=>{cardBack=!cardBack;renderCard()};$("cardPrev").onclick=()=>{cardIndex=(cardIndex-1+kanjiDeck.length)%kanjiDeck.length;cardBack=false;renderCard()};$("cardNext").onclick=()=>{cardIndex=(cardIndex+1)%kanjiDeck.length;cardBack=false;renderCard()};$("cardMastered").onclick=()=>{const k=kanjiDeck[cardIndex].kanji;kanjiLearned.has(k)?kanjiLearned.delete(k):kanjiLearned.add(k);localStorage.setItem("nihongo-kanji-learned",JSON.stringify([...kanjiLearned]));$("learnedKanji").textContent=kanjiLearned.size;renderCard()};$("startKanjiCards").onclick=openFlashcards;$("closeCards").onclick=()=>showTab("kanji");
function openQuiz(type){quizType=type;let src=type==="kanji"?KANJI:type==="grammar"?GRAMMAR:type==="onomatope"?ONOMATOPE:words;let lev=type==="kanji"?kanjiLevel:type==="grammar"?grammarLevel:"ALL";quizItems=src.filter(x=>lev==="ALL"||x.level===lev);if(quizItems.length<4){alert("Materi belum cukup untuk membuat latihan pilihan ganda.");return}showPanel("quizPanel");$("quizTitle").textContent=type==="kanji"?"Latihan Kanji":type==="grammar"?"Latihan Pola Kalimat":type==="onomatope"?"Latihan Onomatope":"Latihan Kosakata";nextQuestion()}
function questionText(x){return quizType==="kanji"?x.kanji:quizType==="grammar"?x.pattern:quizType==="onomatope"?x.word:x.word}
function answerText(x){return quizType==="kanji"?x.meaning:quizType==="grammar"?x.meaning:quizType==="onomatope"?x.meaning:meaningOf(x)}
function nextQuestion(){const correct=quizItems[Math.floor(Math.random()*quizItems.length)];const distract=quizItems.filter(x=>x!==correct).sort(()=>Math.random()-.5).slice(0,3);const opts=[correct,...distract].sort(()=>Math.random()-.5);quizAnswer=opts.indexOf(correct);$("quizQuestion").innerHTML='<div class="quizq">'+esc(questionText(correct))+'</div><div class="answers">'+opts.map((x,i)=>'<button data-answer="'+i+'">'+esc(answerText(x))+'</button>').join("")+'</div><p id="quizResult"></p><button id="quizNext">Soal berikutnya →</button>';$("quizQuestion").onclick=e=>{const b=e.target.closest("[data-answer]");if(!b||b.disabled)return;const n=+b.dataset.answer;document.querySelectorAll("[data-answer]").forEach((x,i)=>{x.disabled=true;if(i===quizAnswer)x.classList.add("correct");else if(i===n)x.classList.add("wrong")});$("quizResult").textContent=n===quizAnswer?"Benar! よくできました。":"Belum tepat. Jawaban: "+answerText(correct)};$("quizNext").onclick=nextQuestion}
$("closeQuiz").onclick=()=>showTab(quizType==="kanji"?"kanji":quizType==="grammar"?"grammar":quizType==="onomatope"?"onomatope":"vocab");$("quizVocab").onclick=()=>openQuiz("vocab");$("quizKanji").onclick=()=>openQuiz("kanji");$("quizGrammar").onclick=()=>openQuiz("grammar");$("quizOno").onclick=()=>openQuiz("onomatope");


// --- Page-based navigation and lesson detail enhancement ---
const PAGE_SIZE={vocab:30,kanji:30,grammar:20,ono:20};
const currentPage={vocab:1,kanji:1,grammar:1,ono:1};
function pageSlice(items,type){const size=PAGE_SIZE[type],pages=Math.max(1,Math.ceil(items.length/size));currentPage[type]=Math.min(currentPage[type],pages);return {items:items.slice((currentPage[type]-1)*size,currentPage[type]*size),pages,total:items.length};}
function pageNav(id,type,pages){
 const el=$(id);if(!el)return;
 if(pages<=1){el.innerHTML="";return;}
 let start=Math.max(1,currentPage[type]-2),end=Math.min(pages,start+4);start=Math.max(1,end-4);
 el.innerHTML='<button data-page="'+Math.max(1,currentPage[type]-1)+'" '+(currentPage[type]===1?'disabled':'')+'>‹</button>'+
 Array.from({length:end-start+1},(_,i)=>start+i).map(n=>'<button data-page="'+n+'" class="'+(n===currentPage[type]?'active':'')+'">'+n+'</button>').join('')+
 '<button data-page="'+Math.min(pages,currentPage[type]+1)+'" '+(currentPage[type]===pages?'disabled':'')+'>›</button><span>Halaman '+currentPage[type]+' dari '+pages+'</span>';
 el.onclick=e=>{const b=e.target.closest('[data-page]');if(!b||b.disabled)return;currentPage[type]=+b.dataset.page;({vocab:render,kanji:renderKanji,grammar:renderGrammar,ono:renderOno})[type]();const target=$(type==='vocab'?'wordList':type==='kanji'?'kanjiList':type==='grammar'?'grammarList':'onoList');target.scrollIntoView({behavior:'smooth',block:'start'});};
}
function rubyText(markup){
 return esc(markup||"").replace(/\{([^{}|]+)\|([^{}|]+)\}/g,'<ruby>$1<rt>$2</rt></ruby>');
}
function kanaReading(markup){
 return String(markup||"").replace(/\{([^{}|]+)\|([^{}|]+)\}/g,'$2');
}
function render(){
 const a=filteredWords(),p=pageSlice(a,"vocab");$("shownWords").textContent=a.length.toLocaleString("id-ID");
 $("status").textContent="Menampilkan "+(p.total?((currentPage.vocab-1)*PAGE_SIZE.vocab+1):0)+"–"+Math.min(currentPage.vocab*PAGE_SIZE.vocab,p.total)+" dari "+p.total.toLocaleString("id-ID")+" kata.";
 $("wordList").innerHTML=p.items.map((w,i)=>'<article class="word"><button class="item-open vocab-open" data-word="'+esc(w.id)+'"><span class="index">'+((currentPage.vocab-1)*PAGE_SIZE.vocab+i+1)+'.</span><span class="word-main"><span class="word-title"><span class="kanji">'+esc(w.word)+'</span><span class="reading">'+esc(w.reading)+'</span></span><span class="romaji">'+esc(w.romaji||"")+'</span><span class="meaning">'+esc(meaningOf(w))+'</span><span class="meta">'+esc(w.level)+' · '+esc((w.pos||[]).join(", "))+'</span></span></button><button class="learn '+(learned.has(w.id)?"done":"")+'" data-id="'+esc(w.id)+'">'+(learned.has(w.id)?"✓ Dikuasai":"+ Kuasai")+'</button></article>').join("")||"<p>Tidak ditemukan.</p>";
 const more=$("moreBtn");if(more)more.hidden=true;pageNav("vocabPages","vocab",p.pages);
}
function renderKanji(){
 const q=$("kanjiSearch").value.toLowerCase(),a=KANJI.filter(k=>(kanjiLevel==="ALL"||k.level===kanjiLevel)&&(k.kanji+k.reading+k.meaning).toLowerCase().includes(q)),p=pageSlice(a,"kanji");
 $("kanjiCount").textContent=p.total+" kanji";$("kanjiList").innerHTML=p.items.map((k,i)=>'<article class="list-item"><button class="item-open" data-kanji="'+KANJI.indexOf(k)+'"><span class="index">'+((currentPage.kanji-1)*PAGE_SIZE.kanji+i+1)+'.</span><strong class="big-kanji">'+esc(k.kanji)+'</strong><span><b>'+esc(k.meaning)+'</b><small>'+esc(k.reading)+' · '+k.level+'</small></span></button><button class="learn '+(kanjiLearned.has(k.kanji)?"done":"")+'" data-kanji-mark="'+esc(k.kanji)+'">'+(kanjiLearned.has(k.kanji)?"✓ Dikuasai":"+ Kuasai")+'</button></article>').join("")||"<p>Tidak ditemukan.</p>";pageNav("kanjiPages","kanji",p.pages);
}
function renderGrammar(){
 const q=$("grammarSearch").value.toLowerCase(),a=GRAMMAR.filter(g=>(grammarLevel==="ALL"||g.level===grammarLevel)&&(g.pattern+g.meaning+g.level+g.usage).toLowerCase().includes(q)),p=pageSlice(a,"grammar");
 $("grammarCount").textContent=p.total+" pola";$("grammarList").innerHTML=p.items.map((g,i)=>'<article class="list-item"><button class="item-open" data-grammar="'+GRAMMAR.indexOf(g)+'"><span class="index">'+((currentPage.grammar-1)*PAGE_SIZE.grammar+i+1)+'.</span><span><b>'+esc(g.pattern)+'</b><small>'+g.level+' · '+esc(g.meaning)+'</small></span></button><button class="learn '+(grammarLearned.has(g.pattern)?"done":"")+'" data-grammar-mark="'+esc(g.pattern)+'">'+(grammarLearned.has(g.pattern)?"✓ Dikuasai":"+ Kuasai")+'</button></article>').join("")||"<p>Tidak ditemukan.</p>";pageNav("grammarPages","grammar",p.pages);
}
function renderOno(){
 const q=$("onoSearch").value.toLowerCase(),a=ONOMATOPE.filter(x=>(x.word+x.reading+x.romaji+x.meaning+x.type).toLowerCase().includes(q)),p=pageSlice(a,"ono");
 $("onoCount").textContent=p.total+" ungkapan";$("onoList").innerHTML=p.items.map((x,i)=>'<article class="list-item"><button class="item-open ono-open" data-ono-open="'+ONOMATOPE.indexOf(x)+'"><span class="index">'+((currentPage.ono-1)*PAGE_SIZE.ono+i+1)+'.</span><span class="ono-main"><b class="ono-word">'+esc(x.word)+'</b><small>'+esc(x.reading)+' · '+esc(x.type)+'</small><span>'+esc(x.meaning)+'</span></span></button><button class="learn '+(onoLearned.has(x.word)?"done":"")+'" data-ono="'+esc(x.word)+'">'+(onoLearned.has(x.word)?"✓ Dikuasai":"+ Kuasai")+'</button></article>').join("")||"<p>Tidak ditemukan.</p>";pageNav("onoPages","ono",p.pages);
}
function openDetail(type,item){
 let body="";
 if(type==="kanji"){
  body='<div class="detail-kicker">KANJI · '+esc(item.level)+'</div><div class="detail-kanji">'+esc(item.kanji)+'</div><h2>'+esc(item.meaning)+'</h2><p><b>Cara baca:</b> '+esc(item.reading)+'</p><p><b>Onyomi:</b> '+esc((item.onyomi||[]).join("、"))+'</p><p><b>Kunyomi:</b> '+esc((item.kunyomi||[]).join("、"))+'</p><h3>Contoh penggunaan</h3><ul>'+(item.examples||[]).map(x=>'<li><b>'+esc(x.word)+'</b>（'+esc(x.reading)+'） — '+esc(x.meaning)+'</li>').join("")+'</ul><button class="learn '+(kanjiLearned.has(item.kanji)?"done":"")+'" data-detail-kanji="'+esc(item.kanji)+'">'+(kanjiLearned.has(item.kanji)?"✓ Sudah dikuasai":"Tandai dikuasai")+'</button>';
 }else if(type==="grammar"){
  const examples=item.examples&&item.examples.length?item.examples:[{ja:item.example,furigana:item.exampleReading,en:item.translation}];
  body='<div class="detail-kicker">POLA KALIMAT · '+esc(item.level)+'</div><h2>'+esc(item.pattern)+'</h2><p class="detail-meaning">'+esc(item.meaning)+'</p><h3>Rumus pembentukan</h3><p>'+esc(item.form)+'</p><h3>Cara penggunaan</h3><p>'+esc(item.usage)+'</p><h3>Contoh kalimat dan cara baca</h3>'+examples.map((x,i)=>{const f=x.furigana||item.exampleReading||x.ja||item.example;return '<article class="example-card"><small>CONTOH '+(i+1)+'</small><p class="japanese-example">'+rubyText(f)+'</p><p class="kana-reading"><b>Cara baca (hiragana):</b> '+esc(kanaReading(f))+'</p><p><b>Terjemahan:</b> '+esc(x.en||x.translation||item.translation||"")+'</p></article>'}).join("")+'<button class="learn '+(grammarLearned.has(item.pattern)?"done":"")+'" data-detail-grammar="'+esc(item.pattern)+'">'+(grammarLearned.has(item.pattern)?"✓ Sudah dikuasai":"Tandai dikuasai")+'</button>';
 }else if(type==="vocab"){
  body='<div class="detail-kicker">KOSAKATA · '+esc(item.level)+'</div><div class="detail-kanji">'+esc(item.word)+'</div><h2>'+esc(meaningOf(item))+'</h2><p><b>Cara baca:</b> '+esc(item.reading||"")+'</p><p><b>Romaji:</b> '+esc(item.romaji||"")+'</p><p><b>Kategori:</b> '+esc((item.pos||[]).join(", "))+'</p><button class="learn '+(learned.has(item.id)?"done":"")+'" data-detail-vocab="'+esc(item.id)+'">'+(learned.has(item.id)?"✓ Sudah dikuasai":"Tandai dikuasai")+'</button>';
 }else{
  const ofuri=onoFurigana(item.example||"");body='<div class="detail-kicker">ONOMATOPE · '+esc(item.type)+'</div><div class="detail-kanji">'+esc(item.word)+'</div><h2>'+esc(item.meaning)+'</h2><p><b>Cara baca:</b> '+esc(item.reading)+'</p><p><b>Romaji:</b> '+esc(item.romaji||"")+'</p><h3>Contoh kalimat</h3><p class="japanese-example">'+ofuri.ruby+'</p><p><b>Cara baca kalimat:</b> '+esc(ofuri.kana)+'</p><p><b>Terjemahan:</b> '+esc(item.translation||"")+'</p><button class="learn '+(onoLearned.has(item.word)?"done":"")+'" data-detail-ono="'+esc(item.word)+'">'+(onoLearned.has(item.word)?"✓ Sudah dikuasai":"Tandai dikuasai")+'</button>';
 }
 $("detailContent").innerHTML=body;$("detail").hidden=false;
 ["home","vocab","kanji","grammar","onomatope","quizPanel","flashcardPanel"].forEach(id=>$(id).hidden=true);
 $("backBtn").onclick=()=>showTab(type==="vocab"?"vocab":type==="ono"?"onomatope":type);
 $("detailContent").onclick=e=>{
  const pairs=[["data-detail-kanji",kanjiLearned,"nihongo-kanji-learned","learnedKanji"],["data-detail-grammar",grammarLearned,"nihongo-grammar-learned","learnedGrammar"],["data-detail-vocab",learned,"nihongo-learned","learnedWords"],["data-detail-ono",onoLearned,"nihongo-onomatope-learned",null]];
  for(const [attr,set,key,counter] of pairs){const b=e.target.closest("["+attr+"]");if(!b)continue;const v=b.getAttribute(attr);set.has(v)?set.delete(v):set.add(v);localStorage.setItem(key,JSON.stringify([...set]));if(counter)$(counter).textContent=set.size;b.classList.toggle("done",set.has(v));b.textContent=set.has(v)?"✓ Sudah dikuasai":"Tandai dikuasai";}
 };
 window.scrollTo({top:0,behavior:"instant"});
}
$("wordList").onclick=e=>{const mark=e.target.closest("[data-id]");if(mark){const id=mark.dataset.id;learned.has(id)?learned.delete(id):learned.add(id);localStorage.setItem("nihongo-learned",JSON.stringify([...learned]));$("learnedWords").textContent=learned.size;render();return;}const b=e.target.closest("[data-word]");if(b){const item=words.find(w=>String(w.id)===b.dataset.word);if(item)openDetail("vocab",item)}};
$("kanjiList").onclick=e=>{const m=e.target.closest("[data-kanji-mark]");if(m){const k=m.dataset.kanjiMark;kanjiLearned.has(k)?kanjiLearned.delete(k):kanjiLearned.add(k);localStorage.setItem("nihongo-kanji-learned",JSON.stringify([...kanjiLearned]));$("learnedKanji").textContent=kanjiLearned.size;renderKanji();return;}const b=e.target.closest("[data-kanji]");if(b)openDetail("kanji",KANJI[+b.dataset.kanji]);};
$("grammarList").onclick=e=>{const m=e.target.closest("[data-grammar-mark]");if(m){const k=m.dataset.grammarMark;grammarLearned.has(k)?grammarLearned.delete(k):grammarLearned.add(k);localStorage.setItem("nihongo-grammar-learned",JSON.stringify([...grammarLearned]));$("learnedGrammar").textContent=grammarLearned.size;renderGrammar();return;}const b=e.target.closest("[data-grammar]");if(b)openDetail("grammar",GRAMMAR[+b.dataset.grammar]);};
$("onoList").onclick=e=>{const m=e.target.closest("[data-ono]");if(m){const k=m.dataset.ono;onoLearned.has(k)?onoLearned.delete(k):onoLearned.add(k);localStorage.setItem("nihongo-onomatope-learned",JSON.stringify([...onoLearned]));renderOno();return;}const b=e.target.closest("[data-ono-open]");if(b)openDetail("ono",ONOMATOPE[+b.dataset.onoOpen]);};
$("search").oninput=()=>{currentPage.vocab=1;render()};$("filter").onchange=()=>{currentPage.vocab=1;render()};
$("kanjiSearch").oninput=()=>{currentPage.kanji=1;renderKanji()};$("grammarSearch").oninput=()=>{currentPage.grammar=1;renderGrammar()};$("onoSearch").oninput=()=>{currentPage.ono=1;renderOno()};
document.querySelectorAll("#levels [data-level]").forEach(b=>b.addEventListener("click",()=>{currentPage.vocab=1}));
document.querySelectorAll("#kanjiLevels [data-level]").forEach(b=>b.addEventListener("click",()=>{currentPage.kanji=1}));
document.querySelectorAll("#grammarLevels [data-level]").forEach(b=>b.addEventListener("click",()=>{currentPage.grammar=1}));


// Ensure category changes reset their page before rendering.
$("levels").onclick=e=>{const b=e.target.closest("[data-level]");if(!b)return;level=b.dataset.level;currentPage.vocab=1;document.querySelectorAll("#levels [data-level]").forEach(x=>x.classList.toggle("active",x===b));render();};
$("kanjiLevels").onclick=e=>{const b=e.target.closest("[data-level]");if(!b)return;kanjiLevel=b.dataset.level;currentPage.kanji=1;levelButtons("kanjiLevels",kanjiLevel);renderKanji();};
$("grammarLevels").onclick=e=>{const b=e.target.closest("[data-level]");if(!b)return;grammarLevel=b.dataset.level;currentPage.grammar=1;levelButtons("grammarLevels",grammarLevel);renderGrammar();};
// Detail is a dedicated reading screen: hide dashboard chrome and keep the detail panel scrollable.
const originalShowTab=showTab;
showTab=function(t){document.body.classList.remove("detail-mode");originalShowTab(t);};
const originalOpenDetail=openDetail;
openDetail=function(type,item){document.body.classList.add("detail-mode");originalOpenDetail(type,item);};

load();
