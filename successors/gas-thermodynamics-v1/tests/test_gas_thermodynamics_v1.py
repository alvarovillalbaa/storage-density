"""Independent polynomial, calculus, logarithm and domain evidence; no main run."""
from copy import deepcopy
from contextlib import redirect_stdout
from decimal import Context, Decimal as D, Inexact, InvalidOperation, Overflow, ROUND_UP, localcontext
from fractions import Fraction as F
import importlib.util
import io
import math
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("gas_thermodynamics_v1",HERE/"src/gas_thermodynamics_v1.py")
m = importlib.util.module_from_spec(spec);spec.loader.exec_module(m)


def rows(value):return {r["species_id"]:r for r in value["species_ledger"]}


def fraction_polynomial(coeff,temperature):
    a,b,c,d,e,f,g,h = (F(coeff[k]) for k in "ABCDEFGH")
    t = F(temperature)/1000
    cp = sum((a,b*t,c*t**2,d*t**3,e/t**2),F(0))
    # Integrate each heat-capacity power independently. F/H carry the published
    # fixed298 integration/reference normalization; entropy is tested separately.
    inc = 1000*(a*t+b*t**2/F(2)+c*t**3/F(3)+d*t**4/F(4)-e/t+f-h)
    return cp,inc,1000*h+inc


