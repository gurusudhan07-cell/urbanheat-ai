(()=>{const root=document.documentElement;let saved;try{saved=localStorage.getItem("theme")}catch(e){}
root.dataset.theme=saved||(matchMedia("(prefers-color-scheme: light)").matches?"light":"dark");
const L='html[data-theme=light]';
const css=`${L}{color-scheme:light;--bg:#f3f7f5;--panel:#fff;--line:#d3e0da;--text:#10231c;--mute:#4d645b}
${L} body{background:linear-gradient(160deg,#fdf1e7,#f3f7f5 40%,#e6f4ec) fixed!important;color:#10231c}
${L} .c,${L} .card,${L} .top,${L} input,${L} textarea,${L} select,${L} button:not(.on):not(form button){background:#fff!important;border-color:#d3e0da!important;color:#10231c!important}
${L} .c,${L} .card{box-shadow:0 8px 24px #10443014}
${L} a:not(.b):not(.go){color:#0b6b45!important}
${L} .hero{background:linear-gradient(120deg,#d9f2e4,#ffe8d8)}
${L} td,${L} th{border-color:#d3e0da!important}${L} tbody tr:hover{background:#e6f4ec!important}
.fab{position:fixed;right:16px;bottom:calc(16px + env(safe-area-inset-bottom,0px));z-index:3000;display:flex;flex-direction:column;gap:8px}
.fab button{width:44px;height:44px;padding:0;border-radius:50%;border:1px solid #3fbf7f;background:#12243a;color:#fff;cursor:pointer;font-size:19px}
@media print{.fab{display:none}}`;
document.head.insertAdjacentHTML("beforeend",`<style>${css}</style>`);
addEventListener("DOMContentLoaded",()=>{const box=document.createElement("div");box.className="fab";
const make=(label,icon,fn)=>{const b=document.createElement("button");b.type="button";b.title=label;b.setAttribute("aria-label",label);b.textContent=icon;b.onclick=fn;box.append(b)};
make("Switch light or dark theme","◐",()=>{const t=root.dataset.theme=="light"?"dark":"light";root.dataset.theme=t;try{localStorage.setItem("theme",t)}catch(e){}});
make("Back to top","↑",()=>scrollTo({top:0,behavior:"smooth"}));document.body.append(box)})})();
// Visual polish: depth, highlights, grain, motion
(()=>{const ease="cubic-bezier(0.22,1,0.36,1)";
const noise="url(\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='160' height='160'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.8' numOctaves='3' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E\")";
document.head.insertAdjacentHTML("beforeend",`<style>
body::after{content:"";position:fixed;inset:0;z-index:2500;pointer-events:none;opacity:.025;background-image:${noise}}
h1,h2{letter-spacing:-.025em;text-wrap:balance}h1{letter-spacing:-.04em}
html body .c,html body .card{box-shadow:inset 0 1px 0 #ffffff1f,0 1px 2px #0003,0 6px 14px #0002,0 18px 40px #0002}
html body .c:hover,html body .card:hover{box-shadow:inset 0 1px 0 #ffffff33,0 2px 4px #0003,0 12px 24px #0003,0 28px 56px #0003}
html body button,html body .b,html body .go{box-shadow:inset 0 1px 0 #ffffff40,0 1px 2px #0004,0 4px 10px #0002}
.c,.card,button,.b,.go{transition-timing-function:${ease}!important}
.b,.go{transition:transform .25s}.b:hover{transform:translateY(-2px)}
html body button:active,html body .b:active,html body .go:active{transform:scale(.98)}
button.on{background:#3fbf7f!important;color:#06140d!important}
main>section{margin:72px 0}
.progress{position:fixed;top:0;left:0;height:3px;width:100%;background:linear-gradient(90deg,#3fbf7f,#ff7a45);transform-origin:left;transform:scaleX(0);z-index:3000}
@media(prefers-reduced-motion:reduce){*{transition:none!important}}
@media print{body::after,.progress{display:none}}</style>`);
addEventListener("DOMContentLoaded",()=>{const bar=document.createElement("div");bar.className="progress";document.body.append(bar);
const art=document.querySelector(".hero svg"),still=matchMedia("(prefers-reduced-motion:reduce)").matches;let busy=false;
const move=()=>{busy=false;bar.style.transform=`scaleX(${scrollY/Math.max(1,document.documentElement.scrollHeight-innerHeight)})`;if(art&&!still)art.style.translate=`0 ${Math.min(scrollY*.12,50)}px`};
addEventListener("scroll",()=>{if(!busy){busy=true;requestAnimationFrame(move)}},{passive:true});move()})})();
