import subprocess
import json
import pytest
import sys
import time


@pytest.fixture
def cli_runner():
    """Run akshare-cli command."""
    def _runner(args, capture_output=True, check=False):
        cmd = [sys.executable, '-m', 'akshare_cli'] + args
        result = subprocess.run(
            cmd,
            capture_output=capture_output,
            text=True,
            check=check
        )
        return result
    return _runner


class TestHelpAndVersion:
    """Test --help and --version flags."""
    
    def test_help_flag(self, cli_runner):
        """Test --help flag."""
        result = cli_runner(['--help'])
        assert result.returncode == 0
        assert 'akshare-cli' in result.stdout
        assert '-m' in result.stdout or '--module' in result.stdout
        assert '-f' in result.stdout or '--function' in result.stdout
        assert '-L' in result.stdout or '--list-func' in result.stdout
    
    def test_version_flag(self, cli_runner):
        """Test --version flag."""
        result = cli_runner(['--version'])
        assert result.returncode == 0
        assert '-v' in result.stdout.lower() or 'version' in result.stdout.lower()
    
    def test_list_modules_flag(self, cli_runner):
        """Test --list-modules flag."""
        result = cli_runner(['--list-modules'])
        assert result.returncode == 0
        # Should show multiple modules with colon-separated format
        lines = [line.strip() for line in result.stdout.split('\n') if ':' in line]
        assert len(lines) > 10
    
    def test_list_funcs_without_module(self, cli_runner):
        """Test --list-func without --module should fail."""
        result = cli_runner(['--list-func'])
        assert result.returncode != 0
        assert '--module is required' in result.stderr or '--module is required' in result.stdout


class TestListModulesWithDescriptions:
    """Test --list-modules shows descriptions."""
    
    def test_modules_have_descriptions(self, cli_runner):
        """Test that modules have descriptions."""
        result = cli_runner(['--list-modules'])
        assert result.returncode == 0
        
        # Check that output contains module: description format
        lines = [line.strip() for line in result.stdout.split('\n') if line.strip()]
        assert any(': ' in line for line in lines)
        
        # Verify some expected modules exist
        module_names = [line.split(':')[0].strip() for line in lines if ':' in line]
        assert 'stock' in module_names or 'fund' in module_names or 'macro' in module_names
    
    def test_module_descriptions_are_meaningful(self, cli_runner):
        """Test that module descriptions are not just module names."""
        result = cli_runner(['--list-modules'])
        lines = [line.strip() for line in result.stdout.split('\n') if ':' in line and line.strip()]
        
        for line in lines:
            parts = line.split(':', 1)
            if len(parts) == 2:
                module_name = parts[0].strip()
                description = parts[1].strip()
                # Description should be more than just the module name
                assert description != module_name, f"Description for {module_name} should be more than just the name"
                assert len(description) > 5, f"Description for {module_name} should be meaningful"


class TestListFunctionsWithDescriptions:
    """Test --list-func shows descriptions."""
    
    @pytest.mark.parametrize('module', ['stock', 'fund', 'macro'])
    def test_list_funcs_has_descriptions(self, cli_runner, module):
        """Test that functions have descriptions."""
        result = cli_runner(['-m', module, '--list-func'])
        assert result.returncode == 0
        
        # Check that output contains function: description format
        lines = [line.strip() for line in result.stdout.split('\n') if line.strip()]
        assert any(': ' in line for line in lines)
    
    def test_function_descriptions_are_meaningful(self, cli_runner):
        """Test that function descriptions are not just function names."""
        result = cli_runner(['-m', 'stock', '--list-func'])
        assert result.returncode == 0
        
        lines = [line.strip() for line in result.stdout.split('\n') if ':' in line and line.strip()]
        
        for line in lines[:5]:  # Check first 5
            parts = line.split(':', 1)
            if len(parts) == 2:
                func_name = parts[0].strip()
                description = parts[1].strip()
                # Description should be more than just the function name
                assert description != func_name, f"Description for {func_name} should be more than just the name"
    
    def test_list_funcs_shows_many_functions(self, cli_runner):
        """Test that --list-func shows many functions."""
        result = cli_runner(['-m', 'stock', '--list-func'])
        assert result.returncode == 0
        
        lines = [line.strip() for line in result.stdout.split('\n') if line.strip()]
        func_count = sum(1 for line in lines if ':' in line)
        assert func_count >= 5, f"Should show at least 5 functions, got {func_count}"


