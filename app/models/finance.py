from sqlalchemy import Column
from sqlalchemy import Integer
from sqlalchemy import Boolean
from sqlalchemy import ForeignKey
from sqlalchemy.orm import relationship

from app.database import Base


class MonthlyFinance(Base):
    __tablename__ = "monthly_finance"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer,ForeignKey("users.id",ondelete="CASCADE"),nullable=False)
    month = Column(Integer, nullable=False)
    year = Column(Integer, nullable=False)
    base_income = Column(Integer, nullable=False)
    income = Column(Integer, nullable=False)
    budget = Column(Integer, nullable=False)
    savings_goal = Column(Integer, nullable=False)
    savings = Column(Integer,nullable=False)
    locked = Column(Boolean, default=False)
    user = relationship("User", back_populates="finance")