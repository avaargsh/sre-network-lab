"""Additional computed visual explanations for lessons without charts."""
import math
from charts import chart, ticks


def extra_visuals(n):
    if n==2:
        from fractions import Fraction
        values=[]
        for bits in range(1,13):
            p=2**bits
            values.append((bits,float(Fraction(p//10,p))))
        return chart("0.1 的二进制截断近似","逐位增加二进制小数位数，截断值趋向 0.1；这不是 binary64 的实际舍入过程。",
            (1,12,0,.11),[("截断",values),("目标 0.1",[(1,.1),(12,.1)])],
            "二进制小数位数","值",ticks([1,4,8,12]),ticks([0,.025,.05,.075,.1]))
    if n==3:
        xs=[1+i/100 for i in range(101)]
        return chart("零点与异号区间","连续曲线 f(x)=x²−2 穿过水平零线，根位于 [1,2]；端点异号只是存在性条件。",
            (1,2,-1.1,2.1),[("f(x)",[(x,x*x-2) for x in xs]),("零线",[(1,0),(2,0)])],
            "x","f(x)",ticks([1,1.25,1.5,1.75,2]),ticks([-1,0,1,2]),markers=[(math.sqrt(2),0,"√2")])
    if n==4:
        values=[(i,2**i) for i in range(11)]
        return chart("指数增长与折半步骤","2ⁿ 从 1 增至 1024；反向看即不断折半。横轴为翻倍次数。",
            (0,10,0,1050),[("2ⁿ",values)],"n","N",ticks([0,2,4,6,8,10]),ticks([0,256,512,768,1024]))
    if n in (5,6,12):
        # Equal physical axis scales: geometry must not be visually distorted.
        if n==5:
            circle=" ".join(f"{250+75*math.cos(i*math.pi/60):.2f},{132-75*math.sin(i*math.pi/60):.2f}" for i in range(121))
            content=f'<polyline points="{circle}" fill="none" stroke="#176e69" stroke-width="2"/>'
            content+='<line x1="250" y1="132" x2="303.03" y2="78.97" stroke="#a14b27" stroke-width="3"/><path d="M303.03 78.97V132H250" fill="none" stroke="#849a97" stroke-dasharray="4 4"/><text x="310" y="77">θ=45°</text><text x="260" y="151">cosθ</text><text x="310" y="112">sinθ</text>'
            title="单位圆与坐标投影"; desc="圆半径为 1；45° 时两个投影相等。"
        elif n==6:
            content='<path d="M250 132L295 72" stroke="#176e69" stroke-width="3"/><circle cx="295" cy="72" r="4" fill="#176e69"/><text x="300" y="65">z=(3,4)</text><path d="M250 132L190 87" stroke="#a14b27" stroke-width="3"/><circle cx="190" cy="87" r="4" fill="#a14b27"/><text x="105" y="80">jz=(−4,3)</text><path d="M250 132L295 192" stroke="#375b99" stroke-width="3"/><circle cx="295" cy="192" r="4" fill="#375b99"/><text x="302" y="200">z̄=(3,−4)</text>'
            title="复平面上的旋转与共轭";desc="乘 j 逆时针旋转 90°；共轭关于实轴反射，长度保持 5。"
        else:
            content='<path d="M250 132L280 102" stroke="#176e69" stroke-width="5"/><path d="M250 132L340 42" stroke="#a14b27" stroke-width="2"/><circle cx="280" cy="102" r="4" fill="#176e69"/><circle cx="340" cy="42" r="4" fill="#a14b27"/><text x="285" y="105">v</text><text x="345" y="40">Av=3v</text><path d="M250 132L280 162" stroke="#375b99" stroke-width="3"/><circle cx="280" cy="162" r="4" fill="#375b99"/><text x="285" y="177">Av=v</text>'
            title="两个特征方向";desc="矩阵 [[2,1],[1,2]] 将 (1,1) 放大三倍，保持 (1,−1) 不变。"
        return f'<figure class="chart"><figcaption>{title}</figcaption><svg viewBox="0 0 500 276" role="img" aria-label="{desc}"><title>{title}</title><path d="M55 132H445M250 20V245" stroke="#849a97" fill="none"/><text x="452" y="136">x</text><text x="255" y="18">y</text>{content}</svg><p class="chart-desc">{desc}</p></figure>'
    if n==7:
        return chart("振荡也可以收敛","(−1)ⁿ/n 在零的两侧振荡，幅度趋于零，收敛不要求单调。",
            (1,20,-1.1,1.1),[("aₙ",[(i,(-1)**i/i) for i in range(1,21)]),("L=0",[(1,0),(20,0)])],
            "n","aₙ",ticks([1,5,10,15,20]),ticks([-1,-.5,0,.5,1]))
    if n==9:
        xs=[i/20 for i in range(61)]
        stairs=[]
        for i in range(6):
            a,b=i*.5,(i+1)*.5
            height=2*(a+b)/2
            stairs.extend([(a,height),(b,height)])
        return chart("中点矩形的累计","v(t)=2t；六段中点矩形面积和为 9，速度与时间相乘得到位移。",
            (0,3,0,6.5),[("速度",[(x,2*x) for x in xs]),("中点高度",stairs)],"t (s)","v",ticks(range(4)),ticks([0,2,4,6]))
    if n==11:
        return '<figure class="chart"><figcaption>矩阵乘向量：逐行点积</figcaption><svg viewBox="0 0 500 276" role="img" aria-label="两行权重分别与输入二和一做点积，得到四与十"><title>矩阵形状</title><rect x="35" y="55" width="122" height="68" rx="4" fill="#edf5f1" stroke="#176e69"/><rect x="35" y="130" width="122" height="68" rx="4" fill="#edf5f1" stroke="#176e69"/><text x="68" y="94">1   2</text><text x="68" y="168">3   4</text><text x="175" y="130">×</text><rect x="200" y="55" width="52" height="143" rx="4" fill="#f6ece7" stroke="#a14b27"/><text x="222" y="94">2</text><text x="222" y="168">1</text><text x="270" y="130">=</text><text x="305" y="94">1×2+2×1=4</text><text x="305" y="168">3×2+4×1=10</text><text x="35" y="225">A: 2×2</text><text x="200" y="225">x: 2×1</text><text x="305" y="225">Ax: 2×1</text></svg><p class="chart-desc">矩阵的每一行对应一个输出，列数与输入维度一致。</p></figure>'
    if n==13:
        return chart("告警中的真故障与误报","假设 10,000 次观测，期望有 95 个真告警、495 个误报；后验约 16.1%。",
            (0,3,0,550),[("告警数",[(1,95),(2,495)])],"分类","期望计数",[(1,"真告警"),(2,"误报")],ticks([0,100,300,500]),bars=True)
    if n==14:
        return chart("尾部样本影响均值","前五个样本约 10–14 ms，第六个 1000 ms；中位数仍为 12.5 ms。",
            (.5,6.5,0,1050),[("延迟",list(enumerate([10,11,12,13,14,1000],1)))],"样本","ms",ticks(range(1,7)),ticks([0,250,500,750,1000]),bars=True)
    if n==18:
        return chart("线性模型与留出点","四个训练点来自 y=2x+1，x=4,5 为同规则合成留出点；不代表真实泛化。",
            (0,5,0,12),[("模型 y=2x+1",[(0,1),(5,11)])],"x","y",ticks(range(6)),ticks([0,3,6,9,12]),markers=[(x,2*x+1,"train" if x<4 else "holdout") for x in range(6)])
    return ""
