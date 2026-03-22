"""
Unit tests for issue #3010: Empty environment configuration guard in persist_env.

Tests verify that persist_env() properly handles empty config dicts by:
- Warning the user and prompting for confirmation in interactive environments
- Auto-aborting in non-interactive environments (CI, piped stdin)
- Returning False on abort to allow callers to handle the failure
- Preserving existing config when user declines confirmation
"""

import json
import os
import shutil
import sys
import tempfile
import unittest
from unittest.mock import MagicMock, patch, mock_open

# Import the functions to test
from metaflow.cmd.configure_cmd import persist_env, get_config_path


class TestPersistEnvEmptyConfigGuard(unittest.TestCase):
    """Test suite for persist_env empty config guard."""

    def setUp(self):
        """Create a temporary directory for test config files."""
        self.tmpdir = tempfile.mkdtemp()
        self.config_path = os.path.join(self.tmpdir, "config.json")
        self.profile = ""

    def tearDown(self):
        """Clean up temporary directory."""
        shutil.rmtree(self.tmpdir, ignore_errors=True)

    def test_nonempty_config_persisted_without_prompt(self):
        """Non-empty config should be written directly without any prompt."""
        env_dict = {"KEY1": "value1", "KEY2": "value2"}

        with patch("metaflow.cmd.configure_cmd.METAFLOW_CONFIGURATION_DIR", self.tmpdir):
            with patch("metaflow.cmd.configure_cmd.click.get_text_stream"):
                with patch("metaflow.cmd.configure_cmd.click.confirm") as mock_confirm:
                    result = persist_env(env_dict, self.profile)

        assert result is True, "persist_env should return True on successful write"
        assert not mock_confirm.called, "click.confirm should not be called for non-empty config"
        assert os.path.exists(self.config_path), "Config file should exist"

        with open(self.config_path) as f:
            saved = json.load(f)
        assert saved == env_dict, f"Config should match input: {saved} != {env_dict}"

    def test_empty_dict_interactive_user_confirms(self):
        """Empty config + interactive TTY + user confirms → should write empty config."""
        env_dict = {}

        with patch("metaflow.cmd.configure_cmd.METAFLOW_CONFIGURATION_DIR", self.tmpdir):
            mock_stdin = MagicMock()
            mock_stdin.isatty.return_value = True
            with patch("metaflow.cmd.configure_cmd.click.get_text_stream", return_value=mock_stdin):
                with patch("metaflow.cmd.configure_cmd.click.confirm", return_value=True) as mock_confirm:
                    result = persist_env(env_dict, self.profile)

        assert result is True, "persist_env should return True when user confirms"
        assert mock_confirm.called, "click.confirm should be called for empty config in interactive mode"
        assert os.path.exists(self.config_path), "Config file should exist after confirmation"

        with open(self.config_path) as f:
            saved = json.load(f)
        assert saved == {}, f"Config should be empty: {saved}"

    def test_empty_dict_interactive_user_declines(self):
        """Empty config + interactive TTY + user declines → config unchanged."""
        # Pre-existing config
        existing_config = {"EXISTING_KEY": "existing_value"}
        with open(self.config_path, "w") as f:
            json.dump(existing_config, f)

        env_dict = {}

        with patch("metaflow.cmd.configure_cmd.METAFLOW_CONFIGURATION_DIR", self.tmpdir):
            mock_stdin = MagicMock()
            mock_stdin.isatty.return_value = True
            with patch("metaflow.cmd.configure_cmd.click.get_text_stream", return_value=mock_stdin):
                with patch("metaflow.cmd.configure_cmd.click.confirm", return_value=False) as mock_confirm:
                    result = persist_env(env_dict, self.profile)

        assert result is False, "persist_env should return False when user declines"
        assert mock_confirm.called, "click.confirm should be called for empty config in interactive mode"

        # Verify existing config is unchanged
        with open(self.config_path) as f:
            saved = json.load(f)
        assert saved == existing_config, f"Config should be unchanged: {saved} != {existing_config}"

    def test_empty_dict_non_interactive_auto_abort(self):
        """Empty config + non-interactive → auto-abort without confirmation."""
        env_dict = {}

        with patch("metaflow.cmd.configure_cmd.METAFLOW_CONFIGURATION_DIR", self.tmpdir):
            mock_stdin = MagicMock()
            mock_stdin.isatty.return_value = False
            with patch("metaflow.cmd.configure_cmd.click.get_text_stream", return_value=mock_stdin):
                with patch("metaflow.cmd.configure_cmd.click.confirm") as mock_confirm:
                    result = persist_env(env_dict, self.profile)

        assert result is False, "persist_env should return False in non-interactive mode"
        assert not mock_confirm.called, "click.confirm should not be called in non-interactive mode"
        assert not os.path.exists(self.config_path), "Config file should not be created in non-interactive abort"

    def test_none_treated_as_empty(self):
        """None should be normalized to {} and trigger the empty guard."""
        env_dict = None

        with patch("metaflow.cmd.configure_cmd.METAFLOW_CONFIGURATION_DIR", self.tmpdir):
            mock_stdin = MagicMock()
            mock_stdin.isatty.return_value = False
            with patch("metaflow.cmd.configure_cmd.click.get_text_stream", return_value=mock_stdin):
                result = persist_env(env_dict, self.profile)

        assert result is False, "persist_env should return False when env_dict is None in non-interactive mode"
        assert not os.path.exists(self.config_path), "Config file should not be created when abort due to None"

    def test_named_profile_path_respected(self):
        """Named profiles should use separate config files."""
        profile_name = "production"
        profile_path = os.path.join(self.tmpdir, f"config_{profile_name}.json")
        env_dict = {"KEY": "value"}

        with patch("metaflow.cmd.configure_cmd.METAFLOW_CONFIGURATION_DIR", self.tmpdir):
            with patch("metaflow.cmd.configure_cmd.click.get_text_stream"):
                with patch("metaflow.cmd.configure_cmd.click.confirm"):
                    result = persist_env(env_dict, profile_name)

        assert result is True, "persist_env should succeed"
        assert os.path.exists(profile_path), f"Profile config file should exist at {profile_path}"
        assert not os.path.exists(self.config_path), "Default config path should not be used for named profile"

        with open(profile_path) as f:
            saved = json.load(f)
        assert saved == env_dict, "Named profile config should match input"


if __name__ == "__main__":
    unittest.main()