class GasThermodynamics(unittest.TestCase):
    def test_exact_si_constants_and_mass_atom_basis(self):
        with localcontext(m.context()):
            card = m.reference(); c = card["constants"]
            self.assertEqual(F(c["N_A_mol_inv"])*F(c["k_B_J_K"]),F(m.R))
            self.assertEqual(F(c["N_A_mol_inv"])*F(c["elementary_charge_C"]),F(m.FARADAY))
        value = m.calculate(m.request("500","reference"))
        self.assertEqual(F(value["mass_ledger"]["all_consumed_reactants_g"]),F("18.01528"))
        self.assertEqual(value["mass_ledger"]["all_consumed_reactants_g"],value["mass_ledger"]["H2O_product_g"])
        self.assertEqual(value["mass_ledger"]["mass_residual_g"],"0")
        self.assertEqual(value["reaction_basis"]["electron_mol"],"2")
        self.assertFalse(any("density" in k for k in value["mass_ledger"]))

    def test_fraction_polynomial_and_correct_formation_reference(self):
        value = m.calculate(m.request("500","reference"))
        for row in value["species_ledger"]:
            cp,inc,absolute = fraction_polynomial(row["shomate_coefficients"],500)
            self.assertLess(abs(F(row["cp_J_mol_K"])-cp),F(1,10**55))
            self.assertLess(abs(F(row["h_increment_J_mol"])-inc),F(1,10**55))
            self.assertLess(abs(F(row["h_J_mol"])-absolute),F(1,10**55))
        self.assertEqual(rows(value)["H2O_g"]["h_reference_298_J_mol"],"-241826.4")
        self.assertGreater(D(rows(value)["H2_g"]["h_J_mol"]),0)
        self.assertGreater(D(rows(value)["O2_g"]["h_J_mol"]),0)

    def test_nist_display_precision_oracles_at500(self):
        # Published NIST table displays Cp to.01,S to.1,Hincrement to.01kJ.
        # Half-display-unit bounds test rounding only, not empirical uncertainty.
        value = rows(m.calculate(m.request("500","reference")))
        expected = {"H2_g":("29.26","145.7","5880"),"O2_g":("31.08","220.7","6080"),"H2O_g":("35.22","206.5","6920")}
        for species,(cp,s,h) in expected.items():
            for field,want,tol in (("cp_J_mol_K",cp,"0.005"),("s_standard_J_mol_K",s,"0.05"),("h_increment_J_mol",h,"5")):
                self.assertLessEqual(abs(D(value[species][field])-D(want)),D(tol))

    def test_entropy_logarithm_independent_float_evaluation(self):
        value = m.calculate(m.request("500","reference"))
        for row in value["species_ledger"]:
            a,b,c,d,e,f,g,h = (float(row["shomate_coefficients"][k]) for k in "ABCDEFGH")
            t=.5
            entropy = a*math.log(t)+b*t+c*t*t/2+d*t**3/3-e/(2*t*t)+g
            self.assertAlmostEqual(float(row["s_standard_J_mol_K"]),entropy,places=11)

    def test_h_and_s_temperature_derivatives_match_cp(self):
        card = m.reference()
        with localcontext(m.context()):
            for temp in (D(600),D(800)):
                for species in m.SPECIES:
                    branch = m._branch(card,species,temp)
                    epsilon = D("0.0001")
                    middle = m._shomate(branch,temp)
                    left,right = (m._shomate(branch,t) for t in (temp-epsilon,temp+epsilon))
                    self.assertLess(abs((right["h_J_mol"]-left["h_J_mol"])/(2*epsilon)-middle["cp_J_mol_K"]),D("1e-8"))
                    self.assertLess(abs((right["s_standard_J_mol_K"]-left["s_standard_J_mol_K"])/(2*epsilon)-middle["cp_J_mol_K"]/temp),D("1e-10"))

    def test_branches_endpoints_and_unshifted_oxygen_knot(self):
        card = m.reference()
        self.assertEqual(m._branch(card,"O2_g",D("699.999"))["branch_id"],"O2-100-700")
        self.assertEqual(rows(m.calculate(m.request("700","reference")))["O2_g"]["coefficient_branch_id"],"O2-700-2000")
        self.assertEqual(rows(m.calculate(m.request("1000","reference")))["H2_g"]["coefficient_branch_id"],"H2-298-1000")
        diagnostic = m.boundary_diagnostic()
        self.assertNotEqual(D(diagnostic["upper_minus_lower"]["h_J_mol"]),0)
        self.assertNotEqual(D(diagnostic["upper_minus_lower"]["s_standard_J_mol_K"]),0)

    def test_pressure_entropy_and_nernst_sign_without_enthalpy_change(self):
        baseline = m.calculate(m.request("600","reference"))
        shifted = m.calculate(m.request("600","hydrogen_high"))
        self.assertEqual(baseline["reaction"]["delta_h_J_mol"],shifted["reaction"]["delta_h_J_mol"])
        with localcontext(m.context()):
            dgr = D(shifted["reaction"]["delta_g_J_mol"])-D(baseline["reaction"]["delta_g_J_mol"])
            dsr = D(shifted["reaction"]["delta_s_actual_J_mol_K"])-D(baseline["reaction"]["delta_s_actual_J_mol_K"])
            self.assertLess(abs(dgr+m.R*600*D(10).ln()),D("1e-55"))
            self.assertLess(abs(dsr-m.R*D(10).ln()),D("1e-55"))
            self.assertGreater(D(shifted["reaction"]["reversible_voltage_V"]),D(baseline["reaction"]["reversible_voltage_V"]))
            water = m.calculate(m.request("600","water_high"))
            self.assertLess(D(water["reaction"]["reversible_voltage_V"]),D(baseline["reaction"]["reversible_voltage_V"]))

    def test_heat_work_mu_and_two_faraday_closure(self):
        value = m.calculate(m.request("800","all_low"));r = value["reaction"]
        with localcontext(m.context()):
            self.assertLess(abs(D(r["enthalpy_release_J_mol"])-D(r["reversible_electrical_work_J_mol"])-D(r["reversible_heat_rejected_J_mol"])),D("1e-55"))
            self.assertLess(abs(D(r["reversible_voltage_V"])*2*m.FARADAY-D(r["reversible_electrical_work_J_mol"])),D("1e-55"))
            self.assertLess(abs(D(r["stoichiometric_mu_sum_J_mol"])-D(r["delta_g_J_mol"])),D("1e-55"))
            self.assertLess(abs(D(r["delta_g_J_mol"])-D(r["delta_g_standard_J_mol"])-D(r["pressure_gibbs_correction_J_mol"])),D("1e-55"))

    def test_private_context_and_input_immutability(self):
        request = m.request("600","oxygen_high");before=deepcopy(request)
        expected = m.calculate(request)
        hostile = Context(prec=3,Emin=-2,Emax=2,rounding=ROUND_UP,capitals=0,clamp=1,flags=[],traps=[InvalidOperation,Overflow,Inexact])
        with localcontext(hostile):
            self.assertEqual(m.calculate(request),expected)
        self.assertEqual(request,before)

    def test_reject_domains_units_nonfinite_missing_and_extra(self):
        base = m.request("600","reference")
        mutations = [lambda v:v["conditions"].__setitem__("temperature_K","499.999"),
            lambda v:v["conditions"].__setitem__("temperature_K","1000.001"),
            lambda v:v["conditions"].__setitem__("temperature_K",600),
            lambda v:v["conditions"].__setitem__("standard_pressure_Pa","101325"),
            lambda v:v["conditions"].__setitem__("water_product_phase","liquid"),
            lambda v:v["conditions"].__setitem__("gas_model","real_gas"),
            lambda v:v["conditions"]["species_pressures_Pa"].__setitem__("H2_g","0"),
            lambda v:v["conditions"]["species_pressures_Pa"].__setitem__("H2_g","1000001"),
            lambda v:v["conditions"]["species_pressures_Pa"].pop("O2_g"),
            lambda v:v["conditions"]["species_pressures_Pa"].__setitem__("air","100000"),
            lambda v:v["units"].__setitem__("pressure","bar"),
            lambda v:v["reaction_basis"].__setitem__("electron_mol","1"),
            lambda v:v.__setitem__("efficiency","0.8")]
        for change in mutations:
            value=deepcopy(base);change(value)
            with self.assertRaises(ValueError):m.calculate(value)
        for value in ("NaN","Infinity","1e5","-Inf",True,600.,"0"*81):
            with self.assertRaises(ValueError):m.decimal(value)

    def test_source_and_card_drift_refuse_without_file_mutation(self):
        with patch.object(m,"IMPLEMENTATION_SHA256","0"*64):
            with self.assertRaises(ValueError):m.calculate(m.request("600","reference"))
        with patch.object(m,"REFERENCE_SHA256","0"*64):
            with self.assertRaises(ValueError):m.calculate(m.request("600","reference"))
        with self.assertRaises(ValueError):m.strict_json('{"x":1,"x":2}')
        with self.assertRaises(ValueError):m.strict_json('{"x":NaN}')


