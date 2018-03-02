
from c2.search.fuzzy.words_for_fuzzy_tool import USE_SQL

if USE_SQL:
    from sqlalchemy import Table, Column, Integer, String, MetaData, ForeignKey
    from sqlalchemy.ext.declarative import declarative_base
    from sqlalchemy.orm import relation, backref
    Base = declarative_base()
else:
    Base = object

class Word(Base):
    """

    """
    __tablename__ = 'words'

    id = Column(Integer, primary_key=True)
    yomi = Column(String, unique=True)

    # original = relation("OriginalWord", order_by=OriginalWord.id, backref="word")

    def __init__(self, yomi):
        self.yomi = yomi

    def __repr__(self):
        return "<Word('%s')>" % (self.yomi,)


class OriginalWord(Base):
    """

    """
    __tablename__ = 'original_words'

    id = Column(Integer, primary_key=True)
    yomi = Column(String)
    org_word = Column(String)
    word_id = Column(Integer, ForeignKey('words.id'))

    word = relation(Word, backref=backref('original_words', order_by=id))

    def __init__(self, yomi, org_word):
        self.yomi = yomi
        self.org_word = org_word

    def __repr__(self):
        return "<OrgWord('%s', '%s')>" % (self.yomi, self.org_word)

