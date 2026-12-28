"""Distinct MAT5 binary fixtures and analytic sample-linear integrals."""
from fractions import Fraction as F
from pathlib import Path
import struct
import sys
import unittest
import zlib
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from mat5 import read
import ledger

def tag(typ,raw,endian='<',small=False):
    if small:return struct.pack(endian+'HH',typ,len(raw))+raw+b'\0'*(4-len(raw))
    return struct.pack(endian+'II',typ,len(raw))+raw+(b'' if typ==15 else b'\0'*((-len(raw))%8))
def matrix(name,kind,shape,body,endian='<',flags=0):
    content=tag(6,struct.pack(endian+'II',kind|flags,0),endian)+tag(5,struct.pack(endian+str(len(shape))+'i',*shape),endian)+tag(1,name.encode(),endian)+body
    return tag(14,content,endian)
def numeric(name,values,endian='<',typ=9,code='d',shape=None,imag=None):
    raw=struct.pack(endian+str(len(values))+code,*values);body=tag(typ,raw,endian)
    if imag is not None:body+=tag(typ,struct.pack(endian+str(len(imag))+code,*imag),endian)
    return matrix(name,6,(1,len(values)) if shape is None else shape,body,endian,2048 if imag is not None else 0)
def file(body,endian='<'):return b'Test MAT5 fixture'.ljust(116,b' ')+b'\0'*8+struct.pack(endian+'H',256)+(b'IM' if endian=='<' else b'MI')+body
def structure(name,fields,records,endian='<'):
    width=max(map(len,fields))+1;names=b''.join(k.encode().ljust(width,b'\0') for k in fields)
    body=tag(5,struct.pack(endian+'i',width),endian,True)+tag(1,names,endian)+b''.join(record[k] for record in records for k in fields)
    return matrix(name,2,(1,len(records)),body,endian)

