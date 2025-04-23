import configparser

def load_db_config(config_file='pgpass.config'):
    # Initialize the configparser
    config = configparser.ConfigParser()

    # Read the config file
    config.read(config_file)

    # Read values from the config file
    db_config = {
        'host': config.get('Database', 'host'),
        'port': config.get('Database', 'port'),
        'dbname': config.get('Database', 'dbname'),
        'user': config.get('Database', 'user'),
        'password': config.get('Database', 'password')
    }

    return db_config
