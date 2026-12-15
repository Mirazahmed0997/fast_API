from database import Base
from sqlalchemy import Column,Integer,String,Boolean

class todos(Base):

    __tablename__= 'todos'

    id=Column(Integer,primary_key=True,index=True)
    title=Column(String)
    description=Column(String)
    priotirty=Column(Integer)
    completed=Column(Boolean,default=False)