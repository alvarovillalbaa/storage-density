"""Inspect a bounded EOCD/central directory; never decodes numerical members."""
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import struct

HERE=Path(__file__).resolve().parent


def main():
    plan=json.loads((HERE/'nmc-index-plan.json').read_bytes())
    path=HERE/'source/nmc-zip-tail'
    raw=path.read_bytes()
    headers=(HERE/'source/nmc-zip-tail.headers').read_text()
    assert re.findall(r'^HTTP/[^ ]+ (\d+)',headers,re.M)[-1]=='206'
    content=re.findall(r'^content-range:\s*(.+)$',headers,re.M|re.I)[-1].strip()
    assert content=='bytes 16147993-16213528/16213529' and len(raw)==65536
    etag=re.findall(r'^etag:\s*(.+)$',headers,re.M|re.I)[-1].strip()
    end=raw.rfind(b'PK\x05\x06')
    signature,disk,cd_disk,n_disk,n,size,offset,comment=struct.unpack_from('<4s4H2IH',raw,end)
    assert disk==cd_disk==0 and n_disk==n and n<256 and end+22+comment==len(raw)
    base=plan['archive_bytes']-len(raw)
    assert base<=offset and offset+size==base+end
    cursor=offset-base
    rows=[]
    for _ in range(n):
        values=struct.unpack_from('<4s6H3I5H2I',raw,cursor)
        assert values[0]==b'PK\x01\x02' and values[13]==0
        flags,method,crc,compressed,decoded=values[3],values[4],values[7],values[8],values[9]
        name_size,extra_size,comment_size=values[10:13]
        name=raw[cursor+46:cursor+46+name_size].decode('utf-8' if flags&0x800 else 'cp437')
        safe=PurePosixPath(name)
        assert not safe.is_absolute() and '..' not in safe.parts and '\x00' not in name and not flags&1
        rows.append({'member':name,'method':method,'flags':flags,'CRC32':format(crc,'08x'),
            'compressed_bytes':compressed,'decoded_bytes':decoded,'local_header_offset':values[16]})
        cursor+=46+name_size+extra_size+comment_size
    assert cursor==end and len({r['member'] for r in rows})==n
    result={'status':'PASS','archive_metadata':plan,'object_ETag':etag,
        'tail_sha256':hashlib.sha256(raw).hexdigest(),'central_directory_offset':offset,
        'central_directory_bytes':size,'members':rows,'numeric_members_decoded':0,
        'whole_archive_publisher_SHA256_verified':False}
    with (HERE/'source/nmc-index.json').open('x') as stream:
        json.dump(result,stream,sort_keys=True,indent=2)
        stream.write('\n')
    print(json.dumps(result,sort_keys=True))


if __name__=='__main__':
    main()
