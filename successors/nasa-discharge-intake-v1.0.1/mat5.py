"""Bounded MAT5 subset reader;no MATLAB execution or object deserialization."""
from dataclasses import dataclass
import math
import struct
import zlib

TYPES={1:'b',2:'B',3:'h',4:'H',5:'i',6:'I',7:'f',9:'d',12:'q',13:'Q'}

@dataclass
class Node:
    name:str
    kind:int
    shape:tuple
    value:object
    dtype:int=0
    raw:bytes=b''
    endian:str='<'
    imaginary:bytes=b''

class Reader:
    def __init__(self,raw,maximum=33554432):
        if len(raw)<128 or len(raw)>maximum or raw[126:128] not in (b'IM',b'MI'):raise ValueError('bounded MAT5 header required')
        self.endian='<' if raw[126:128]==b'IM' else '>';self.maximum=maximum;self.nodes=0
        if struct.unpack(self.endian+'H',raw[124:126])[0]!=256 or raw[116:124] not in (b'\0'*8,b' '*8):raise ValueError('unsupported MAT5 version/subsystem')
        self.raw=raw
    def tag(self,data,pos):
        if pos+8>len(data):raise ValueError('truncated MAT tag')
        first,count=struct.unpack_from(self.endian+'II',data,pos)
        if first>65535:
            typ,size=struct.unpack_from(self.endian+'HH',data,pos)
            if not 1<=size<=4:raise ValueError('invalid small MAT tag')
            return typ,data[pos+4:pos+4+size],pos+8
        end=pos+8+count;following=end if first==15 else end+(-count)%8
        if first not in range(1,19) or end>len(data) or following>len(data):raise ValueError('invalid/truncated MAT data')
        return first,data[pos+8:end],following
    def numbers(self,typ,raw):
        if typ not in TYPES:raise ValueError('unsupported numeric MAT type')
        code=TYPES[typ];size=struct.calcsize(code)
        if len(raw)%size:raise ValueError('partial MAT number')
        return list(struct.unpack(self.endian+str(len(raw)//size)+code,raw))
    def matrix(self,data,depth=0):
        self.nodes+=1
        if depth>20 or self.nodes>200000:raise ValueError('MAT nesting/node budget exceeded')
        t,flags,p=self.tag(data,0)
        if t!=6 or len(flags)!=8:raise ValueError('MAT array flags required')
        flag,_=struct.unpack(self.endian+'II',flags);kind=flag&255;complex_data=bool(flag&2048)
        t,dims,p=self.tag(data,p)
        if t!=5:raise ValueError('MAT int32 dimensions required')
        shape=tuple(self.numbers(t,dims))
        if len(shape)<2 or any(v<0 for v in shape) or math.prod(shape)>5000000:raise ValueError('bounded MAT dimensions required')
        n=math.prod(shape);t,name,p=self.tag(data,p)
        if t!=1:raise ValueError('MAT int8 name required')
        name=name.decode('ascii');imag=b'';dtype=0;raw=b''
        if kind==2:
            t,length,p=self.tag(data,p);lengths=self.numbers(t,length)
            if t!=5 or len(lengths)!=1 or not 1<=lengths[0]<=256:raise ValueError('bounded MAT field width required')
            width=lengths[0];t,names,p=self.tag(data,p)
            if t!=1 or len(names)%width:raise ValueError('MAT field names required')
            fields=[names[j:j+width].split(b'\0',1)[0].decode('ascii') for j in range(0,len(names),width)]
            if len(set(fields))!=len(fields) or any(not f for f in fields):raise ValueError('distinct MAT fields required')
            value=[]
            for _ in range(n):
                item={}
                for field in fields:
                    t,body,p=self.tag(data,p)
                    if t!=14:raise ValueError('MAT structure matrix field required')
                    item[field]=self.matrix(body,depth+1)
                value.append(item)
        elif kind==1:
            value=[]
            for _ in range(n):
                t,body,p=self.tag(data,p)
                if t!=14:raise ValueError('MAT cell matrix required')
                value.append(self.matrix(body,depth+1))
        elif kind==4:
            t,raw,p=self.tag(data,p);codec={1:'ascii',2:'ascii',4:'utf-16-le' if self.endian=='<' else 'utf-16-be',16:'utf-8',17:'utf-16-le' if self.endian=='<' else 'utf-16-be',18:'utf-32-le' if self.endian=='<' else 'utf-32-be'}.get(t)
            if codec is None or complex_data:raise ValueError('supported real MAT character array required')
            value=raw.decode(codec)
            if len(value)!=n:raise ValueError('MAT character dimension mismatch')
        elif 6<=kind<=15:
            t,raw,p=self.tag(data,p);dtype=t;value=self.numbers(t,raw)
            if len(value)!=n:raise ValueError('MAT numeric dimension mismatch')
            if complex_data:
                ti,imag,p=self.tag(data,p)
                if ti!=t or len(imag)!=len(raw):raise ValueError('MAT imaginary shape/type mismatch')
        else:raise ValueError('unsupported MAT class:'+str(kind))
        if p!=len(data):raise ValueError('unconsumed MAT matrix bytes')
        return Node(name,kind,shape,value,dtype,raw,self.endian,imag)
    def read(self):
        p=128;out={}
        while p<len(self.raw):
            typ,data,p=self.tag(self.raw,p)
            if typ==15:
                obj=zlib.decompressobj();data=obj.decompress(data,self.maximum+1)
                if len(data)>self.maximum or not obj.eof or obj.unused_data or obj.unconsumed_tail:raise ValueError('MAT zlib boundary/budget failed')
                typ,body,end=self.tag(data,0)
                if end!=len(data):raise ValueError('compressed MAT contains extra elements')
                data=body
            if typ!=14:raise ValueError('top-level MAT matrix required')
            node=self.matrix(data)
            if not node.name or node.name in out:raise ValueError('distinct named MAT variables required')
            out[node.name]=node
        return out

def read(raw):return Reader(raw).read()
