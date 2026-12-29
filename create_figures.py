"""Generate five SVG figures from the tracked experiment summaries (standard library only)."""
from pathlib import Path
import csv

ROOT = Path(__file__).resolve().parent
FIGURES = ROOT / "figures"
RESULTS = ROOT / "results"
FIGURES.mkdir(exist_ok=True)

C = {"navy":"#17365D","blue":"#2878B8","red":"#D94B4B","yellow":"#F2C94C",
     "teal":"#279A91","orange":"#E58B32","green":"#39865A","grey":"#748291",
     "light":"#EEF3F7","dark":"#263746"}

def wrap(title, body, width=1200, height=600):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}" role="img" aria-labelledby="t d">'
            f'<title id="t">{title}</title><desc id="d">{title}</desc>'
            f'<rect width="100%" height="100%" fill="#fff"/>'
            f'<style>text{{font-family:Arial,Helvetica,sans-serif}}.heading{{font-size:25px;font-weight:700;fill:{C["navy"]}}}.small{{font-size:14px;fill:{C["grey"]}}}</style>'
            f'{body}</svg>')

def board():
    grid = [[0]*7 for _ in range(6)]
    moves = [(3,1),(2,2),(4,1),(3,2),(4,1),(2,2),(5,1),(1,2),(3,1),(4,2),(5,1),(2,2)]
    for col, player in moves:
        for row in range(5,-1,-1):
            if grid[row][col] == 0:
                grid[row][col] = player
                break
    body = f'<text x="265" y="50" text-anchor="middle" class="heading">Connect Four board</text><rect x="35" y="75" width="460" height="395" rx="18" fill="{C["blue"]}" stroke="{C["navy"]}" stroke-width="4"/>'
    for r in range(6):
        for c in range(7):
            value = grid[r][c]
            fill = C["red"] if value == 1 else C["yellow"] if value == 2 else "#fff"
            body += f'<circle cx="{80+c*62}" cy="{120+r*62}" r="24" fill="{fill}" stroke="{C["dark"]}" stroke-width="2"/>'
    return body

def game_tree():
    b = board()
    b += f'<path d="M510 270 L575 270 M560 255 L578 270 L560 285" fill="none" stroke="{C["blue"]}" stroke-width="6"/>'
    b += '<text x="875" y="50" text-anchor="middle" class="heading">Minimax game tree</text>'
    b += f'<circle cx="875" cy="120" r="30" fill="{C["blue"]}"/><text x="875" y="126" text-anchor="middle" fill="#fff" font-weight="700">MAX</text>'
    for x in (695,875,1055):
        b += f'<line x1="875" y1="150" x2="{x}" y2="275" stroke="{C["grey"]}" stroke-width="3"/><circle cx="{x}" cy="305" r="28" fill="{C["orange"]}"/><text x="{x}" y="311" text-anchor="middle" fill="#fff" font-weight="700">MIN</text>'
        for lx in (x-60,x,x+60):
            b += f'<line x1="{x}" y1="333" x2="{lx}" y2="455" stroke="{C["grey"]}" stroke-width="2"/><circle cx="{lx}" cy="480" r="21" fill="{C["green"]}"/>'
    b += '<text x="875" y="550" text-anchor="middle" class="small">MAX maximizes the backed-up value; MIN models an optimal opponent.</text>'
    return wrap("Connect Four board and Minimax game tree",b,1200,590)

def sample_board():
    return wrap("Illustrative Connect Four board position",board(),530,500)

def heuristic_chart():
    with (RESULTS/"heuristic_summary.csv").open(encoding="utf-8",newline="") as f:
        rows = list(csv.DictReader(f))
    b = '<text x="600" y="50" text-anchor="middle" class="heading">Aggregate heuristic performance</text>'
    colors = [C["red"],C["teal"],C["green"],C["orange"]]
    for i,row in enumerate(rows):
        y=125+i*108
        val=float(row["score_percentage"])
        width=720*val/75
        b += f'<text x="200" y="{y+40}" text-anchor="end" font-size="22" font-weight="700" fill="{C["navy"]}">{row["heuristic"]}</text>'
        b += f'<rect x="240" y="{y}" width="720" height="62" rx="10" fill="{C["light"]}"/><rect x="240" y="{y}" width="{width:.1f}" height="62" rx="10" fill="{colors[i]}"/>'
        b += f'<text x="{255+width:.1f}" y="{y+40}" font-size="20" font-weight="700" fill="{C["dark"]}">{val:.2f}%</text>'
    b += '<text x="600" y="555" text-anchor="middle" class="small">Score = 100 × (wins + 0.5 × draws) / games; 300 games per heuristic.</text>'
    return wrap("Aggregate performance of four heuristics",b,1200,600)

