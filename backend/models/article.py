from sqlalchemy import Column, Integer, String, Text, DateTime, Enum, Boolean, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from core.database import Base
from enum import Enum as PyEnum

class ArticleLanguage(PyEnum):
    en = "en"
    cn = "cn"

class ArticleDifficulty(PyEnum):
    easy = "easy"
    medium = "medium"
    hard = "hard"

class ArticlePracticeType(PyEnum):
    general = "general"
    pinyin = "pinyin"
    punctuation = "punctuation"
    long_sentence = "long_sentence"
    english_tech = "english_tech"

class Article(Base):
    __tablename__ = "articles"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    content = Column(Text, nullable=False)
    lang = Column(Enum(ArticleLanguage), nullable=False)
    category_id = Column(Integer, ForeignKey("article_categories.id"))
    author_id = Column(Integer, ForeignKey("users.id"))
    is_public = Column(Boolean, default=True)
    difficulty = Column(Enum(ArticleDifficulty), nullable=True)
    char_count = Column(Integer, nullable=False)
    word_count = Column(Integer, nullable=False)
    ai_generated = Column(Boolean, default=False)
    ai_prompt = Column(Text, nullable=True)
    practice_type = Column(Enum(ArticlePracticeType), default=ArticlePracticeType.general)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    category = relationship("ArticleCategory", back_populates="articles")
    author = relationship("User", back_populates="articles")
    favorites = relationship("ArticleFavorite", back_populates="article")