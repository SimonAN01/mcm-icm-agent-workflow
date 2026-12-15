"""CUMCM 2023 B Q3. Parallel north-south full lines, planar bottom. No dependencies."""
from math import tan, radians, ceil, log, isclose

NM = 1852
B, L = 4 * NM, 2 * NM
t, s = tan(radians(60)), tan(radians(1.5))
u = s*t
lo, hi = 110 - B*s/2, 110 + B*s/2
eps = 1e-8

def edges(x):
    """Intersect each ray with the bottom by bisection, independently of the ratio formula."""
    tips = []
    for direction in (-1, 1):
        a, b = 0., B
        for _ in range(60):
            offset = (a+b)/2
            if offset/t < lo + (x + direction*offset)*s:
                a = offset
            else:
                b = offset
        tips.append(x + direction*(a+b)/2)
    return tips

def overlap(x, y, wide):
    a,b = edges(x)
    c,d = edges(y)
    return (b-c)/((d-c) if wide else (b-a))

def greedy(n, wide):
    """Maximum reach with n lines; no use of closed-form endpoint or ratio."""
    x = 0.
    for i in range(n):
        low, high = x, 2*B
        for _ in range(48):
            y = (low+high)/2
            ok = edges(y)[0] <= 0 if not i else overlap(x, y, wide) >= .10
            if ok:
                low = y
            else:
                high = y
        x = low
    return edges(x)[1]

def run(wide):
    def ratio(e):
        if wide:
            return (1+u)/(1-u+2*u*e)
        return (1+u-2*u*e)/(1-u)
    first, last = (1+u)*lo, (1-u)*hi
    # A uniform spacing must satisfy both extreme necessary bounds.
    max_first_gap = first*(ratio(.10)-1)/s
    min_last_gap = last*(1-1/ratio(.20))/s
    assert max_first_gap < min_last_gap
    lower = 1 + ceil(log(last/first)/log(ratio(.10)))
    r = (last/first)**(1/(lower-1))
    assert ratio(.20) <= r <= ratio(.10)
    xs = [(first*r**k-lo)/s for k in range(lower)]
    assert all(0 <= x <= B for x in xs)
    assert abs(edges(xs[0])[0]) < eps and abs(edges(xs[-1])[1]-B) < eps
    rates = [overlap(x,y,wide) for x,y in zip(xs, xs[1:])]
    assert all(.10 <= rate <= .20 for rate in rates)
    missing = B-greedy(lower-1,wide)
    assert missing > eps and greedy(lower,wide) >= B-eps
    print('分母', '较宽' if wide else '较窄',
          f'首间距上界 {max_first_gap:.3f} m，末间距下界 {min_last_gap:.3f} m')
    print(f'{lower} 条，{lower*L/NM:g} 海里，水深公比 {r:.10f}，'
          f'重叠率 {min(rates):.5%} 至 {max(rates):.5%}，少一条至少漏 {missing:.3f} m')
    return xs

if __name__ == '__main__':
    # Uniform flat-bottom baseline: mean depth and 15% overlap, first strip touches east.
    x0 = lo*t
    x1 = x0+2*110*t*.85
    print(f'平均深度等距方案第一处漏测宽度 {edges(x1)[0]-edges(x0)[1]:.3f} m')
    xs, other = run(True), run(False)
    assert len(xs) == len(other) and all(isclose(x,y) for x,y in zip(xs,other))
    print('测线距东界/m  东端/m  西端/m  较宽分母重叠率  较窄分母重叠率')
    for i,x in enumerate(xs):
        a,b = edges(x)
        rates = '—  —' if not i else '  '.join(f'{overlap(xs[i-1],x,w):.5%}' for w in (True,False))
        print(f'{x:.6f}  {a:.6f}  {b:.6f}  {rates}')