def pairwise_chart():
    with (RESULTS/"pairwise_summary.csv").open(encoding="utf-8",newline="") as f:
        rows=list(csv.DictReader(f))
    b='<text x="600" y="45" text-anchor="middle" class="heading">Pairwise AI tournament results</text>'
    for i,row in enumerate(rows):
        first,second=row["pair"].split("_vs_")
        a=int(row[f"{first}_wins"]); d=int(row["draws"]); c=int(row[f"{second}_wins"])
        y=100+i*78
        wa,wd,wc=760*a/100,760*d/100,760*c/100
        b+=f'<text x="285" y="{y+28}" text-anchor="end" font-size="18" font-weight="700" fill="{C["navy"]}">{first} vs {second}</text>'
        b+=f'<rect x="320" y="{y}" width="{wa}" height="42" rx="5" fill="{C["blue"]}"/><rect x="{320+wa}" y="{y}" width="{wd}" height="42" fill="#B9C4CE"/><rect x="{320+wa+wd}" y="{y}" width="{wc}" height="42" rx="5" fill="{C["orange"]}"/>'
        for x,val,color in ((320+wa/2,a,"#fff"),(320+wa+wd/2,d,C["dark"]),(320+wa+wd+wc/2,c,"#fff")):
            if val>=8: b+=f'<text x="{x}" y="{y+27}" text-anchor="middle" font-size="14" font-weight="700" fill="{color}">{val}</text>'
    b+=f'<rect x="320" y="575" width="18" height="18" fill="{C["blue"]}"/><text x="345" y="590" class="small">First-listed wins</text><rect x="545" y="575" width="18" height="18" fill="#B9C4CE"/><text x="570" y="590" class="small">Draws</text><rect x="660" y="575" width="18" height="18" fill="{C["orange"]}"/><text x="685" y="590" class="small">Second-listed wins</text>'
    return wrap("Pairwise AI tournament results",b,1200,620)

def pipeline():
    names=["Board state","Generate legal moves","Minimax (MAX/MIN)","Alpha-Beta pruning","H1–H4 evaluation","Select best move"]
    colors=[C["blue"],C["teal"],C["orange"],C["red"],C["green"],C["navy"]]
    b='<text x="600" y="55" text-anchor="middle" class="heading">Minimax with Alpha-Beta search pipeline</text>'
    for i,(name,color) in enumerate(zip(names,colors)):
        x=40+i*195
        b+=f'<rect x="{x}" y="190" width="155" height="115" rx="14" fill="{color}"/><text x="{x+77.5}" y="255" text-anchor="middle" font-size="16" font-weight="700" fill="#fff">{name}</text>'
        if i<5: b+=f'<path d="M{x+160} 248 L{x+187} 248 L{x+178} 239 M{x+187} 248 L{x+178} 257" fill="none" stroke="{C["dark"]}" stroke-width="3"/>'
    b+='<text x="600" y="405" text-anchor="middle" font-size="18" fill="#263746">Repeat recursively until a terminal state or the chosen depth limit.</text><text x="600" y="450" text-anchor="middle" class="small">Alpha-Beta pruning skips branches that cannot change the Minimax decision.</text>'
    return wrap("Connect Four AI search pipeline",b,1200,520)

def main():
    figures={
        "figure_01_game_and_tree.svg":game_tree(),
        "figure_02_sample_game_board.svg":sample_board(),
        "figure_03_heuristic_scores.svg":heuristic_chart(),
        "figure_04_pairwise_results.svg":pairwise_chart(),
        "figure_05_search_pipeline.svg":pipeline(),
    }
    for name,content in figures.items():
        (FIGURES/name).write_text(content,encoding="utf-8")
    print(f"Generated {len(figures)} SVG figures in {FIGURES}")

if __name__=="__main__":
    main()
