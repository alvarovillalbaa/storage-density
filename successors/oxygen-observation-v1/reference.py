"""Distinct exact unit/selection arithmetic and volume/Helmholtz diagnostics."""
from decimal import Decimal as D,localcontext
from fractions import Fraction as F
import importlib.util
from pathlib import Path

p=Path(__file__).resolve().parent.parent/'henry-comparison-v1/reference.py'
spec=importlib.util.spec_from_file_location('oxygen_exposed_volume_derivatives',p)
henry=importlib.util.module_from_spec(spec);spec.loader.exec_module(henry)


def converted(row):
    pressure,temperature,mean=[D(v) for v in row]
    with localcontext(henry.context()):return dict(T=temperature+D('273.15'),P=pressure*D('1e6'),k=mean*D('1e6'))


def pressure_point(T,P,pr,kij):return henry.limit(T,P,pr,kij)


def dilution(T,P,epsilon,pr,kij):return henry.finite_dilution(T,P,1,epsilon,pr,kij)


def relative(predicted,reported):
    with localcontext(henry.context()):return (D(predicted).ln()-D(reported).ln()).exp()-1
