import click
import pandas as pd
import json
import akshare as ak


@click.command()
@click.option('--module', '-m', required=True, help='Akshare module (e.g., stock, fund, bond, macro)')
@click.option('--function', help='Function name to call')
@click.option('--output', '-o', help='Output file')
@click.option('--fmt', '-F', type=click.Choice(['json', 'csv']), default='json', help='Output format')
@click.option('--verbose', is_flag=True, help='Verbose output')
@click.version_option()
def main(module, function, output, fmt, verbose):
    """
    AkShare CLI - Command line interface for akshare library
    """
    if verbose:
        click.echo(f"Module: {module}")
        click.echo(f"Function: {function}")

    # Get the module
    if hasattr(ak, function):
        func = getattr(ak, function)
        result = func()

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
    else:
        click.echo(f"Function '{function}' not found in akshare")


if __name__ == '__main__':
    main()
