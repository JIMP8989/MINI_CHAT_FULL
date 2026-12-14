"""Static IPC parity checks; native Tauri E2E remains the runtime authority."""
import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]


def camel(name):
    head, *tail = name.split("_")
    return head + "".join(part.capitalize() for part in tail)


class IpcContractTests(unittest.TestCase):
    def setUp(self):
        rust = (ROOT / "src-tauri/src/main.rs").read_text(encoding="utf-8")
        signatures = re.findall(
            r"#\[tauri::command\]\s*(?:async\s+)?fn\s+(\w+)\s*\(([^)]*)\)",
            rust,
        )
        self.signatures = {
            name: {
                camel(arg)
                for arg in re.findall(r"(?:^|,)\s*(\w+)\s*:", args)
                if arg != "state"
            }
            for name, args in signatures
        }
        handler = re.search(r"generate_handler!\[([^]]+)\]", rust)
        self.assertIsNotNone(handler)
        self.registered = {name.strip() for name in handler.group(1).split(",")}
        api = (ROOT / "docs/10_API.md").read_text(encoding="utf-8")
        table = api.split("## IPC vigente", 1)[1].split("Ejemplo portable:", 1)[0]
        self.documented = {
            name: set() if args == "ninguna" else set(args.split(","))
            for name, args in re.findall(r"^\| (\w+) \| ([^|]+?) \|", table, re.M)
            if name != "Comando"
        }

    def test_all_commands_registered_and_documented(self):
        self.assertEqual(self.registered, set(self.signatures))
        self.assertEqual(self.registered, set(self.documented))

    def test_documented_argument_names_match_rust_camel_case(self):
        self.assertEqual(self.signatures, self.documented)

    def test_frontend_only_invokes_registered_commands(self):
        frontend = (ROOT / "frontend/app.js").read_text(encoding="utf-8")
        invoked = set(re.findall(r'api\.invoke\("([^"]+)"', frontend))
        self.assertTrue(invoked)
        self.assertEqual(invoked - self.registered, set())


if __name__ == "__main__":
    unittest.main()
