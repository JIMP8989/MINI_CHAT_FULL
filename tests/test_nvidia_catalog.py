"""Regression cases for the strict catalog proof; no test launches a GPU."""
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools/certification"))
import nvidia_catalog as nc
from windows_observation import validate_nvidia_signature

# R4's observed PE metadata, not an authorization or Windows trust attestation.
R4 = {"status": "Valid", "signature_type": "Catalog",
      "subject": "CN=Microsoft Windows Hardware Compatibility Publisher, O=Microsoft Corporation, L=Redmond, S=Washington, C=US",
      "thumbprint": "BA3C7053CDAD447B4C9E15ABAECB26F0291EFB92",
      "company": "NVIDIA Corporation", "description": "NVIDIA-SMI 581.57",
      "product": "NVIDIA-SMI 581.57", "original_filename": "", "internal_name": "",
      "file_version": "8.17.15.8157"}
DRIVER = {"DeviceName": "NVIDIA GeForce GTX 1050", "DriverProviderName": "NVIDIA",
          "DriverVersion": "32.0.15.8157", "InfName": "oem3.inf", "IsSigned": True}
INF = ("[Version]\nClassGUID={4d36e968-e325-11ce-bfc1-08002be10318}\n"
       "DriverVer=09/10/2025,32.0.15.8157\nCatalogFile=NV_DISP.CAT\n")


