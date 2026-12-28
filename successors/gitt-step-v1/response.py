"""Explicit source-index current-interruption sampling; no physical fit."""
import math

OFFSETS_S = (0, 1, 10, 60)
ACTIVE_A, REST_A = 0.5, 0.01


def analyze(rows):
    if not rows or any(len(r) != 3 or any(type(v) not in (float, int)
            or not math.isfinite(v) for v in r) for r in rows):
        raise ValueError('finite time/current/voltage rows required')
    reversals = sum(b[0] < a[0] for a, b in zip(rows, rows[1:]))
    equal = sum(b[0] == a[0] for a, b in zip(rows, rows[1:]))
    classes = ['ACTIVE' if abs(i) >= ACTIVE_A else 'REST' if abs(i) <= REST_A else 'BAND'
               for _, i, _ in rows]
    summary = {'source_samples': len(rows), 'clock_reversals': reversals,
        'equal_time_steps': equal, 'sample_classes': {c: classes.count(c) for c in ('ACTIVE', 'REST', 'BAND')}}
    if reversals:
        return {**summary, 'status': 'REFUSED_CLOCK_REVERSAL', 'windows': []}
    windows, at, preceding_rest_end = [], 0, -1
    while at < len(rows):
        if classes[at] != 'REST':
            at += 1
            continue
        start = at
        while at + 1 < len(rows) and classes[at + 1] == 'REST':
            at += 1
        end = at
        before = next((j for j in range(start - 1, preceding_rest_end, -1) if classes[j] == 'ACTIVE'), None)
        for offset in OFFSETS_S:
            window = {'first_rest_index': start, 'last_rest_index': end,
                'before_index': before, 'requested_after_first_rest_s': offset}
            if before is None:
                window.update(status='NO_PRECEDING_ACTIVE', after_index=None)
            else:
                after = next((j for j in range(start, end + 1) if rows[j][0] >= rows[start][0] + offset), None)
                window.update(after_index=after, intermediate_band_samples=start - before - 1,
                    switch_bracket_width_s=rows[start][0] - rows[before][0])
                if after is None:
                    window['status'] = 'UNSUPPORTED_OFFSET'
                else:
                    t0, i0, v0 = rows[before]
                    t1, i1, v1 = rows[after]
                    window.update(status='SUPPORTED_RECORDED_PAIR', actual_after_first_rest_s=t1 - rows[start][0],
                        sample_separation_s=t1 - t0, delta_voltage_V=v1 - v0,
                        removed_current_amplitude_A=abs(i0) - abs(i1), delta_current_A=i1 - i0,
                        apparent_recovery_ratio_ohm=(v1 - v0) / (abs(i0) - abs(i1)),
                        signed_delta_V_over_delta_I_ohm=(v1 - v0) / (i1 - i0))
            windows.append(window)
        preceding_rest_end = end
        at += 1
    return {**summary, 'status': 'RECORDED_PAIRS_ONLY', 'windows': windows}


def require_complete_sources(admission):
    if (admission.get('status') != 'COMPLETE_ELECTRICAL_COHORT'
            or admission.get('complete_members') != 5 or admission.get('source_numeric_rows_decoded', 0) <= 0):
        raise ValueError('all five complete electrical members required; no measured analysis permitted')