class StudyProtocol(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec=importlib.util.spec_from_file_location("gas_study",HERE/"scripts/study.py")
        cls.study=importlib.util.module_from_spec(spec)
        with patch.dict(sys.modules,{"gas_thermodynamics_v1":m}):spec.loader.exec_module(cls.study)

    def test_exact_registered_requests_and_mutated_slot_refusal(self):
        requests=self.study.cases()
        self.assertEqual(len(requests),18)
        self.assertEqual(len({r["case_id"] for r in requests}),18)
        self.assertEqual(requests[0]["case_id"],"T500-reference")
        self.assertEqual(requests[-1]["case_id"],"T1000-water_high")
        protocol=m.strict_json((HERE/"protocol.json").read_bytes())
        for mutate in (lambda p:p["case_ids"].pop(),lambda p:p["pressure_profiles_Pa"]["all_high"].__setitem__("H2_g","999999")):
            bad=deepcopy(protocol);mutate(bad)
            with patch.object(m,"strict_json",return_value=bad):
                with self.assertRaises(ValueError):self.study.cases()

    def test_exclusive_evidence_writer_retains_first_bytes(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/"unit.json"
            self.study.write_new(path,{"first":True});before=path.read_bytes()
            with self.assertRaises(FileExistsError):self.study.write_new(path,{"replacement":True})
            self.assertEqual(path.read_bytes(),before)

    def test_required_boundary_failure_is_reported_and_cli_nonzero(self):
        # One wholly manufactured software row; never calculate or capture the
        # registered18-case matrix. The source-freeze boundary is mocked only
        # within this temporary unit fixture.
        for boundary_fails in (False,True):
            with self.subTest(boundary_fails=boundary_fails), tempfile.TemporaryDirectory() as directory:
                root=Path(directory);out=root/"unit-output"
                for name in ("freeze.json","protocol.json","schema.json"):
                    (root/name).write_bytes(b'{"unit_only":true}\n')
                request={"case_id":"manufactured-unit"}
                payload={"payload_id":"0"*64,"unit_only":True}
                stream=io.StringIO()
                with patch.object(self.study,"HERE",root), patch.object(self.study,"freeze_check"), \
                     patch.object(self.study,"cases",return_value=[request]), \
                     patch.object(self.study,"envelope",return_value={"unit_only":True}), \
                     patch.object(m,"calculate",return_value=payload) as calc, \
                     patch.object(m,"boundary_diagnostic") as boundary, \
                     patch.object(sys,"argv",["study.py","run","--out",str(out)]), redirect_stdout(stream):
                    if boundary_fails:boundary.side_effect=ValueError("manufactured fit-boundary diagnostic failure")
                    else:boundary.return_value={"unit_only":True}
                    if boundary_fails:
                        with self.assertRaises(SystemExit) as raised:self.study.main()
                        self.assertEqual(raised.exception.code,1)
                    else:self.study.main()
                    calc.assert_called_once_with(request);boundary.assert_called_once_with()
                summary=m.strict_json(stream.getvalue())
                receipt=m.strict_json((out/"receipt.json").read_bytes())
                self.assertEqual(summary["failed"],0)
                self.assertEqual(summary["succeeded"],1)
                self.assertEqual(summary["fit_boundary_failed"],boundary_fails)
                self.assertEqual(summary["fit_boundary_status"],"failed" if boundary_fails else "complete")
                self.assertEqual(receipt["fit_boundary"]["status"],summary["fit_boundary_status"])
                self.assertTrue((out/"manufactured-unit.json").exists())
                self.assertTrue((out/"manufactured-unit.json.artifact.json").exists())
                if boundary_fails:
                    self.assertEqual(receipt["fit_boundary"]["failure"],{
                        "type":"ValueError","reason":"manufactured fit-boundary diagnostic failure"})
                    self.assertFalse((out/"fit-boundary.json").exists())


if __name__ == "__main__":unittest.main()
