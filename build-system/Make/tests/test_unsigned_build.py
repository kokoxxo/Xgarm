import argparse
import contextlib
import io
from pathlib import Path
import sys
import types
import unittest
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
# VM management is unrelated to these archive tests and imports macOS-only fcntl.
with mock.patch.dict(sys.modules, {'TartBuild': types.ModuleType('TartBuild')}):
    import Make


class UnsignedBuildTests(unittest.TestCase):
    def make_command_line(self):
        with mock.patch.object(Make, 'BuildEnvironment') as environment:
            environment.return_value.bazel_path = '/fake/bazel'
            command_line = Make.BazelCommandLine('/fake/bazel', False, False, None)
        command_line.set_configuration('release_arm64')
        command_line.set_build_number(1)
        return command_line

    def invocation(self, command_line):
        with mock.patch.object(Make, 'call_executable') as execute, contextlib.redirect_stdout(io.StringIO()):
            command_line.invoke_build()
        return execute.call_args.args[0]

    def test_unsigned_device_build_disables_signatures_and_profiles_together(self):
        command_line = self.make_command_line()
        command_line.set_unsigned()
        invocation = self.invocation(command_line)
        self.assertIn('--//Telegram:disableProvisioningProfiles', invocation)
        self.assertIn('--features=disable_legacy_signing', invocation)
        self.assertIn('--ios_multi_cpus=arm64', invocation)

    def test_normal_device_build_keeps_signing_enabled(self):
        invocation = self.invocation(self.make_command_line())
        self.assertNotIn('--//Telegram:disableProvisioningProfiles', invocation)
        self.assertNotIn('--features=disable_legacy_signing', invocation)

    def test_unsigned_configuration_never_loads_signing_material(self):
        arguments = argparse.Namespace(unsigned=True)
        with mock.patch.object(Make, 'DirectoryCodesigningSource') as profiles:
            data = Make.resolve_codesigning(arguments, '/unused', None, '/unused', None)
        profiles.assert_not_called()
        self.assertEqual(data.aps_environment, '')
        self.assertFalse(data.use_xcode_managed_codesigning)

    def test_unsigned_signing_source_is_exclusive(self):
        parser = argparse.ArgumentParser()
        Make.add_codesigning_common_arguments(parser, allow_unsigned=True)
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            parser.parse_args(['--configurationPath', 'config.json', '--unsigned', '--xcodeManagedCodesigning'])


if __name__ == '__main__':
    unittest.main()
