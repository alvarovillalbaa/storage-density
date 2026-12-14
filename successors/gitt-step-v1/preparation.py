"""Frozen preparation replay; refuses to turn partial source bytes into measurements."""
import argparse
from decimal import Decimal as D, localcontext
import json
from pathlib import Path

import admission
import response

HERE = Path(__file__).resolve().parent
VERSION = 'en02/gitt-step-preparation/1.0.0'


def encoded(obj):
    return (json.dumps(obj, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()


def checked(pin):
    path = HERE / 'freeze.json'
    if admission.sha(path.read_bytes()) != pin:
        raise ValueError('external freeze differs')
    frozen = admission.load(path)
    if frozen['version'] != VERSION:
        raise ValueError('version differs')
    for name, digest in frozen['files_sha256'].items():
        relative = Path(name)
        if relative.is_absolute() or '..' in relative.parts:
            raise ValueError('freeze path escapes stage')
        target = HERE / relative
        if target.is_symlink() or admission.sha(target.read_bytes()) != digest:
            raise ValueError('frozen file changed:' + name)
    protocol = admission.load(HERE / 'protocol.json')
    if protocol['version'] != VERSION or protocol['source_numeric_rows_exposed_before_freeze'] != 0:
        raise ValueError('preparation boundary differs')
    return protocol


def context():
    metadata = admission.load(HERE / 'source/nmc-public-record-http1')
    if (metadata['id'] != '98thdkgp8z' or metadata['version'] != 1
            or metadata['doi']['id'] != '10.17632/98thdkgp8z.1'
            or metadata['data_licence']['short_name'] != 'CC BY 4.0'):
        raise ValueError('source record identity differs')
    index = admission.load(HERE / 'source/nmc-index.json')
    notebook = next(r for r in index['members'] if r['member'] == 'example_code.ipynb')
    plan = admission.load(HERE / 'nmc-notebook-body-plan.json')
    source_request = plan['request']
    start, end = map(int, source_request['range'].removeprefix('bytes=').split('-'))
    request = {'start': start, 'end': end}
    compressed = (HERE / 'source/nmc-notebook-deflate').read_bytes()
    admission.transport((HERE / 'source/nmc-notebook-deflate.headers').read_text(), request, index['object_ETag'])
    if len(compressed) != notebook['compressed_bytes']:
        raise ValueError('notebook compressed length differs')
    raw = admission.inflate(compressed, notebook['decoded_bytes'], notebook['CRC32'])
    obj = json.loads(raw)
    # Documentation strings only. Outputs and code are never evaluated.
    texts = [''.join(c.get('source', [])) for c in obj['cells'] if c.get('cell_type') in ('code', 'markdown')]
    text = '\n'.join(texts)
    if not all(token in text for token in ('allow_pickle=True', "'time'", "'current'", "'voltage'")):
        raise ValueError('author format documentation differs')
    return {'DOI': metadata['doi']['id'], 'source_metadata_sha256': admission.sha((HERE / 'source/nmc-public-record-http1').read_bytes()),
        'notebook_decoded_sha256': admission.sha(raw), 'notebook_CRC32': notebook['CRC32'],
        'notebook_documentation_cells_read': len(texts), 'notebook_code_executed': False,
        'notebook_outputs_scientifically_reviewed': False,
        'rights': 'NMCdataset_CC_BY_4.0;separate_LFPmetadata_CC_BY_NC_3.0;web_client_not_relicensed',
        'whole_archive_publisher_SHA256_verified': False}


def counterexample(protocol):
    c = protocol['counterexample']
    families, comparisons = [], 0
    with localcontext() as ctx:
        ctx.prec = 80
        current, U, before, A, tau = (D(c[k]) for k in ('current_A', 'U_V', 'last_active_voltage_V', 'recorded_relaxation_amplitude_V', 'tau_s'))
        gap = U - before
        expected = [(D(t), U - A * (-D(t) / tau).exp()) for t in c['recorded_rest_times_s']]
        for label in c['unobserved_switch_delays_s']:
            delay = D(label)
            rp = A * (delay / tau).exp() / current
            r0 = gap / current - rp
            if not (r0 > 0 and rp > 0 and D(c['last_active_time_s']) < -delay < 0):
                raise ValueError('invalid positive-RC interior-switch example')
            recorded = []
            for t, v in expected:
                actual = U - current * rp * (-(t + delay) / tau).exp()
                if abs(actual - v) > D('1e-70'):
                    raise ValueError('independent Decimal80 identity differs')
                recorded.append([float(t), 0., float(actual)])
            sampled = response.analyze([[float(c['last_active_time_s']), float(current), float(before)]] + recorded)
            if len(sampled['windows']) != 4:
                raise ValueError('authored sample schedule differs')
            for w, (t, v) in zip(sampled['windows'], expected, strict=True):
                if (w['status'] != 'SUPPORTED_RECORDED_PAIR' or w['actual_after_first_rest_s'] != float(t)
                        or abs(D.from_float(w['apparent_recovery_ratio_ohm']) - (v - before) / current) > D('2e-15')):
                    raise ValueError('primary recorded-pair arithmetic differs from Decimal80')
                comparisons += 1
            families.append({'unobserved_switch_delay_s': label,
                'R0_ohm': format(r0, '.40f'), 'Rp_ohm': format(rp, '.40f'),
                'recorded_rest_voltage_V': [format(v, '.40f') for _, v in expected],
                'recorded_apparent_recovery_ratios_ohm': [format((v - before) / current, '.40f') for _, v in expected]})
    if families[0]['R0_ohm'] == families[1]['R0_ohm']:
        raise ValueError('counterexample requires distinct positive R0')
    return {'status': 'PASS_AUTHORED_MODEL_IDENTITY', 'families': families,
        'independent_Decimal80_pair_comparisons': comparisons,
        'all_recorded_current_voltage_pairs_identical_by_analytic_identity': True,
        'physical_R0_identified': False, 'measured_data_used': False,
        'scope': c['scope']}


def build(pin):
    protocol = checked(pin)
    intake = admission.inspect()
    # This preparation closes the actual failed acquisition; recovery is a successor.
    if intake['complete_members'] != 0 or intake['source_numeric_rows_decoded'] != 0:
        raise ValueError('first acquisition boundary changed; preserve refusal and version recovery')
    try:
        response.require_complete_sources(intake)
    except ValueError as exc:
        refusal = str(exc)
    else:
        raise ValueError('incomplete cohort unexpectedly admitted')
    failures = admission.load(HERE / 'member-failures.json')
    if (len(failures['attempts']) != 5 or any(r['curl_exit'] != 6 or r['received_bytes'] != 0 for r in failures['attempts'])
            or failures['network_enabled_probe']['execution'] != 'REJECTED_BEFORE_EXECUTION'):
        raise ValueError('failure boundary changed')
    return {'version': VERSION, 'freeze_sha256': pin,
        'status': 'PREPARATION_VERIFIED_MEASURED_ANALYSIS_REFUSED', 'source_context': context(),
        'source_admission': intake, 'measured_analysis_refusal': refusal,
        'authored_counterexample': counterexample(protocol),
        'source_body_DNS_failures_preserved': 5, 'sandbox_escalation_rejections_preserved': 1,
        'complete_measured_records': 0, 'new_physical_measurements': 0,
        'native_or_consumer_admission': False, 'empirical_parameter_fit': False,
        'laptop_recovery_data_inspected': False, 'operating_authority': 'none', 'limits': protocol['limits']}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('mode', choices=['capture', 'replay'])
    parser.add_argument('--freeze-sha256', required=True)
    parser.add_argument('--report-sha256')
    args = parser.parse_args()
    raw = encoded(build(args.freeze_sha256))
    path = HERE / 'results/preparation.json'
    if args.mode == 'capture':
        path.parent.mkdir(exist_ok=True)
        with path.open('xb') as stream:
            stream.write(raw)
    elif admission.sha(path.read_bytes()) != args.report_sha256 or path.read_bytes() != raw:
        raise ValueError('exact preparation replay differs')
    print(json.dumps({'status': 'PASS_PREPARATION_ONLY', 'sha256': admission.sha(raw), 'complete_measured_records': 0}))


if __name__ == '__main__':
    main()
