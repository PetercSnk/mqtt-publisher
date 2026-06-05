from datetime import datetime
from typing import List

from sqlalchemy import String, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.extensions import db


class Topic(db.Model):
    """Model for SQLAlchemy. The topic table keeps a record of all MQTT topics
    created by the user.
    """
    __tablename__ = "topic"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(16), unique=True)
    automate: Mapped["Automate"] = relationship(
        back_populates="topic", cascade="all, delete-orphan")
    history: Mapped[List["History"]] = relationship(
        back_populates="topic", cascade="all, delete-orphan")

    @staticmethod
    def create(name):
        """Method for creating new topics. A default automation record is
        assigned during creation.
        """
        newAutomate = Automate()
        newTopic = Topic(name=name, automate=newAutomate)
        db.session.add(newTopic)
        db.session.commit()

    def updateAutomate(self, settings):
        """Method for updating a topics automation settings.
        """
        self.automate.enable = settings["enable"]
        self.automate.start = settings["start"]
        self.automate.intervalHours = settings["intervalHours"]
        self.automate.mode = settings["mode"]
        self.automate.message = settings["message"]
        db.session.commit()

    def __repr__(self):
        return "<Topic {0}>".format(self.name)


class Automate(db.Model):
    """Model for SQLAlchemy. The automate table keeps a record of all
    automation settings created by the user.
    """
    __tablename__ = "automate"
    id: Mapped[int] = mapped_column(primary_key=True)
    topic_id: Mapped[int] = mapped_column(ForeignKey("topic.id"))
    topic: Mapped["Topic"] = relationship(back_populates="automate")
    enable: Mapped[bool] = mapped_column(default=False)
    start: Mapped[datetime] = mapped_column(default=datetime(2030, 1, 1))
    intervalHours: Mapped[int] = mapped_column(default=48)
    mode: Mapped[str] = mapped_column(default="default")
    message: Mapped[int] = mapped_column(default=60)
    __table_args__ = (UniqueConstraint("topic_id"),)

    def __repr__(self):
        return "<Automate {0}:{1}>".format(self.id, self.topic)


class History(db.Model):
    """Model for SQLAlchemy. The History table keeps a record of all messages
    published.
    """
    __tablename__ = "history"
    id: Mapped[int] = mapped_column(primary_key=True)
    topic_id: Mapped[int] = mapped_column(ForeignKey("topic.id"))
    topic: Mapped["Topic"] = relationship(back_populates="history")
    message: Mapped[int]
    execution: Mapped[datetime]

    def __repr__(self):
        return "<History {0}:{1}".format(self.topic, self.execution)
