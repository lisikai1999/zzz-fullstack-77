from sqlalchemy import Column, Integer, String, Boolean, Text, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from .database import Base


class Grammar(Base):
    __tablename__ = "grammars"
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String, nullable=False, unique=True)
    description = Column(Text, default="")
    start_symbol = Column(String, nullable=False, default="S")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc),
                        onupdate=lambda: datetime.now(timezone.utc))
    rules = relationship("ProductionRule", back_populates="grammar", cascade="all, delete-orphan")
    cnf_rules = relationship("CNFRule", back_populates="grammar", cascade="all, delete-orphan")


class ProductionRule(Base):
    __tablename__ = "production_rules"
    id = Column(Integer, primary_key=True, autoincrement=True)
    grammar_id = Column(Integer, ForeignKey("grammars.id", ondelete="CASCADE"), nullable=False)
    lhs = Column(String, nullable=False)
    rhs = Column(String, nullable=False)  # JSON array
    is_terminal = Column(Boolean, nullable=False)
    grammar = relationship("Grammar", back_populates="rules")


class CNFRule(Base):
    __tablename__ = "cnf_rules"
    id = Column(Integer, primary_key=True, autoincrement=True)
    grammar_id = Column(Integer, ForeignKey("grammars.id", ondelete="CASCADE"), nullable=False)
    original_rule_id = Column(Integer, ForeignKey("production_rules.id"), nullable=True)
    lhs = Column(String, nullable=False)
    rhs = Column(String, nullable=False)
    is_terminal = Column(Boolean, nullable=False)
    is_synthetic = Column(Boolean, nullable=False, default=False)
    grammar = relationship("Grammar", back_populates="cnf_rules")


class Corpus(Base):
    __tablename__ = "corpora"
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String, nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    sentences = relationship("Sentence", back_populates="corpus", cascade="all, delete-orphan")


class Sentence(Base):
    __tablename__ = "sentences"
    id = Column(Integer, primary_key=True, autoincrement=True)
    corpus_id = Column(Integer, ForeignKey("corpora.id", ondelete="CASCADE"), nullable=False)
    text = Column(Text, nullable=False)
    tokens = Column(String, nullable=False)  # JSON array
    corpus = relationship("Corpus", back_populates="sentences")
    dep_annotations = relationship("DepAnnotation", back_populates="sentence", cascade="all, delete-orphan")


class DepAnnotation(Base):
    __tablename__ = "dep_annotations"
    id = Column(Integer, primary_key=True, autoincrement=True)
    sentence_id = Column(Integer, ForeignKey("sentences.id", ondelete="CASCADE"), nullable=False)
    head_index = Column(Integer, nullable=False)
    dep_index = Column(Integer, nullable=False)
    relation = Column(String, nullable=False)
    sentence = relationship("Sentence", back_populates="dep_annotations")
