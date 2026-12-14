"""Native-array scalar decode and independent Decimal Simpson integration."""
from array import array
from decimal import Decimal as D,localcontext
import sys

CODES={1:'b',2:'B',3:'h',4:'H',5:'i',6:'I',7:'f',9:'d',12:'q',13:'Q'}
def values(node):
    result=array(CODES[node.dtype]);result.frombytes(node.raw)
    if (sys.byteorder=='little')!=(node.endian=='<'):result.byteswap()
    return result.tolist()
def number(value):return D.from_float(value) if type(value) is float else D(value)
def integrate(times,voltages,currents,cutoff=None):
    with localcontext() as ctx:
        ctx.prec=90;t=list(map(number,times));v=list(map(number,voltages));i=list(map(number,currents));cut=None if cutoff is None else D(cutoff);Q=E=trap=D(0);end=t[0]
        if cut is not None and v[0]<=cut:return {'charge':Q,'energy':E,'power_trapezoid':trap,'elapsed':D(0),'reached':True}
        reached=False
        for j in range(len(t)-1):
            duration=t[j+1]-t[j];f=D(1)
            if cut is not None and v[j]>cut>=v[j+1]:f=(v[j]-cut)/(v[j]-v[j+1]);reached=True
            vb=v[j]+f*(v[j+1]-v[j]);ib=i[j]+f*(i[j+1]-i[j]);width=duration*f;vm=(v[j]+vb)/2;im=(i[j]+ib)/2
            Q+=width*(i[j]+ib)/7200
            E+=width*(v[j]*i[j]+4*vm*im+vb*ib)/21600
            trap+=width*(v[j]*i[j]+vb*ib)/7200;end=t[j]+width
            if reached:break
        return {'charge':Q,'energy':E,'power_trapezoid':trap,'elapsed':end-t[0],'reached':reached}
