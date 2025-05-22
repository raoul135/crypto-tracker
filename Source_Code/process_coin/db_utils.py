import configparser

def load_db_config(config_file='pgpass.config'):
    import os

    config = configparser.ConfigParser()
    files_read = config.read(config_file)


    # Now rest of your code to read 'Database' section...
    db_config = {
        'host': config.get('Database', 'host'),
        'port': config.get('Database', 'port'),
        'dbname': config.get('Database', 'dbname'),
        'user': config.get('Database', 'user'),
        'password': config.get('Database', 'password')
    }
    return db_config