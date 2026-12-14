"""Fit a nonnegative scale of the frozen voltage-drop shape."""

from math import fsum


def training_data(observed, predicted, measured, threshold):
    anchor = observed[0]
    drop = [anchor-v for v in predicted]
    source = [anchor-v for v in observed]
    pairs = list(zip(drop[1:],source[1:],strict=True))
    xx = fsum(x*x for x,_ in pairs)/len(pairs)
    xy = fsum(x*y for x,y in pairs)/len(pairs)
    status = measured['status']
    if status=='at_or_below_initial':
        return xx,xy,None
    if status=='crossed':
        left,fraction = measured['left_index'],measured['fraction']
        terminal = drop[left]+fraction*(drop[left+1]-drop[left])
        largest = max(terminal,*drop[:left+1])
    else:
        largest = max(drop)
    return xx,xy,(largest,anchor-threshold,status=='right_censored')


def voltage_gain(rows):
    xx,xy = (fsum(row[k] for row in rows) for k in (0,1))
    return max(0.0,xy/xx) if xx else 0.0


def cutoff_gain(rows):
    exact, bounded = [], []
    for _,_,event in rows:
        if event is None:
            continue
        x,y,censored = event
        if not censored:
            exact.append((x,y))
        elif x>0:
            bounded.append((y/x,x,y))
    xx = fsum(x*x for x,_ in exact)
    xy = fsum(x*y for x,y in exact)
    if not xx:
        return 0.0
    for switch,x,y in sorted(bounded):
        root = max(0.0,xy/xx)
        if root<=switch:
            return root
        xx,xy = fsum((xx,x*x)),fsum((xy,x*y))
    return max(0.0,xy/xx)


def calibrated(voltage, gain):
    anchor = voltage[0]
    return [anchor-gain*(anchor-v) for v in voltage]
