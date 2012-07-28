# coding: utf-8

import bisect
from persistent import Persistent

from Products.CMFCore.utils import getToolByName
from Products.CMFCore.utils import UniqueObject
from OFS.SimpleItem import SimpleItem
from Globals import InitializeClass

import MeCab
from c2.splitter.mecabja.mecab import get_wakati_only_part

class WordsForFuzzy(UniqueObject, SimpleItem, Persistent):
    """

    """
    id = 'words_for_fuzzy'
    meta_type= 'Words for Fuzzy'
    plone_tool = 1

    def __init__(self):
        self.words = []

    def add(self, x):
        assert isinstance(x, unicode)
        words = self.words
        if x not in words:
            bisect.insort_left(words, x)
            self._p_changed = True

    def adds(self, xs):
        for x in xs:
            self.add(x)

    def remove(self):
        self.words = []
        self._p_changed = True

    def get_all(self):
        words = self.words
        return words

    def get_index(self, x):
        words = self.words
        if x in words:
            return bisect.bisect_left(words, x)
        else:
            return None

    def length(self):
        return len(self.words)

    def _wakati_part(self, txt, part=["名詞", "動詞"]):
        part_adaptor = MeCab.Tagger()
        return get_wakati_only_part(txt, adaptor=part_adaptor, part=part)

    def _process(self, text):
        if isinstance(text, basestring):
            txt = text
        else:
            txt = ' '.join(text)
        return (p for p, y in self._wakati_part(txt) if p)

    def _get_all_indexes_text(self):
        catalog = getToolByName(self, "portal_catalog")
        items = catalog(portal_type="Document")
        for item in items:
            obj = item.getObject()
#            import pdb; pdb.set_trace()
            text = obj.SearchableText()
            yield text

    def _get_indexes_data(self):
        for text in self._get_all_indexes_text():
            yield self._process(text)

    def rebuild(self):
        self.remove()
        index_data = self._get_indexes_data()
#        index_data = [[u'test', u'terada'], [u'manabu']]
        data = set()
        for texts in index_data:
            for text in texts:
                if not isinstance(text, unicode):
                    text = text.decode('utf-8')
                data.add(text)
        self.adds(data)


InitializeClass(WordsForFuzzy)

