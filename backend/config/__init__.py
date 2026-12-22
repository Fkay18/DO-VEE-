try:
    # Only needed for local MySQL development; production uses PostgreSQL.
    import pymysql
except ImportError:
    pass
else:
    pymysql.install_as_MySQLdb()