class TestIntake(unittest.TestCase):
    def test_01_little_numeric(self):self.assertEqual(read(file(numeric('x',[1.,-2.5])))['x'].value,[1.,-2.5])
    def test_02_big_numeric(self):self.assertEqual(read(file(numeric('x',[1.,-2.5],'>'),'>'))['x'].value,[1.,-2.5])
    def test_03_small_tag(self):
        from mat5 import Reader
        r=Reader(file(numeric('x',[1.])));self.assertEqual(r.tag(tag(1,b'abc',small=True),0),(1,b'abc',8))
    def test_04_integer_storage_for_double_class(self):self.assertEqual(read(file(numeric('x',[2,255],typ=2,code='B')))['x'].value,[2,255])
    def test_05_empty_numeric(self):self.assertEqual(read(file(numeric('x',[])))['x'].value,[])
    def test_06_complex_preserved_separately(self):self.assertTrue(read(file(numeric('x',[1.],imag=[2.])))['x'].imaginary)
    def test_07_utf8(self):self.assertEqual(read(file(matrix('s',4,(1,3),tag(16,b'abc'))))['s'].value,'abc')
    def test_08_struct_scalar(self):
        out=read(file(structure('a',['x','y'],[{'x':numeric('',[1.]),'y':numeric('',[2.])}])));self.assertEqual(out['a'].value[0]['y'].value,[2.])
    def test_09_struct_array_element_field_order(self):
        records=[{'x':numeric('',[1.]),'y':numeric('',[2.])},{'x':numeric('',[3.]),'y':numeric('',[4.])}];out=read(file(structure('a',['x','y'],records)));self.assertEqual([r['x'].value for r in out['a'].value],[[1.],[3.]])
    def test_10_cell_array(self):self.assertEqual(read(file(matrix('c',1,(1,2),numeric('',[1.])+numeric('',[2.]))))['c'].value[1].value,[2.])
    def test_11_compressed(self):self.assertEqual(read(file(tag(15,zlib.compress(numeric('x',[3.])))))['x'].value,[3.])
    def test_12_compressed_following_unaligned(self):
        a=tag(15,zlib.compress(numeric('x',[3.])));self.assertIn('y',read(file(a+numeric('y',[4.]))))
    def test_13_bad_header(self):
        with self.assertRaises(ValueError):read(b'x'*128)
    def test_14_truncated(self):
        with self.assertRaises(ValueError):read(file(numeric('x',[1.]))[:-1])
    def test_15_shape_mismatch(self):
        with self.assertRaises(ValueError):read(file(numeric('x',[1.],shape=(2,2))))
    def test_16_duplicate_variable(self):
        with self.assertRaises(ValueError):read(file(numeric('x',[1.])+numeric('x',[2.])))
    def test_17_unsupported_object_refused(self):
        with self.assertRaises(ValueError):read(file(matrix('x',3,(1,1),b'')))
    def test_18_bad_zlib_refused(self):
        with self.assertRaises(zlib.error):read(file(tag(15,b'bad')))
    def test_19_constant_current_voltage(self):
        q,e,_=ledger.segment(F(3600),F(3),F(3),F(2),F(2));self.assertEqual(q,2);self.assertEqual(e,6)
    def test_20_linear_product_energy(self):
        q,e,p=ledger.segment(F(3600),F(1),F(2),F(1),F(2));self.assertEqual(e,F(7,3));self.assertEqual(p,F(5,2));self.assertEqual(q,F(3,2))
    def test_21_partial_segment(self):
        q,e,_=ledger.segment(F(3600),F(1),F(2),F(1),F(2),F(1,2));self.assertEqual(q,F(5,8));self.assertEqual(e,F(19,24))
    def test_22_first_crossing(self):
        r=ledger.integrate(list(map(F,[0,3600])),list(map(F,[4,2])),list(map(F,[2,2])),F(3));self.assertEqual(r['charge_Ah_exact'],'1');self.assertEqual(r['terminal_energy_Wh_exact'],'7/2');self.assertTrue(r['cutoff_reached'])
    def test_23_cutoff_unreached_retains_full(self):self.assertFalse(ledger.integrate(list(map(F,[0,1])),list(map(F,[4,3])),list(map(F,[2,2])),F(2))['cutoff_reached'])
    def test_24_initial_below_cutoff(self):self.assertEqual(ledger.integrate(list(map(F,[0,1])),list(map(F,[2,3])),list(map(F,[2,2])),F(3))['segments'],0)
    def test_25_nonmonotonic_time_refused(self):
        with self.assertRaises(ValueError):ledger.integrate(list(map(F,[0,0])),list(map(F,[4,3])),list(map(F,[2,2])))
    def test_26_signed_input_current_not_clipped(self):self.assertEqual(ledger.integrate(list(map(F,[0,3600])),list(map(F,[4,4])),list(map(F,[-1,-1])))['charge_Ah_exact'],'-1')
    def test_27_binary_fraction_exact(self):self.assertEqual(ledger.exact(.1),F.from_float(.1))
    def test_28_nonfinite_refused(self):
        with self.assertRaises(ValueError):ledger.exact(float('nan'))
    def test_29_reference_Simpson_control(self):
        import reference
        r=reference.integrate([0.,3600.],[1.,2.],[1.,2.]);self.assertLess(abs(r['energy']-reference.D(7)/3),reference.D('1e-25'))
    def test_30_reference_big_endian_scalar_decode(self):
        import reference
        node=read(file(numeric('x',[1.25,-3.5],'>'),'>'))['x'];self.assertEqual(reference.values(node),[1.25,-3.5])
    def test_31_invalid_trace_retained(self):
        from types import SimpleNamespace
        data={k:SimpleNamespace(value=[0.,1.],imaginary=b'') for k in ledger.CHANNELS};data['Voltage_measured'].value=[3.,float('nan')];data['Capacity']=SimpleNamespace(value=[1.],imaginary=b'')
        self.assertEqual(ledger.discharge(data,'2')['status'],'INVALID_RECORDED_TRACE')

if __name__=='__main__':unittest.main()
