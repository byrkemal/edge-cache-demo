import click
from sync_logic import run_sync

@click.group()
def cli():
    """Market Kasası CLI"""
    pass

@cli.command()
def sync():
    """Merkez depo ile çift yönlü senkronizasyonu başlatır."""
    click.echo("Manuel senkronizasyon başlatılıyor...")
    run_sync()

if __name__ == '__main__':
    cli()