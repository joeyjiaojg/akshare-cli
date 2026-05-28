import click
import pandas as pd
import json
import akshare as ak
import sys
import time
import functools


# Rate limiting for akshare API calls
RATE_LIMIT_DELAY = 2  # seconds between requests
request_times = []


def rate_limit(func):
    """Rate limit decorator for akshare API calls."""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        now = time.time()
        # Remove requests older than 1 second
        request_times[:] = [t for t in request_times if now - t < 1]
        # Enforce rate limit
        while len(request_times) >= 100:  # Limit to 100 recent requests
            request_times.pop(0)
            time.sleep(RATE_LIMIT_DELAY)
        request_times.append(now)
        return func(*args, **kwargs)
    return wrapper


def get_available_functions(module_name):
    """Get available functions in a specific akshare module."""
    available = []
    for name in dir(ak):
        if name.startswith(module_name + '_') or name == module_name:
            obj = getattr(ak, name)
            if callable(obj):
                available.append(name)
    return sorted(available)


def get_available_modules():
    """Get available modules in akshare with descriptions."""
    module_descriptions = {
        'stock': 'Stock market data (prices, fundamentals, real-time quotes)',
        'fund': 'Fund data (mutual funds, ETFs, REITs)',
        'futures': 'Futures market data (contracts, prices, volume)',
        'bond': 'Bond market data (government, corporate bonds)',
        'macro': 'Macroeconomic indicators (GDP, inflation, employment)',
        'bank': 'Banking data (interest rates, financial metrics)',
        'index': 'Index data (CSI, SSE, global indices)',
        'forex': 'Foreign exchange rates',
        'crypto': 'Cryptocurrency data (prices, market cap)',
        'currency': 'Foreign currency exchange rates',
        'economic': 'Economic calendar and news',
        'commodity': 'Commodity prices (gold, oil, agricultural)',
        'news': 'Financial news and articles',
        'movie': 'Movie box office data',
        'fortune': 'Fortune 500 company data',
        'option': 'Options market data',
        'cal': 'Calendar and trading days',
        'tool': 'Utility functions and tools',
        'datasets': 'Public datasets and research data',
        'nlp': 'NLP and text analysis tools',
        'article': 'Article and content analysis',
        'request': 'HTTP request utilities',
        'other': 'Miscellaneous financial data',
        'qhkc_web': 'Qhkc web data (futures, bonds)',
        'rate': 'Interest rate data',
        'reits': 'REITs specific data',
        'fx': 'Forex and currency data',
        'event': 'Corporate events and announcements',
        'exceptions': 'Error handling utilities',
        'spot': 'Spot market data',
        'stock_feature': 'Stock features and indicators',
        'stock_fundamental': 'Stock fundamental analysis data',
        'air': 'Air quality and environmental data',
        'qdii': 'QDII fund data',
        'utils': 'Utility functions',
    }
    modules = []
    for name in dir(ak):
        if name.startswith('_') or name == 'ak':
            continue
        obj = getattr(ak, name)
        if isinstance(obj, type(ak)):
            desc = module_descriptions.get(name, f'Module for {name.lower()} related data')
            modules.append((name, desc))
    return sorted(modules, key=lambda x: x[0])


@click.command()
@click.option('--module', '-m', help='Akshare module (e.g., stock, fund, bond, macro)')
@click.option('--function', '-f', help='Function name to call')
@click.option('--output', '-o', help='Output file')
@click.option('--fmt', '-F', type=click.Choice(['json', 'csv']), default='json', help='Output format')
@click.option('--verbose', '-v', is_flag=True, help='Verbose output')
@click.option('--list-func', '-L', is_flag=True, help='List available functions in a specific module (shows function names with descriptions)')
@click.option('--list-modules', is_flag=True, help='List all available akshare modules with descriptions of what each module provides')
@click.option('--help', '-h', is_flag=True, help='Show help')
@click.version_option()
def main(module, function, output, fmt, verbose, list_func, list_modules, help):
    """
    AkShare CLI - Command line interface for akshare library
    """
    if help:
        click.echo(__doc__)
        click.echo("\nExamples:")
        click.echo("  akshare-cli -m stock --function stock_zh_a_spot_em -o stocks.json")
        click.echo("  akshare-cli -m fund -L")
        click.echo("  akshare-cli -m macro --function macro_china_gdp")
        return

    if list_modules:
        for mod_name, desc in get_available_modules():
            click.echo(f"{mod_name}: {desc}")
        return

    if list_func:
        if not module:
            click.echo("Error: --module is required to list functions")
            sys.exit(1)
        available = get_available_functions(module)
        if available:
            for func in available[:20]:
                func_obj = getattr(ak, func)
                doc = func_obj.__doc__ or ""
                # Extract description from docstring
                lines = doc.strip().split('\n')
                if lines:
                    desc = lines[0].strip()
                else:
                    # Generate a meaningful description
                    desc = f"{func} data retrieval function"
                click.echo(f"  - {func}: {desc}")
            if len(available) > 20:
                click.echo(f"  ... and {len(available) - 20} more")
        else:
            click.echo(f"No functions found in module '{module}'")
        return

    if verbose:
        click.echo(f"Module: {module}")
        click.echo(f"Function: {function}")

    # Get the function
    if not function:
        click.echo(f"Error: --function is required for module '{module}'")
        click.echo(f"Available functions: {', '.join(get_available_functions(module))}")
        sys.exit(1)

    func = getattr(ak, function, None)
    if func is None:
        click.echo(f"Error: Function '{function}' not found in akshare")
        click.echo(f"Available functions: {', '.join(get_available_functions(module))}")
        sys.exit(1)

    try:
        result = rate_limit(func)()
        
        if isinstance(result, pd.DataFrame):
            if output:
                if fmt == 'json':
                    result.to_json(output, orient='records', force_ascii=False, indent=2)
                elif fmt == 'csv':
                    result.to_csv(output, index=False)
                click.echo(f"Saved to {output}")
            else:
                if fmt == 'json':
                    click.echo(result.to_json(orient='records', force_ascii=False, indent=2))
                elif fmt == 'csv':
                    click.echo(result.to_csv(index=False))
        else:
            click.echo(json.dumps(result, ensure_ascii=False, indent=2))
    except Exception as e:
        click.echo(f"Error executing function: {e}", err=True)
        sys.exit(1)


if __name__ == '__main__':
    main()
