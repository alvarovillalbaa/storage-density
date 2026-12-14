"""Separate bounded public-source acquisition;never called by scientific runtime."""

import argparse
import hashlib
import io
import json
from pathlib import PurePosixPath
import struct
from urllib.request import Request,urlopen
import zipfile
import zlib


def request_range(url,start,end,etag,total,opener=urlopen):
    expected=end-start+1
    if expected<=0 or expected>16777216:raise ValueError('source range budget')
    request=Request(url,headers={'Range':f'bytes={start}-{end}','If-Match':etag})
    with opener(request,timeout=60) as response:
        if response.status!=206 or response.headers.get('Content-Range')!=f'bytes {start}-{end}/{total}' or response.headers.get('ETag')!=etag:raise ValueError('range/object identity refused before body read')
        length=response.headers.get('Content-Length')
        if length is not None and int(length)!=expected:raise ValueError('source content length differs')
        raw=response.read(expected+1)
        if len(raw)!=expected:raise ValueError('source range body length differs')
        return raw


def inspect_package(raw,cells,maximum_member):
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        entries=archive.infolist();names=[v.filename for v in entries]
        if len(names)!=len(set(names)) or len(names)>32:raise ValueError('distinct bounded source members required')
        members={};documents=[]
        for info in entries:
            name=PurePosixPath(info.filename)
            if name.is_absolute() or '..' in name.parts or info.flag_bits&1:raise ValueError('unsafe source member')
            if info.is_dir():continue
            if name.suffix.lower()=='.mat':
                cell=name.stem
                if cell not in cells or cell in members or info.file_size>maximum_member:raise ValueError('cell identity/member budget differs')
                members[cell]={'member':info.filename,'bytes':info.file_size,'CRC32':format(info.CRC,'08x')}
            elif name.name.lower()=='readme.txt':
                if info.file_size>65536:raise ValueError('source documentation budget')
                documents.append(archive.read(info))
            elif info.file_size>65536:raise ValueError('unexpected large source member')
        if set(members)!=set(cells) or len(documents)!=1:raise ValueError('registered cells and one README required')
        return members,documents[0]


def fetch_package(p,requester=request_range):
    offset=p['selected_local_header_offset'];etag=p['source_ETag_from_prior_index'];total=p['source_archive_bytes_from_prior_index'];url=p['source_archive_URL']
    count=p['selected_compressed_bytes']
    if count+256>p['source_transfer_cap_bytes'] or p['selected_uncompressed_bytes']+65536>p['retained_source_cap_bytes']:raise ValueError('registered acquisition budget differs')
    header=requester(url,offset,offset+255,etag,total)
    if len(header)!=256:raise ValueError('source header range differs')
    values=struct.unpack_from('<4s5H3I2H',header);signature,version,flags,method,_,_,_,_,_,name_len,extra_len=values
    if signature!=b'PK\x03\x04' or method!=8 or flags&1 or version>63 or 30+name_len+extra_len>256:raise ValueError('supported bounded ZIP local header required')
    if header[30:30+name_len].decode('utf-8')!=p['selected_outer_member']:raise ValueError('outer source member differs')
    start=offset+30+name_len+extra_len;compressed=requester(url,start,start+count-1,etag,total)
    decoder=zlib.decompressobj(-15);raw=decoder.decompress(compressed,p['selected_uncompressed_bytes']+1)
    if len(raw)!=p['selected_uncompressed_bytes'] or not decoder.eof or decoder.unused_data or decoder.unconsumed_tail or format(zlib.crc32(raw)&0xffffffff,'08x')!=p['selected_CRC32']:raise ValueError('source DEFLATE/CRC/budget differs')
    members,readme=inspect_package(raw,p['cells'],p['maximum_MAT_member_bytes'])
    return raw,readme,{'members':members,'transferred_bytes':256+len(compressed),'numeric_values_decoded':False,'outer_ETag':etag,'outer_CRC32':p['selected_CRC32']}


def main():
    import study
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--registration-sha256',required=True);args=parser.parse_args();p=study.checked(args.registration_sha256)
    if (study.HERE/'source').exists() or (study.HERE/'source-admission.json').exists():raise ValueError('existing source/partial acquisition preserved')
    attempts=study.HERE/'attempts';attempts.mkdir(exist_ok=True);n=len(list(attempts.glob('acquisition-*.json')))+1
    if n>10:raise ValueError('acquisition-attempt budget reached')
    try:
        raw,readme,meta=fetch_package(p);directory=study.HERE/'source';directory.mkdir()
        for name,value in [('selected-package.zip',raw),('SOURCE-README.txt',readme)]:
            with (directory/name).open('xb') as stream:stream.write(value)
        admission={**study.header(args.registration_sha256),'status':'SOURCE_BYTES_ADMITTED_NOT_SCIENTIFICALLY_DECODED','files':{str(path.relative_to(study.HERE)):{'sha256':study.sha(path),'bytes':path.stat().st_size} for path in directory.iterdir()},**meta}
        study.exclusive(study.HERE/'source-admission.json',admission)
        result={'status':'PASS','source_admission_sha256':study.sha(study.HERE/'source-admission.json'),'source_bytes_retained':len(raw)+len(readme),'numeric_values_decoded':False}
    except Exception as exc:
        result={'status':'FAIL','retained_failure':type(exc).__name__+':'+str(exc),'numeric_values_decoded':False}
        study.exclusive(attempts/f'acquisition-{n:04d}.json',result);raise
    study.exclusive(attempts/f'acquisition-{n:04d}.json',result);print(json.dumps(result))


if __name__=='__main__':main()
