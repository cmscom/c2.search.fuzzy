# coding: utf-8

import bisect
from persistent import Persistent

from Products.CMFCore.utils import getToolByName
from Products.CMFCore.utils import UniqueObject
from OFS.SimpleItem import SimpleItem
from Globals import InitializeClass

try:
    import MeCab
    from c2.splitter.mecabja.mecab import get_wakati_only_part
    HAS_MECAB = True
except ImportError:
    HAS_MECAB =False

try:
    import sqlalchemy
    import psycopg2
    USE_SQL = True
except ImportError:
    USE_SQL = False

if USE_SQL:
    from sqlalchemy.orm import sessionmaker
    from sqlalchemy import MetaData
    from sqlalchemy import create_engine
    from c2.search.fuzzy.words_for_fuzzy_model import Base


def _s_uni(s):
    assert isinstance(s, basestring)
    if not isinstance(s, unicode):
        s = s.decode('utf-8')
    return s

def _normalize(s):
    assert isinstance(s, basestring)
    su = _s_uni(s)
    su_lower = su.lower()
    return su_lower

class FuzzyBase(SimpleItem):
    """
    """
    def __init__(self):
        self.words = []

    def adds(self, xs):
        for y, x in xs:
            self.add(y, x)

    def get_all_yomi(self):
        words = list(y for y, li in self.words) # TODO: list ok?
        return words

    def get_all_dic(self):
        words = self.words
        return dict((y, k) for y, k in words)

    def get_index(self, x):
        words = self.words
        if x in words:
            return bisect.bisect_left(words, x)
        else:
            return None

    def length(self):
        return len(self.words)

    def wakati_part(self, txt, part=None):
        if part is None:
            part = ("名詞", "動詞")
        if HAS_MECAB:
            part_adaptor = MeCab.Tagger()
            return get_wakati_only_part(txt, adaptor=part_adaptor, part=part)
        else:
            return ((t, t) for t in _normalize(txt).split())

    def _sub_process(self, txt):
        for p, y in self.wakati_part(txt):
            if p:
                #TODO: use NLTK if ascii
                yomi = _normalize(y) #To base form
                prototype = _s_uni(p.lower())
                yield yomi, prototype

    def _process(self, text):
        if isinstance(text, basestring):
            txt = text
        else:
            txt = ' '.join(text)
        return self._sub_process(txt)

    def _get_all_indexes_text(self):
        catalog = getToolByName(self, "portal_catalog")
        items = catalog()
        for item in items:
            obj = item.getObject()
            try:
                text = obj.SearchableText()
                yield text
            except AttributeError:
                pass

    def _get_indexes_data(self):
        for text in self._get_all_indexes_text():
            yield self._process(text)

    def _add_index(self, index_data):
        for texts in index_data:
            for yomi, word in texts:
                self.add(yomi, word)

    def add_index_form_text(self, text):
        for yomi, word in self._process(text):
            self.add(yomi, word)

    def _add_index_all(self, index_obj):
        self.words = index_obj

    def _create_all_index_obj(self, index_data):
        words_dict = dict()
        for texts in index_data:
            for yomi, word in texts:
                assert isinstance(yomi, unicode)
                assert isinstance(word, unicode)
                if len(yomi) < 3: # ignore if less than 3 character
                    continue
                words_dict.setdefault(yomi, set()).add(word)
        words_orderd_list = sorted((y, s) for y, s in words_dict.items())
        return words_orderd_list


class WordsForFuzzy(UniqueObject, FuzzyBase, Persistent):
    """

    """
    id = 'words_for_fuzzy'
    meta_type= 'Words for Fuzzy'
    plone_tool = 1

    def add(self, y, x):
        assert isinstance(x, unicode)
        assert isinstance(y, unicode)
        if len(y) < 3: # ignore if less than 3 character
            return None
        words_tuple = self.words
        if y not in set(self.get_all_yomi()):
            bisect.insort_left(words_tuple, (y, set([x])))
            self._p_changed = True
        else:
            words_tuple[bisect.bisect_left(words_tuple, (y,))][1].add(x)
            # default type を使えば、これだけで十分行けるか？
            self._p_changed = True

    def remove(self):
        self.words = []
        self._p_changed = True

    def rebuild(self):
        index_data = self._get_indexes_data()
        index_obj = self._create_all_index_obj(index_data)
        self.remove()
        self._add_index_all(index_obj)
        self._p_changed = True
#        self._add_index(index_data)

class WordsForFuzzyBySQL(FuzzyBase):
    """
    """
    id = 'words_for_fuzzy_by_sql'
    meta_type= 'Words for Fuzzy by SQL'
    plone_tool = 1

    def __init__(self):
        # engine = self.get_engine()
        # if engine:
        #     self.init_db(engine)
        #     session = self.get_session(engine)

        # cursor = con.cursor()
        # table = con.execute("""PRAGMA table_info(words)""")
        # import pdb; pdb.set_trace()
        #
        # cursor.execute("""CREATE TABLE words(
        #     word TEXT UNIQUE,
        #     PRIMARY KEY (word)
        #     )""")
        # cursor.execute("""CREATE INDEX word_index ON words (word)
        #     """)
        # con.commit()
        # cursor.close()
        # self.db_session = session
        super(WordsForFuzzyBySQL, self).__init__()

    # def get_engine(self):
    #     if not USE_SQL:
    #         return None
    #     engine = create_engine('sqlite:////Users/terapyon/dev/plone/414/zinstance/var/fuzzy.db',
    #                            echo=True)
    #     return engine
    #
    # def get_session(self, engine):
    #     Session = sessionmaker(bind=engine)
    #     return Session
    #
    # def init_db(self, engine):
    #     metadata = Base.metadata
    #     metadata.create_all(bind=engine)


    def add(self, y, x):
        assert isinstance(x, unicode) # x is Original character
        assert isinstance(y, unicode) # y is yomi
        if len(y) < 3: # ignore if less than 3 character
            return None

        # # get SQL connection
        # con = self.db_connection
        # cursor = con.cursor()
        #
        # # insert data
        # cursor.execute("""INSERT INTO words VALUES(%s);""" % (word,))
        #
        # # commit
        # con.commit()
        # cursor.close()


        # words_tuple = self.words
        # if y not in set(self.get_all_yomi()):
        #     bisect.insort_left(words_tuple, (y, set([x])))
        #     self._p_changed = True
        # else:
        #     words_tuple[bisect.bisect_left(words_tuple, (y,))][1].add(x)
        #     # default type を使えば、これだけで十分行けるか？
        #     self._p_changed = True

    def remove(self):
        # all record remove
        # get SQL connection
        # commit
        pass
        # self.words = []
        # self._p_changed = True

    def rebuild(self):
        index_data = self._get_indexes_data()
        index_obj = self._create_all_index_obj(index_data)
        self.remove()
        self._add_index_all(index_obj)

InitializeClass(WordsForFuzzy)
InitializeClass(WordsForFuzzyBySQL)
