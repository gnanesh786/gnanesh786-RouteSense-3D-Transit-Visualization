"""Original Bengaluru artwork (drawn in code) and the auto-rickshaw cursor."""


import base64

MOTION = """.metro{animation:metro 14s linear infinite}.auto{animation:road 11s linear infinite}
.citybus{animation:road 17s linear 4s infinite backwards}
@keyframes metro{from{transform:translateX(-210px)}to{transform:translateX(1210px)}}
@keyframes road{from{transform:translateX(-90px)}to{transform:translateX(1210px)}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}"""


def _auto():
    return ('<path d="M4 30V14Q8 2 24 2H34Q44 4 48 18L56 24V30Z" fill="#2f9e5b"/>'
            '<path d="M8 13Q12 3 24 3H34Q42 5 45 13Z" fill="#f6c945"/>'
            '<path d="M12 15H24V24H12ZM28 15H40L45 24H28Z" fill="#0f1226"/>'
            '<circle cx="15" cy="31" r="6" fill="#05060d" stroke="#a9b1d6" stroke-width="2"/>'
            '<circle cx="47" cy="31" r="6" fill="#05060d" stroke="#a9b1d6" stroke-width="2"/>')


def _tree(x, size, color):
    return (f'<g transform="translate({x} 176) scale({size})"><path d="M-3 0L-2 -26L-16 -42M2 0V-30L14 -46" '
            f'stroke="#6b4f3a" stroke-width="5" fill="none"/><g fill="{color}"><circle cx="-18" cy="-46" r="17"/>'
            '<circle cx="2" cy="-56" r="21"/><circle cx="21" cy="-46" r="16"/></g></g>')


def banner():
    """The skyline as an <img> tag (Streamlit removes inline SVG)."""
    columns = "".join(f'<rect x="{x}" y="112" width="6" height="42"/>' for x in range(196, 470, 17))
    windows = "".join(f'<rect x="{x}" y="{y}" width="5" height="7"/>'
                      for x in range(902, 1180, 22) for y in range(92, 150, 18) if (x * y) % 3)
    arches = "".join(f'<path d="M{x} 164V132Q{x + 11} 112 {x + 22} 132V164"/>' for x in range(590, 766, 25))
    coaches = "".join(f'<rect x="{x}" y="46" width="62" height="20" rx="5" fill="#8b5cf6"/>'
                      f'<path d="M{x + 8} 51h12v9h-12zM{x + 26} 51h12v9h-12zM{x + 44} 51h10v9h-10z" fill="#e0e7ff"/>'
                      for x in (0, 66, 132))
    pillars = "".join(f'<rect x="{x}" y="70" width="7" height="106"/>' for x in range(40, 1200, 150))
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 210">
<style>{MOTION}</style>
<rect width="1200" height="210" rx="14" fill="#171b38"/>
<circle cx="110" cy="38" r="17" fill="#f5e6b8"/>
<g fill="#222749"><path d="M0 176V120h50V96h34v80zM800 176V70h40v106zM850 176V104h34v72zM892 176V78h130v98zM1034 176V64h58v112zM1102 176V82h94v94z"/></g>
<g fill="#f5c969" opacity=".55">{windows}</g>
<g fill="#323a6b" opacity=".6">{pillars}</g><rect y="68" width="1200" height="5" fill="#3b4378"/>
<g class="metro">{coaches}</g>
<g fill="#d9c7a3"><rect x="180" y="154" width="304" height="22"/>{columns}<rect x="188" y="102" width="290" height="11"/>
<path d="M296 102V82h72v20zM304 82Q332 38 360 82zM198 102Q211 82 224 102zM440 102Q453 82 466 102z"/>
<rect x="330" y="46" width="4" height="18"/></g>
<g fill="#5ccfe6" fill-opacity=".14" stroke="#9fe3f2" stroke-width="2">{arches}
<path d="M640 126V104Q678 64 716 104V126"/><path d="M678 84V68"/></g>
{_tree(150, 1, "#2f7d55")}{_tree(535, 1.1, "#e76f9c")}{_tree(790, .9, "#e8643c")}{_tree(1160, 1.1, "#2f7d55")}
<rect y="176" width="1200" height="34" fill="#0a0c1a"/><path d="M0 193H1200" stroke="#f5c969" stroke-width="2" stroke-dasharray="18 16"/>
<g class="auto"><g transform="translate(0 163)">{_auto()}</g></g>
<g class="citybus"><rect y="164" width="84" height="30" rx="6" fill="#2563eb"/><path d="M8 170h14v11H8zm20 0h14v11H28zm20 0h14v11H48zm20 0h10v11H68z" fill="#dbeafe"/>
<circle cx="18" cy="194" r="6" fill="#05060d"/><circle cx="66" cy="194" r="6" fill="#05060d"/></g>
</svg>'''
    data = base64.b64encode(svg.encode()).decode()
    return (f'<img class="blr" width="100%" src="data:image/svg+xml;base64,{data}" '
            'alt="Bengaluru skyline with Vidhana Soudha, Lalbagh Glass House, metro and auto-rickshaw">')


def cursor():
    """A small auto follows the pointer and drops flower petals."""
    icon = f'<svg width="46" height="31" viewBox="0 0 60 40">{_auto()}</svg>'.replace("<", "\\x3c")
    return f'''<script>
(() => {{
  if (window.blrCursor || !matchMedia("(pointer: fine)").matches ||
      matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  window.blrCursor = true;
  const auto = document.createElement("div");
  auto.id = "blr-auto";
  auto.innerHTML = '{icon}';
  auto.style.cssText = "position:fixed;left:0;top:0;z-index:999999;pointer-events:none;opacity:0";
  document.body.appendChild(auto);
  let tx = 0, ty = 0, x = 0, y = 0, face = 1, last = 0;
  addEventListener("mousemove", e => {{
    tx = e.clientX + 18; ty = e.clientY + 16; auto.style.opacity = 1;
    if (e.movementX) face = e.movementX > 0 ? 1 : -1;
    if (performance.now() - last < 70) return;
    last = performance.now();
    const p = document.createElement("div");
    p.style.cssText = `position:fixed;left:${{e.clientX}}px;top:${{e.clientY}}px;width:9px;height:9px;pointer-events:none;`
      + `z-index:999998;border-radius:9px 0 9px 0;background:${{Math.random() < .5 ? "#e76f9c" : "#f5c969"}}`;
    document.body.appendChild(p);
    p.animate([{{opacity: .95, transform: "none"}},
               {{opacity: 0, transform: `translate(${{Math.random() * 30 - 15}}px,34px) rotate(220deg)`}}],
              850).onfinish = () => p.remove();
  }});
  (function step() {{
    x += (tx - x) * .16; y += (ty - y) * .16;
    auto.style.transform = `translate(${{x}}px,${{y + Math.sin(performance.now() / 90)}}px) scaleX(${{face}})`;
    requestAnimationFrame(step);
  }})();
}})();
</script>'''