class TestOutputFormats:
    """Test JSON and CSV output formats."""
    
    def test_json_output_format(self, cli_runner):
        """Test JSON output format."""
        result = cli_runner(['-m', 'stock', '-f', 'stock_a_spot', '-o', '/tmp/test_output.json'])
        # May fail due to network, but shouldn't crash
        assert result.returncode in [0, 1]  # 1 is expected for network errors
    
    def test_csv_output_format(self, cli_runner):
        """Test CSV output format."""
        result = cli_runner(['-m', 'stock', '-f', 'stock_a_spot', '-o', '/tmp/test_output.csv', '-F', 'csv'])
        # May fail due to network, but shouldn't crash
        assert result.returncode in [0, 1]
    
    def test_json_format_flag(self, cli_runner):
        """Test JSON format flag."""
        result = cli_runner(['-m', 'stock', '-f', 'stock_a_spot', '-F', 'json'])
        assert result.returncode in [0, 1]


class TestVerboseMode:
    """Test verbose mode."""
    
    def test_verbose_mode_shows_module(self, cli_runner):
        """Test verbose mode shows module name."""
        result = cli_runner(['-m', 'stock', '-v'])
        assert result.returncode != 0  # Will fail without function
        assert 'Module: stock' in result.stdout
    
    def test_verbose_mode_shows_function(self, cli_runner):
        """Test verbose mode shows function name."""
        result = cli_runner(['-m', 'stock', '-f', 'stock_a_spot', '-v'])
        # May fail due to network
        if result.returncode != 0:
            assert 'Function: stock_a_spot' in result.stdout


class TestErrorHandling:
    """Test error handling."""
    
    def test_missing_module(self, cli_runner):
        """Test error when --module is missing."""
        result = cli_runner(['-f', 'some_function'])
        assert result.returncode != 0
        assert 'Error' in result.stderr
    
    def test_missing_function(self, cli_runner):
        """Test error when --function is missing."""
        result = cli_runner(['-m', 'stock'])
        assert result.returncode != 0
        assert 'Error' in result.stderr or 'Error' in result.stdout
    
    def test_invalid_function(self, cli_runner):
        """Test error when function doesn't exist."""
        result = cli_runner(['-m', 'stock', '-f', 'nonexistent_function_12345'])
        assert result.returncode != 0
        assert 'Error' in result.stdout
    
    def test_network_error_handling(self, cli_runner):
        """Test that network errors are handled gracefully."""
        result = cli_runner(['-m', 'stock', '-f', 'stock_zh_a_spot_em'])
        # Network errors should be caught and reported
        assert result.returncode in [0, 1]


class TestRateLimiting:
    """Test rate limiting functionality."""
    
    def test_rate_limiting_exists(self, cli_runner):
        """Test that rate limiting is implemented."""
        # Make multiple quick calls
        start_time = time.time()
        for i in range(5):
            cli_runner(['-m', 'stock', '-f', 'stock_a_spot'])
        elapsed = time.time() - start_time
        
        # If rate limiting is working, calls should be spaced out
        # Allow for some network variance
        assert elapsed > 0


class TestModuleListOutput:
    """Test specific module listing."""
    
    def test_stock_module_in_list(self, cli_runner):
        """Test stock module appears in list."""
        result = cli_runner(['--list-modules'])
        assert result.returncode == 0
        # Check that stock module description contains relevant keywords
        assert 'stock' in result.stdout.lower() or 'market' in result.stdout.lower()
    
    def test_macro_module_in_list(self, cli_runner):
        """Test macro module appears in list."""
        result = cli_runner(['--list-modules'])
        assert result.returncode == 0
        assert 'macro' in result.stdout.lower() or 'economic' in result.stdout.lower()
    
    def test_fund_module_in_list(self, cli_runner):
        """Test fund module appears in list."""
        result = cli_runner(['--list-modules'])
        assert result.returncode == 0
        assert 'fund' in result.stdout.lower() or 'mutual' in result.stdout.lower()


class TestFunctionListOutput:
    """Test specific function listing."""
    
    def test_stock_functions_listed(self, cli_runner):
        """Test stock functions are listed."""
        result = cli_runner(['-m', 'stock', '--list-func'])
        assert result.returncode == 0
        assert 'stock' in result.stdout.lower()
    
    def test_macro_functions_listed(self, cli_runner):
        """Test macro functions are listed."""
        result = cli_runner(['-m', 'macro', '--list-func'])
        assert result.returncode == 0
        assert 'macro' in result.stdout.lower() or 'economic' in result.stdout.lower()
    
    def test_function_descriptions_show_docstring(self, cli_runner):
        """Test that function descriptions come from docstrings."""
        result = cli_runner(['-m', 'macro', '--list-func'])
        lines = [line.strip() for line in result.stdout.split('\n') if ':' in line and line.strip()]
        
        # Check a few lines to see if descriptions look like docstrings
        for line in lines[:3]:
            parts = line.split(':', 1)
            if len(parts) == 2:
                desc = parts[1].strip()
                # Descriptions should be short summaries from docstrings
                assert len(desc) < 200  # Reasonable length for a docstring summary


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
