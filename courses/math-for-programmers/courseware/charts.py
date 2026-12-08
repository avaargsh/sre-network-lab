"""Illustrations computed from the same teaching examples; no plotting dependency."""
import cmath
import html
import math


def chart(title, description, bounds, series, xlabel, ylabel, xticks, yticks, *, bars=False, markers=()):
    """Render a responsive SVG with accessible title and independent axis scales."""
    x0, x1, y0, y1 = bounds
    left, right, top, bottom = 64, 470, 26, 225
    X = lambda x: left+(x-x0)/(x1-x0)*(right-left)
    Y = lambda y: bottom-(y-y0)/(y1-y0)*(bottom-top)
    esc = html.escape
    out = [f'<figure class="chart"><figcaption>{esc(title)}</figcaption>'
           f'<svg viewBox="0 0 500 276" role="img" aria-label="{esc(description,quote=True)}">'
           f'<title>{esc(title)}</title><desc>{esc(description)}</desc>']
    for x, label in xticks:
        out.append(f'<line class="gridline" x1="{X(x):.2f}" y1="{top}" x2="{X(x):.2f}" y2="{bottom}"/>'
                   f'<text x="{X(x):.2f}" y="243" text-anchor="middle">{esc(str(label))}</text>')
    for y, label in yticks:
        out.append(f'<line class="gridline" x1="{left}" y1="{Y(y):.2f}" x2="{right}" y2="{Y(y):.2f}"/>'
                   f'<text x="54" y="{Y(y)+4:.2f}" text-anchor="end">{esc(str(label))}</text>')
    out.append(f'<path class="axis" d="M{left} {top}V{bottom}H{right}"/>')
    out.append(f'<text x="267" y="267" text-anchor="middle">{esc(xlabel)}</text><text x="12" y="15">{esc(ylabel)}</text>')
    colors = ["#176e69", "#a14b27", "#375b99"]
    for index, (name, values) in enumerate(series):
        color = colors[index % len(colors)]
        if bars:
            for x,y in values:
                out.append(f'<rect x="{X(x)-4:.2f}" y="{Y(y):.2f}" width="8" height="{Y(0)-Y(y):.2f}" fill="{color}" rx="2"/>')
        else:
            points = ' '.join(f'{X(x):.2f},{Y(y):.2f}' for x,y in values)
            out.append(f'<polyline points="{points}" stroke="{color}" stroke-width="2.8" fill="none" stroke-linejoin="round" stroke-linecap="round"/>')
    for x, y, label in markers:
        px, py = X(x), Y(y)
        out.append(f'<path d="M{px-5:.2f} {py-5:.2f}l10 10m-10 0l10 -10" stroke="#a14b27" stroke-width="3"/>'
                   f'<text x="{px+8:.2f}" y="{py-8:.2f}">{esc(label)}</text>')
    out.append('</svg><div class="legend">')
    for index, (name, _) in enumerate(series):
        out.append(f'<span><i style="background:{colors[index%len(colors)]}"></i>{esc(name)}</span>')
    out.append(f'</div><p class="chart-desc">{esc(description)}</p></figure>')
    return ''.join(out)


def ticks(values):
    return [(v,f"{v:g}") for v in values]


def visuals(number):
    xs = [i/20 for i in range(201)]
    if number == 1:
        return chart("分段计费函数","前三公里保持 10 元，之后费用以每公里 2 元增长。",
            (0,10,0,26),[("f(x)",[(x,10+2*max(0,x-3)) for x in xs])],
            "距离 (km)","费用",ticks([0,3,5,10]),ticks([0,10,20]))
    if number == 8:
        xs=[i/50 for i in range(251)]
        return chart("导数：曲线与切线","在 x=3 处，曲线 y=x² 与切线 y=6x−9 相切，局部斜率为 6。",
            (0,5,-10,26),[("y=x²",[(x,x*x) for x in xs]),("切线",[(x,6*x-9) for x in xs])],
            "x","y",ticks(range(6)),ticks([-10,0,10,20]))
    if number == 10:
        xs=[i/20 for i in range(101)]
        return chart("电机一阶阶跃响应","归一化转速由 0 趋近 1；惯性使响应无法瞬间完成。",
            (0,5,0,1.1),[("1−exp(−t)",[(x,1-math.exp(-x)) for x in xs]),("目标值",[(0,1),(5,1)])],
            "时间 (s)","转速",ticks(range(6)),ticks([0,.25,.5,.75,1]))
    if number == 15:
        result=[]
        for lr in [.1,.6,1.1]:
            x=0.0
            trace=[(0,x)]
            for n in range(1,11):
                x-=2*lr*(x-3)
                trace.append((n,x))
            result.append((f"η={lr}",trace))
        return chart("学习率决定迭代轨迹","目标最优点 x=3。η=0.1 或 0.6 收敛，η=1.1 振荡并发散。",
            (0,10,-17,21),result,"迭代步","x",ticks([0,2,4,6,8,10]),ticks([-15,-5,3,10,20]))
    if number == 16:
        return chart("正频率幅值谱","32 点整周期样本中，bin 3 和 bin 7 分别具有幅值 1 与 0.5。",
            (0,16,0,1.1),[("单边幅值",[(k,1 if k==3 else .5 if k==7 else 0) for k in range(1,16)])],
            "频率 bin","幅值",ticks([0,3,7,12,16]),ticks([0,.5,1]),bars=True)
    if number == 17:
        points=[(-2+i/50,1/(1+1j*10**(-2+i/50))) for i in range(201)]
        labels=[(i,str(10**i)) for i in range(-2,3)]
        magnitude=chart("Bode 幅频图","频率越高，幅值衰减越明显；ω=1 rad/s 对应约 −3 dB。",
            (-2,2,-42,2),[("幅值",[(p,20*math.log10(abs(g))) for p,g in points])],
            "ω (rad/s, log)","dB",labels,ticks([-40,-20,0]))
        phase=chart("Bode 相频图","相位随频率增加从 0° 向 −90° 逼近，ω=1 时为 −45°。",
            (-2,2,-95,5),[("相位",[(p,math.degrees(cmath.phase(g))) for p,g in points])],
            "ω (rad/s, log)","°",labels,ticks([-90,-45,0]))
        nyquist=chart("Nyquist 频率轨迹","同一 G(jω) 的复数轨迹。正频率在实轴下方，负频率关于实轴对称；一阶系统轨迹远离 −1。",
            (-1.2,1.2,-.6,.6),[("正频率",[(g.real,g.imag) for p,g in points]),("负频率",[(g.real,-g.imag) for p,g in points])],
            "Re","Im",ticks([-1,0,.5,1]),ticks([-.5,0,.5]),markers=[(-1,0,"−1")])
        return '<div class="chart-group">'+magnitude+phase+nyquist+'</div>'
    return ""
