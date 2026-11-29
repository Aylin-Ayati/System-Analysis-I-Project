"""Minimal Euler re-implementation of the Vensim .mdl models in this repo.
Reads the equations from the .mdl text files and simulates them with the
model's own TIME STEP. Used only to regenerate the English figures."""
import re, sys, numpy as np

def load(path):
    txt = open(path, encoding='utf-8').read()
    txt = txt.split('\\\\\\---///')[0]
    txt = txt.replace('{UTF-8}', '').replace('\\\n', ' ')
    defs = {}
    for chunk in txt.split('|'):
        if '~' not in chunk: continue
        head = chunk.split('~')[0].strip()
        head = re.sub(r'\*{5,}.*?\.Control\s*\*{5,}', '', head, flags=re.S).strip()
        if '=' not in head: continue
        name, expr = head.split('=', 1)
        name = name.strip(); expr = re.sub(r'\s+', ' ', expr.strip())
        defs[name] = expr
    return defs

class Model:
    def __init__(self, path, overrides=None):
        d = load(path)
        if overrides: d.update({k: str(v) for k, v in overrides.items()})
        self.ctrl = {k: float(d.pop(k)) for k in ['FINAL TIME', 'INITIAL TIME', 'TIME STEP'] if k in d}
        d.pop('SAVEPER', None)
        self.names = list(d)
        order = sorted(self.names, key=len, reverse=True)
        idx = {n: i for i, n in enumerate(self.names)}
        self.stocks = {}; self.aux = {}
        self.d3 = []
        for n in self.names:
            e = d[n]
            m = re.match(r'INTEG \((.*),([^,]*)\)$', e)
            if m: self.stocks[n] = (m.group(1), m.group(2))
            else: self.aux[n] = e
        def tr(e):
            for n in order:
                e = e.replace(n, 'V[%d]' % idx[n])
            e = re.sub(r'\bTime\b', 't', e)
            e = e.replace('IF THEN ELSE(', 'ITE(').replace(':AND:', ' and ').replace(':OR:', ' or ')
            return e
        self.idx = idx
        self.code = {}
        for n, e in self.aux.items():
            e = tr(e)
            def rep(m):
                self.d3.append((m.group(1), m.group(2))); return 'D3[%d]' % (len(self.d3) - 1)
            e = re.sub(r'DELAY3\(\s*(V\[\d+\])\s*,\s*(V\[\d+\])\s*\)', rep, e)
            self.code[n] = e
        self.scode = {n: (tr(a), tr(b)) for n, (a, b) in self.stocks.items()}
        for n, e in list(self.code.items()) + [(k, v[0] + ' ' + v[1]) for k, v in self.scode.items()]:
            left = re.sub(r'V\[\d+\]|D3\[\d+\]|ITE|MIN|MAX|ZIDZ|PULSE|[0-9.eE+\-*/(),<>=\s t]', '', e)
            if left: print('UNRESOLVED in', n, repr(left), file=sys.stderr)

    def run(self):
        dt = self.ctrl['TIME STEP']; t0 = self.ctrl['INITIAL TIME']; tf = self.ctrl['FINAL TIME']
        N = len(self.names)
        env = dict(MIN=min, MAX=max, ITE=lambda c, a, b: a if c else b,
                   ZIDZ=lambda a, b: 0.0 if b == 0 else a / b,
                   PULSE=lambda s, w: 1.0 if (t >= s - 1e-9 and t < s + max(w, dt) - 1e-9) else 0.0)
        t = t0
        V = [None] * N
        S = {n: None for n in self.stocks}
        D3 = [None] * len(self.d3)
        dstate = [None] * len(self.d3)
        rows = []
        def evaluate():
            memo = {}
            def get(i):
                n = self.names[i]
                if n in self.stocks: return S[n]
                if V[i] is not None and i in memo: return V[i]
                e = self.code[n]
                for dep in re.findall(r'V\[(\d+)\]', e):
                    dep = int(dep)
                    if self.names[dep] not in self.stocks and dep not in memo: get(dep)
                for k in re.findall(r'D3\[(\d+)\]', e):
                    pass
                env['V'] = V; env['t'] = t; env['D3'] = D3
                V[i] = eval(e, env); memo[i] = 1
                return V[i]
            for n in self.stocks: V[self.idx[n]] = S[n]
            for i, n in enumerate(self.names):
                if n in self.aux: get(i)
        # init stocks: init expressions only depend on constants
        def const_eval(expr):
            Vc = [None] * N
            def g(i):
                if Vc[i] is None:
                    e = self.code[self.names[i]]
                    for dep in re.findall(r'V\[(\d+)\]', e): g(int(dep))
                    Vc[i] = eval(e, {**env, 'V': Vc, 't': t0})
                return Vc[i]
            for dep in re.findall(r'V\[(\d+)\]', expr): g(int(dep))
            return eval(expr, {**env, 'V': Vc, 't': t0})
        for n, (a, b) in self.scode.items():
            S[n] = const_eval(b)
        # D3 init: need inputs at t0 ; evaluate with D3 placeholders at 0 then set
        D3[:] = [0.0] * len(self.d3)
        evaluate()
        for k, (inp, dl) in enumerate(self.d3):
            iv = eval(inp, {'V': V}); dv = eval(dl, {'V': V})
            dstate[k] = [iv * dv / 3] * 3
            D3[k] = dstate[k][2] / (dv / 3)
        steps = int(round((tf - t0) / dt))
        for s in range(steps + 1):
            t = t0 + s * dt
            evaluate()
            rows.append([t] + [V[i] for i in range(N)])
            if s == steps: break
            # derivatives
            der = {}
            for n, (a, b) in self.scode.items():
                der[n] = eval(a, {**env, 'V': V, 't': t, 'D3': D3})
            dder = []
            for k, (inp, dl) in enumerate(self.d3):
                iv = eval(inp, {'V': V}); dv = eval(dl, {'V': V}); tau = dv / 3
                s1, s2, s3 = dstate[k]
                dder.append((iv - s1 / tau, s1 / tau - s2 / tau, s2 / tau - s3 / tau))
            for n in S: S[n] += dt * der[n]
            for k, (inp, dl) in enumerate(self.d3):
                dv = eval(dl, {'V': V}); tau = dv / 3
                for j in range(3): dstate[k][j] += dt * dder[k][j]
                D3[k] = dstate[k][2] / tau
        import pandas as pd
        return pd.DataFrame(rows, columns=['Time'] + self.names).set_index('Time')
