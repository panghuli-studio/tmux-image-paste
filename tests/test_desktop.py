import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from desktop import core


class DesktopTests(unittest.TestCase):
    def test_destination_and_ssh_port_are_separate_arguments(self):
        config = core.validate_config({"host": "person@example.com", "ssh_port": 2222})
        self.assertEqual(core.ssh_args(config)[-2:], ["-p", "2222"])
        self.assertEqual(core.ssh_args(config, copy=True)[-2:], ["-P", "2222"])

    def test_ssh_alias_keeps_its_configured_port(self):
        config = core.validate_config({"host": "work-vps"})
        self.assertNotIn("-p", core.ssh_args(config))

    def test_shell_metacharacters_are_rejected(self):
        for host in ["-Fmalicious", "example.com;id", "host $(id)", "a\nb"]:
            with self.assertRaises(ValueError):
                core.validate_config({"host": host})

    def test_nonprivileged_channel_ports(self):
        with self.assertRaises(ValueError):
            core.validate_config({"host": "work", "port": 22})
        self.assertEqual(core.validate_config({"host": "work", "ssh_port": 22})["ssh_port"], 22)

    def test_windows_uses_local_application_data(self):
        with (
            patch("desktop.core.platform.system", return_value="Windows"),
            patch.dict(os.environ, {"LOCALAPPDATA": "/tmp/local-app-data"}),
        ):
            self.assertEqual(core.base_dir(), Path("/tmp/local-app-data/tmux-image-paste"))

    def test_configuration_is_private_and_round_trips(self):
        with (
            tempfile.TemporaryDirectory() as directory,
            patch("desktop.core.base_dir", return_value=Path(directory)),
        ):
            config = core.validate_config({"host": "work", "port": 29339, "remote_port": 39339})
            core.save_config(config)
            self.assertEqual(core.load_config(), config)
            if os.name != "nt":
                self.assertEqual((Path(directory) / "config.json").stat().st_mode & 0o777, 0o600)


if __name__ == "__main__":
    unittest.main()