class NvidiaCatalogTests(unittest.TestCase):
    def test_r4_original_rejection_and_metadata_only(self):
        with self.assertRaisesRegex(RuntimeError, "identity not confirmed"):
            validate_nvidia_signature(R4)
        self.assertEqual(nc.metadata_version(R4), "581.57")

    def test_metadata_rejects_each_contradiction(self):
        for change in ({"status": "NotSigned"}, {"status": "HashMismatch"},
                       {"signature_type": "Authenticode"}, {"company": "NVIDIA"},
                       {"subject": "CN=Microsoft Corporation, O=Microsoft Corporation"},
                       {"subject": "CN=Microsoft Windows Hardware Compatibility Publisher, O=Other"},
                       {"original_filename": "other.exe"}, {"internal_name": "other"},
                       {"product": "other"}, {"description": "other"},
                       {"file_version": ""}, {"thumbprint": ""}):
            with self.subTest(change=change), self.assertRaises(RuntimeError):
                nc.metadata_version({**R4, **change})

    def test_inventory_rejects_wrong_or_ambiguous_package(self):
        self.assertEqual(nc.active_driver([DRIVER], R4), DRIVER)
        for rows in ([], [DRIVER, DRIVER], [{**DRIVER, "IsSigned": False}],
                     [{**DRIVER, "DriverProviderName": "Other"}],
                     [{**DRIVER, "DriverVersion": "32.0.15.1111"}],
                     [{**DRIVER, "InfName": "../oem3.inf"}], {}):
            with self.subTest(rows=rows), self.assertRaises(RuntimeError):
                nc.active_driver(rows, R4)

    def test_inf_class_version_and_architecture(self):
        self.assertEqual(nc.catalog_name(INF.encode(), DRIVER["DriverVersion"]), "NV_DISP.CAT")
        self.assertEqual(nc.catalog_name((INF + "CatalogFile.ntamd64=amd64.cat\n").encode("utf-16"),
                                         DRIVER["DriverVersion"]), "amd64.cat")
        for data in (INF.replace("8157", "1111"), INF.replace("NV_DISP.CAT", "../x.cat"),
                     INF.replace("4d36e968", "00000000"), INF + "CatalogFile=other.cat\n",
                     INF + "[Version]\nCatalogFile=other.cat\n"):
            with self.subTest(data=data), self.assertRaises(RuntimeError):
                nc.catalog_name(data.encode(), DRIVER["DriverVersion"])

    def test_inf_native_ansi_and_unicode_are_not_lossily_decoded(self):
        localized = INF + "[Strings]\nDescription=\"Adaptador gráfico\"\n"
        self.assertEqual(nc.catalog_name(localized.encode("cp1252"), DRIVER["DriverVersion"],
                                         ansi_encoding="cp1252"), "NV_DISP.CAT")
        self.assertEqual(nc.catalog_name(localized.encode("utf-16"), DRIVER["DriverVersion"]), "NV_DISP.CAT")
        with self.assertRaises(UnicodeError):
            nc.catalog_name(localized.encode("cp1252"), DRIVER["DriverVersion"], ansi_encoding="ascii")
        with self.assertRaisesRegex(RuntimeError, "NUL"):
            nc.catalog_name((INF + "\x00").encode(), DRIVER["DriverVersion"])

    def test_live_proof_requires_all_membership_commands_and_unchanged_bytes(self):
        import json
        for failure in (None, "trust", "inf", "utility", "hash", "catalog_signer", "sdk_signer", "changed"):
            with self.subTest(failure=failure), tempfile.TemporaryDirectory() as folder:
                root = Path(folder)
                system = root / "Windows"
                smi = system / "System32/nvidia-smi.exe"
                inf = system / "System32/DriverStore/FileRepository/nvhmsi.inf_amd64_abcd/nvhmsi.inf"
                cat = inf.parent / "NV_DISP.CAT"
                store = inf.parent / smi.name
                tool = root / "sdk/signtool.exe"
                for file in (smi, inf, cat, store, tool):
                    file.parent.mkdir(parents=True, exist_ok=True)
                    file.write_bytes(b"utility" if file in (smi, store) else
                                     INF.encode() if file == inf else b"fixture")
                if failure == "hash":
                    store.write_bytes(b"wrong")
                calls = []
                def capture(args, **kwargs):
                    label = "trust" if "/c" not in args else "inf" if args[-1] == inf else "utility"
                    calls.append(label)
                    if failure == label:
                        raise RuntimeError("verification denied")
                    if failure == "changed" and label == "utility":
                        smi.write_bytes(b"changed")
                    return "", ""
                def signature(path, log):
                    if path == tool:
                        return {"status": "NotSigned" if failure == "sdk_signer" else "Valid",
                                "subject": "CN=Microsoft Corporation, O=Microsoft Corporation"}
                    return {**R4, "thumbprint": "0"*40 if failure == "catalog_signer" else R4["thumbprint"]}
                with patch.dict(os.environ, {"SystemRoot": str(system)}), \
                     patch.object(nc, "windows_ps_command", return_value=json.dumps([DRIVER])), \
                     patch.object(nc, "driverstore_inf", return_value=inf), \
                     patch.object(nc, "sdk_signtool", return_value=tool), \
                     patch.object(nc, "signature", side_effect=signature), \
                     patch.object(nc, "checked_capture", side_effect=capture):
                    if failure is not None:
                        with self.assertRaises(RuntimeError):
                            nc.verify_catalog_package(smi, R4)
                    else:
                        result = nc.verify_catalog_package(smi, R4)
                        self.assertEqual(calls, ["trust", "inf", "utility"])
                        self.assertEqual(result["policy"], "WHCP_EXPLICIT_CATALOG_MEMBERSHIP")
                        self.assertEqual(result["smi_version"], "581.57")
                        self.assertEqual(result["utility_sha256"], nc.digest(smi))


    def test_legacy_identity_never_accepts_contradictory_internal_name(self):
        good = {**R4, "original_filename": "nvidia-smi.exe", "internal_name": "nvidia-smi"}
        self.assertEqual(validate_nvidia_signature(good), "MICROSOFT_HARDWARE_COMPATIBILITY")
        with self.assertRaisesRegex(RuntimeError, "identity not confirmed"):
            validate_nvidia_signature({**good, "internal_name": "other.exe"})

    def test_physical_catalog_path_never_launches_unverified_telemetry(self):
        import json
        import physical
        for failure in (None, "proof", "changed_hash", "driver"):
            with self.subTest(failure=failure), tempfile.TemporaryDirectory() as folder:
                system = Path(folder)
                smi = system / "System32/nvidia-smi.exe"
                smi.parent.mkdir()
                smi.write_bytes(b"synthetic utility; never executed")
                proof = {"policy": "WHCP_EXPLICIT_CATALOG_MEMBERSHIP",
                         "utility_sha256": "0"*64 if failure == "changed_hash" else nc.digest(smi),
                         "smi_version": "581.57"}
                with patch.dict(os.environ, {"SystemRoot": str(system)}), \
                     patch.object(physical, "windows_ps_command", return_value=json.dumps(R4)), \
                     patch.object(physical, "verify_catalog_package",
                                  side_effect=RuntimeError("membership denied") if failure == "proof" else None,
                                  return_value=proof) as verify, \
                     patch.object(physical, "gpu_sample",
                                  return_value={"driver": "999.99" if failure == "driver" else "581.57"}) as telemetry:
                    if failure is None:
                        self.assertEqual(physical.smi_path(), smi)
                    else:
                        with self.assertRaises(RuntimeError):
                            physical.smi_path()
                    verify.assert_called_once()
                    if failure in ("proof", "changed_hash"):
                        telemetry.assert_not_called()
                    else:
                        telemetry.assert_called_once()


if __name__ == "__main__":
    unittest.main()
