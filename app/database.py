from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# If using postgresql
# SQLALCHEMY_DATABASE_URL = 'postgresql://postgres:test1234!@localhost/TodoApplicationDatabase'
# engine = create_engine(SQLALCHEMY_DATABASE_URL)

# If using sqlite
SQLALCHEMY_DATABASE_URL = 'sqlite:///./app.db'
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={'check_same_thread': False})

# If using mysql
# SQLALCHEMY_DATABASE_URL = 'mysql+pymysql://root:%40Ej725267@127.0.0.1:3306/TodoApplicationDatabase'
# engine = create_engine(SQLALCHEMY_DATABASE_URL)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()
