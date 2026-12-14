"""Register complete electrical member ranges from the retained ZIP directory."""
import argparse
import json
from pathlib import Path
import re
import struct

HERE=Path(__file__).resolve().parent


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('phase',choices=['headers','bodies'])
    phase=parser.parse_args().phase
    index=json.loads((HERE/'source/nmc-index.json').read_bytes())
    url=index['archive_metadata']['request']['url']
    selected=[]
    for minutes in [4,8,10,16,32]:
        name=f'I-V_cycler_tr_{minutes}mins.npy'
        row=next(r for r in index['members'] if r['member']==name)
        assert row['method']==8 and not row['flags']&1 and row['decoded_bytes']<=16777216
        selected.append((minutes,row))
    assert len([r for r in index['members'] if r['member'].startswith('I-V_cycler_tr_')])==5
    requests=[]
    for minutes,row in selected:
        start=row['local_header_offset']
        if phase=='headers':
            end=start+255
            name=f'nmc-iv-{minutes}-header'
        else:
            name=f'nmc-iv-{minutes}-header'
            raw=(HERE/'source'/name).read_bytes()
            header=(HERE/'source'/(name+'.headers')).read_text()
            assert re.findall(r'^HTTP/[^ ]+ (\d+)',header,re.M)[-1]=='206'
            assert re.findall(r'^content-range:\s*(.+)$',header,re.M|re.I)[-1].strip()==f'bytes {start}-{start+255}/16213529'
            assert re.findall(r'^etag:\s*(.+)$',header,re.M|re.I)[-1].strip()==index['object_ETag'] and len(raw)==256
            values=struct.unpack_from('<4s5H3I2H',raw)
            assert values[0]==b'PK\x03\x04' and values[1]<=63 and values[2]==row['flags'] and values[3]==row['method']
            size,extra=values[-2:]
            assert 30+size+extra<=256 and raw[30:30+size].decode()==row['member']
            start+=30+size+extra
            end=start+row['compressed_bytes']-1
            name=f'nmc-iv-{minutes}-deflate'
        requests.append({'id':name,'url':url,'start':start,'end':end,'maximum_bytes':end-start+1,
            'member':row['member'],'rest_label_minutes':minutes,'compressed_bytes':row['compressed_bytes'],
            'decoded_bytes':row['decoded_bytes'],'CRC32':row['CRC32']})
    assert sum(r['maximum_bytes'] for r in requests)<5000000
    result={'phase':phase,'dataset':'10.17632/98thdkgp8z.1','object_ETag':index['object_ETag'],
        'complete_electrical_cohort_rest_minutes':[4,8,10,16,32],'requests':requests,
        'policy':'One public HTTPSGETper exact range,HTTP1.1,TLS verified,If-Match objectETag,at most3HTTPSredirects,no retries/authentication,30smaximum. Require206/exactrange/ETag/length. No whole-archive SHAclaim or numeric-code execution.',
        'selection':'All five electrical members in the directory. Separate heat-sensor members and Mac resource forks are not electrical records;not acquired or used for thermal claims.'}
    path=HERE/f'nmc-iv-{phase}-plan.json'
    with path.open('x') as stream:
        json.dump(result,stream,sort_keys=True,indent=2)
        stream.write('\n')
    print(json.dumps(result))


if __name__=='__main__':
    main()
