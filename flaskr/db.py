import mysql.connector
import click
from flask import current_app, g

def get_db():
    if 'db' not in g:
        g.db = mysql.connector.connect(
            host=current_app.config['MYSQL_HOST'],
            user=current_app.config['MYSQL_USER'],
            password=current_app.config['MYSQL_PASSWORD'],
            database=current_app.config['MYSQL_DB'],
            autocommit=False
        )
    return g.db


def close_db(e=None):
    db = g.pop('db', None)
    if db is not None:
        print("closing db connection")
        db.close()

def init_db():
    db = get_db()
    cursor = db.cursor()

    with current_app.open_resource('schema.sql') as f:
        sql = f.read().decode('utf-8')

    # Split on semicolons and execute statements individually
    statements = [s.strip() for s in sql.split(';') if s.strip()]

    for statement in statements:
        cursor.execute(statement)

    db.commit()
    cursor.close()

def init_app(app):
    app.teardown_appcontext(close_db)
    app.cli.add_command(init_db_command)

@click.command('init-db')
def init_db_command():
    """Clear existing data and create new tables."""
    init_db()
    click.echo('Initialized the database.')

