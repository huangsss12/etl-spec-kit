"""Check discoverability, packaged references, and absence of scaffold artifacts."""

import re
import unittest

from etl_spec_kit.installer import SKILLS, skill_names


class SkillPackageTests(unittest.TestCase):
    def test_all_skill_metadata_and_links_are_valid(self):
        for name in skill_names():
            with self.subTest(name=name):
                root = SKILLS / name
                text = (root / "SKILL.md").read_text(encoding="utf-8")
                self.assertRegex(text, rf"\A---\nname: {re.escape(name)}\ndescription: .+\n---\n")
                self.assertNotIn("[TODO", text)
                for link in re.findall(r"\]\(([^)]+)\)", text):
                    self.assertTrue((root / link).is_file(), link)
                metadata = (root / "agents/openai.yaml").read_text(encoding="utf-8")
                self.assertIn(f"${name}", metadata)
                self.assertNotIn("allow_implicit_invocation: false", metadata)


if __name__ == "__main__":
    unittest.main()
