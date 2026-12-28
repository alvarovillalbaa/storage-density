"""T2 invented HTTP,ZIP,MAT-tree and score fixtures;no source/network calls."""

import io
import sys
from pathlib import Path
import struct
from types import SimpleNamespace as N
import unittest
import zipfile
import zlib

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import acquire
import intake
import study


def package(names=('B0045.mat','B0046.mat','B0047.mat','B0048.mat','README.txt')):
    stream=io.BytesIO()
    with zipfile.ZipFile(stream,'w') as archive:
        for name in names:archive.writestr(name,b'authored opaque fixture')
    return stream.getvalue()


def node(value):return N(value=value,imaginary=b'')
def tree(times=(0.,1.),voltages=(4.,3.9)):
    fields={name:node(list(value)) for name,value in [('Time',times),('Voltage_measured',voltages),('Current_measured',(-1.,-1.)),('Temperature_measured',(24.,24.))]}
    operations=[{'type':node('charge')},{'type':node('discharge'),'data':node([fields]),'ambient_temperature':node([24.])}]
    return {'B0045':node([{'cycle':node(operations)}])}


P={'maximum_source_operations_per_cell':10,'maximum_samples_per_discharge':10,'maximum_decoded_samples_per_cell':20}
CELLS=['B0045','B0046','B0047','B0048']


class TransferControls(unittest.TestCase):
    def test_metadata_does_not_decode_opaque_MAT(self):
        members,readme=acquire.inspect_package(package(),CELLS,1024);self.assertEqual(set(members),set(CELLS));self.assertEqual(readme,b'authored opaque fixture')

    def test_missing_or_foreign_cell_refused(self):
        for names in [('B0045.mat','README.txt'),('B0045.mat','B0046.mat','B0047.mat','B0099.mat','README.txt')]:
            with self.assertRaises(ValueError):acquire.inspect_package(package(names),CELLS,1024)

    def test_unsafe_zip_path_refused(self):
        with self.assertRaises(ValueError):acquire.inspect_package(package(('B0045.mat','../README.txt')),CELLS,1024)

    def test_member_budget_refused(self):
        with self.assertRaises(ValueError):acquire.inspect_package(package(),CELLS,1)

    def test_http_range_rejected_before_body(self):
        class Response:
            status=200;headers={};reads=0
            def __enter__(self):return self
            def __exit__(self,*args):return None
            def read(self,n):self.reads+=1;return b'wrong'
        response=Response()
        with self.assertRaises(ValueError):acquire.request_range('https://example.invalid',0,3,'tag',100,lambda *a,**k:response)
        self.assertEqual(response.reads,0)

    def test_exact_range_and_if_match(self):
        class Response:
            status=206;headers={'Content-Range':'bytes 5-8/100','ETag':'tag','Content-Length':'4'}
            def __enter__(self):return self
            def __exit__(self,*args):return None
            def read(self,n):return b'data'
        def opener(request,timeout):
            self.assertEqual(request.get_header('Range'),'bytes=5-8');self.assertEqual(request.get_header('If-match'),'tag');return Response()
        self.assertEqual(acquire.request_range('https://example.invalid',5,8,'tag',100,opener),b'data')

    def test_header_and_payload_crc(self):
        raw=package();compressor=zlib.compressobj(wbits=-15);body=compressor.compress(raw)+compressor.flush();name=b'fixture.zip'
        header=struct.pack('<4s5H3I2H',b'PK\x03\x04',20,0,8,0,0,zlib.crc32(raw),len(body),len(raw),len(name),0)+name;header=header.ljust(256,b'\0')
        p={'selected_local_header_offset':0,'source_ETag_from_prior_index':'tag','source_archive_bytes_from_prior_index':100000,'source_archive_URL':'https://example.invalid',
           'selected_compressed_bytes':len(body),'selected_uncompressed_bytes':len(raw),'source_transfer_cap_bytes':100000,'retained_source_cap_bytes':100000,
           'selected_outer_member':'fixture.zip','selected_CRC32':format(zlib.crc32(raw),'08x'),'cells':CELLS,'maximum_MAT_member_bytes':1024}
        def request(url,start,end,etag,total):return header if start==0 else body
        actual,readme,meta=acquire.fetch_package(p,request);self.assertEqual(actual,raw);self.assertFalse(meta['numeric_values_decoded'])
        p['selected_CRC32']='00000000'
        with self.assertRaises(ValueError):acquire.fetch_package(p,request)

    def test_oversized_fetch_refused_before_request(self):
        p={'selected_local_header_offset':0,'source_ETag_from_prior_index':'tag','source_archive_bytes_from_prior_index':100,'source_archive_URL':'https://example.invalid',
           'selected_compressed_bytes':100,'source_transfer_cap_bytes':10,'selected_uncompressed_bytes':100,'retained_source_cap_bytes':100000}
        with self.assertRaises(ValueError):acquire.fetch_package(p,lambda *a:(_ for _ in ()).throw(AssertionError('request should not occur')))

    def test_all_discharges_and_identity_retained(self):
        source=intake.records_from_tree(tree(),'B0045',P);intake.require_complete(source)
        self.assertEqual(source['operations'],2);self.assertEqual(source['discharges'],1);self.assertEqual(source['records'][0]['operation_index'],2);self.assertEqual(source['records'][0]['i'],[1.,1.])

    def test_invalid_chronology_is_retained(self):
        source=intake.records_from_tree(tree(times=(1.,0.)),'B0045',P);self.assertEqual(len(source['invalid_records']),1)
        with self.assertRaises(ValueError):intake.require_complete(source)

    def test_mismatched_channels_are_retained(self):
        source=intake.records_from_tree(tree(voltages=(4.,)),'B0045',P);self.assertEqual(len(source['invalid_records']),1)

    def test_empty_discharge_set_is_not_acceptance(self):
        value=tree();value['B0045'].value[0]['cycle'].value.pop();source=intake.records_from_tree(value,'B0045',P)
        with self.assertRaises(ValueError):intake.require_complete(source)

    def test_duplicate_new_vs_prior_and_new_vs_new(self):
        prior=[{'cell_id':'B0025','operation_index':1,'voltage_time_sha256':'a'}];new=[{'cell_id':'B0045','operation_index':2,'voltage_time_sha256':'a'}]
        self.assertEqual(len(study.duplicate_groups(new,prior)),1)
        self.assertEqual(len(study.duplicate_groups(new+[dict(new[0],cell_id='B0046')],[])),1)
        self.assertEqual(study.duplicate_groups([dict(new[0],voltage_time_sha256='b')],prior),[])

    def test_mean_error_cannot_clear_maximum_error(self):
        scores={arm:{'macro_RMSE_V':'.04','maximum_absolute_error_V':'.6','maximum_absolute_terminal_energy_relative_error':'.005'} for arm in ('monotone_rint','monotone_rc','quadratic_rint','quadratic_rc')}
        p={'diagnostics':{'macro_RMSE_V':'.05','maximum_absolute_voltage_error_V':'.15','maximum_absolute_terminal_energy_relative_error':'.01'}}
        value=study.decisions(scores,p)
        self.assertTrue(value['absolute_diagnostics']['monotone_rc']['macro_RMSE_pass']);self.assertFalse(value['absolute_diagnostics']['monotone_rc']['maximum_voltage_error_pass'])
        scores['quadratic_rc']['macro_RMSE_V']='0';self.assertIsNone(study.decisions(scores,p)['relative_RC_RMSE_reduction'])


if __name__=='__main__':unittest.main()
