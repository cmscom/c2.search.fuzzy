# coding: utf-8

import bisect
from persistent import Persistent

from Products.CMFCore.utils import getToolByName
from Products.CMFCore.utils import UniqueObject
from OFS.SimpleItem import SimpleItem
from Globals import InitializeClass

import MeCab
from c2.splitter.mecabja.mecab import get_wakati_only_part

def _s_uni(s):
    if not isinstance(s, unicode):
        s = s.decode('utf-8')
    return s

class WordsForFuzzy(UniqueObject, SimpleItem, Persistent):
    """

    """
    id = 'words_for_fuzzy'
    meta_type= 'Words for Fuzzy'
    plone_tool = 1

    def __init__(self):
        self.words = []

    def add(self, y, x):
        assert isinstance(x, unicode)
        assert isinstance(y, unicode)
        if len(y) < 2: # ignore if less than 3 character
            return None
        words_tuple = self.words
        if y not in self.get_all_yomi():
            bisect.insort_left(words_tuple, (y, set([x])))
            self._p_changed = True
        else:
            words_tuple[bisect.bisect_left(words_tuple, (y,))][1].add(x)
            # default type を使えば、これだけで十分行けるか？
            self._p_changed = True

    def adds(self, xs):
        for y, x in xs:
            self.add(y, x)

    def remove(self):
        self.words = []
        self._p_changed = True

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

    def wakati_part(self, txt, part=["名詞", "動詞"]):
        part_adaptor = MeCab.Tagger()
        return get_wakati_only_part(txt, adaptor=part_adaptor, part=part)

    def _process(self, text):
        if isinstance(text, basestring):
            txt = text
        else:
            txt = ' '.join(text)
        return ((_s_uni(y), _s_uni(p)) for p, y in
                            self.wakati_part(txt) if p)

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

    def rebuild(self):
        self.remove()
        index_data = self._get_indexes_data()
        self._add_index(index_data)


InitializeClass(WordsForFuzzy)

