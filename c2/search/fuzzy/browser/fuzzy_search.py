#!/usr/bin/env python
# encoding: utf-8

from Products.Five.browser import BrowserView
from Products.Five.browser.pagetemplatefile import ViewPageTemplateFile
from Products.CMFCore.utils import getToolByName

import MeCab
import c2.splitter.mecabja.mecab
from c2.search.fuzzy.StringMatcher import StringMatcher

class FuzzySearch(BrowserView):
    """
    """
    template = ViewPageTemplateFile('fuzzy_search.pt')

    def __init__(self, context, request):
        """
        """
        self.request = request
        self.catalog = getToolByName(context, "portal_catalog")
        super(FuzzySearch, self).__init__(context, request)

    def __call__(self, *args, **kw):
        return self.template()

    def get_fuzzy_result(self):
        text = self.request.form.get('search_text', None)
        if not text:
            return []
        items = self.catalog(SearchableTextForFuzzy=text)
        return items

    def get_yomi_result(self):
        text = self.request.form.get('search_text', None)
        if not text:
            return []
        items = self.catalog(SearchableTextForYomi=text)
        return items

    def get_keitaiso(self):
        text = self.request.form.get('search_text', None)
        if not text:
            return []
        get_wakati_only_part = c2.splitter.mecabja.mecab.get_wakati_only_part
        return get_wakati_only_part(text, adaptor=MeCab.Tagger(), part=["名詞", "動詞"])

    def get_levenshtein_dist(self):
        s1 = "abc"
        s2 = "abd1"
        if not isinstance(s1, unicode):
            s1 = s1.decode('utf-8')
        if not isinstance(s2, unicode):
            s2 = s2.decode('utf-8')
        sm = StringMatcher(seq1=s1, seq2=s2)
        return sm.distance()
