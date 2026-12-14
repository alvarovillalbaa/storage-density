"""Independent fixed-P Gibbs minimization in three liquid component amounts."""
from decimal import Context, Decimal as D, ROUND_HALF_EVEN, localcontext
from fractions import Fraction as F
import importlib.util
from pathlib import Path

R = D('8.31446261815324')


def context():
    return Context(prec=110, rounding=ROUND_HALF_EVEN)


p = Path(__file__).resolve().parent.parent / 'phase-witness-v1/reference.py'
spec = importlib.util.spec_from_file_location('flash_frozen_reference', p)
ref = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ref)


class Jet:
    def __init__(self, value, gradient=None, hessian=None):
        self.v = D(value)
        self.d = list(gradient) if gradient is not None else [D(0)] * 4
        self.h = [list(row) for row in hessian] if hessian is not None else [[D(0)] * 4 for _ in range(4)]

    def __add__(self, other):
        b = jet(other)
        return Jet(self.v + b.v, [a + c for a, c in zip(self.d, b.d)],
                   [[self.h[i][j] + b.h[i][j] for j in range(4)] for i in range(4)])

    __radd__ = __add__

    def __neg__(self):
        return Jet(-self.v, [-v for v in self.d], [[-v for v in row] for row in self.h])

    def __sub__(self, other):
        return self + -jet(other)

    def __rsub__(self, other):
        return jet(other) + -self

    def __mul__(self, other):
        b = jet(other)
        return Jet(self.v * b.v, [a * b.v + c * self.v for a, c in zip(self.d, b.d)],
                   [[self.h[i][j] * b.v + b.h[i][j] * self.v + self.d[i] * b.d[j] + b.d[i] * self.d[j]
                     for j in range(4)] for i in range(4)])

    __rmul__ = __mul__

    def unary(self, value, first, second):
        return Jet(value, [first * v for v in self.d],
                   [[first * self.h[i][j] + second * self.d[i] * self.d[j] for j in range(4)] for i in range(4)])

    def inverse(self):
        return self.unary(1 / self.v, -1 / self.v ** 2, 2 / self.v ** 3)

    def __truediv__(self, other):
        return self * jet(other).inverse()

    def __rtruediv__(self, other):
        return jet(other) * self.inverse()

    def ln(self):
        return self.unary(self.v.ln(), 1 / self.v, -1 / self.v ** 2)


def jet(value):
    return value if isinstance(value, Jet) else Jet(value)


def variable(value, index):
    d = [D(0)] * 4
    d[index] = D(1)
    return Jet(value, d)


def dec(value):
    value = F(value)
    return D(value.numerator) / D(value.denominator)


def phase(T, P, n, card, kij, dense):
    N = sum(n)
    q = [v / N for v in n]
    roots, a, b = ref.volume_roots(T, P, q, card, kij)
    stable = [v for v in roots if -R * T / (v - b) ** 2 + a * (2 * v + 2 * b) / (v*v + 2*b*v - b*b) ** 2 < 0]
    v = stable[0] if dense else stable[-1]
    V = N * v
    nj = [variable(value, i) for i, value in enumerate(n)]
    vj = variable(V, 3)
    total = sum((value * ((value / vj).ln() - 1) for value in nj), jet(0)) + ref.h.ares(T, vj, nj, card, kij) / (R * T)
    if total.h[3][3] <= 0:
        raise ArithmeticError('mechanically unstable volume')
    H = [[total.h[i][j] - total.h[i][3] * total.h[3][j] / total.h[3][3] for j in range(3)] for i in range(3)]
    mu = [value + (R * T / P).ln() for value in total.d[:3]]
    G = total.v + P * V / (R * T) + N * (R * T / P).ln()
    return {'G': G, 'mu': mu, 'H': H, 'Z': P * v / (R * T), 'v': v}


def cholesky(H):
    L = [[D(0)] * len(H) for _ in H]
    for i in range(len(H)):
        for j in range(i + 1):
            value = H[i][j] - sum((L[i][k] * L[j][k] for k in range(j)), D(0))
            if i == j:
                if value <= 0:
                    raise ArithmeticError('nonpositive local Gibbs curvature')
                L[i][j] = value.sqrt()
            else:
                L[i][j] = value / L[j][j]
    return L


def direction(H, gradient):
    L = cholesky(H)
    y = []
    for i in range(3):
        y.append((-gradient[i] - sum((L[i][j] * y[j] for j in range(i)), D(0))) / L[i][i])
    x = [D(0)] * 3
    for i in reversed(range(3)):
        x[i] = (y[i] - sum((L[j][i] * x[j] for j in range(i + 1, 3)), D(0))) / L[i][i]
    return x


def objective(T, P, z, liquid, card, kij):
    L = phase(T, P, liquid, card, kij, True)
    V = phase(T, P, [a - b for a, b in zip(z, liquid)], card, kij, False)
    gradient = [a - b for a, b in zip(L['mu'], V['mu'])]
    H = [[L['H'][i][j] + V['H'][i][j] for j in range(3)] for i in range(3)]
    return L['G'] + V['G'], gradient, H, L, V


def minimize(T, P, composition, card, kij):
    with localcontext(context()):
        T, P = D(T), D(P)
        q = list(map(F, composition))
        if len(q) != 3 or min(q) <= 0 or sum(q) != 1:
            raise ValueError('exact positive bulk simplex required')
        z = [dec(v) for v in q]
        liquid = [z[0] / 1000, z[1] / 1000, z[2] / 2]
        for iteration in range(100):
            G, gradient, H, L, V = objective(T, P, z, liquid, card, kij)
            if max(map(abs, gradient)) < D('1e-40'):
                break
            delta = direction(H, gradient)
            slope = sum((a * b for a, b in zip(gradient, delta)), D(0))
            if slope >= 0:
                raise ArithmeticError('Gibbs direction is not descent')
            for backtrack in range(100):
                alpha = D(2) ** (-backtrack)
                trial = [a + alpha * b for a, b in zip(liquid, delta)]
                if any(not 0 < value < total for value, total in zip(trial, z)):
                    continue
                try:
                    value = objective(T, P, z, trial, card, kij)[0]
                    if value <= G + D('0.0001') * alpha * slope:
                        liquid = trial
                        break
                except (ValueError, ArithmeticError):
                    pass
            else:
                raise ArithmeticError('Gibbs descent line search failed')
        else:
            raise ArithmeticError('Gibbs minimization budget exhausted')
        cholesky(H)
        return {'liquid_amounts': liquid, 'G_mix_over_RT_per_mol_feed': G,
                'mu_L_minus_V_over_RT': gradient, 'H_amounts_fixed_P': H,
                'liquid_Z': L['Z'], 'vapor_Z': V['Z'], 'iterations': iteration + 1,
                'initialization': 'liquid amounts=(zH2/1000,zO2/1000,zH2O/2);no primary solution supplied'}
