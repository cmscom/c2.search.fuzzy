#!/usr/bin/env python
# encoding: utf-8
import json
from Products.Five.browser import BrowserView
from Products.Five.browser.pagetemplatefile import ViewPageTemplateFile
from Products.CMFCore.utils import getToolByName

import MeCab
import c2.splitter.mecabja.mecab
from c2.splitter.mecabja.mecab import get_wakati_only_part
from c2.search.fuzzy.StringMatcher import StringMatcher
from c2.search.fuzzy.automata import Matcher, find_all_matches


class FuzzySearch(BrowserView):
    """
    """
    template = ViewPageTemplateFile('fuzzy_search.pt')

    def __init__(self, context, request):
        """
        """
        self.context = context
        self.request = request
        self.catalog = getToolByName(context, "portal_catalog")
        self.fuzzy_tool = getToolByName(self.context, 'words_for_fuzzy')
        super(FuzzySearch, self).__init__(context, request)

    def __call__(self, *args, **kw):
        response_type = self.request.form.get('r_type')
#        self.base_url = getToolByName(self.context, 'portal_url')()
        if response_type.lower() == 'json':
            return self.get_json()
        return self.template()

#    def get_fuzzy_result(self):
#        text = self.request.form.get('search_text', None)
#        if not text:
#            return []
#        items = self.catalog(SearchableTextForFuzzy=text)
#        return items
#
#    def get_yomi_result(self):
#        text = self.request.form.get('search_text', None)
#        if not text:
#            return []
#        items = self.catalog(SearchableTextForYomi=text)
#        return items

    def get_keitaiso(self):
        text = self.request.form.get('search_text', None)
        if not text:
            return []
        get_wakati_only_part = c2.splitter.mecabja.mecab.get_wakati_only_part
        return get_wakati_only_part(text, adaptor=MeCab.Tagger(), part=["名詞", "動詞"])

#    def get_levenshtein_dist(self):
#        s1 = "abc"
#        s2 = "abd1"
#        if not isinstance(s1, unicode):
#            s1 = s1.decode('utf-8')
#        if not isinstance(s2, unicode):
#            s2 = s2.decode('utf-8')
#        sm = StringMatcher(seq1=s1, seq2=s2)
#        return sm.distance()

    def _get_near_word(self, s, k=1):
        if not isinstance(s, unicode):
            s = s.decode('utf-8')
        words = self.fuzzy_tool.get_all_yomi()
        m = Matcher(words)
        return find_all_matches(s, k, m)

    def _get_near_main(self, s):
        if not isinstance(s, unicode):
            s = s.decode('utf-8')
        part_adaptor = MeCab.Tagger()
        ss = get_wakati_only_part(s, adaptor=part_adaptor,
            part=["名詞", "動詞"])
        for k, y in ss:
            for yomi in self._get_near_word(y):
                for word in self.fuzzy_tool.get_all_dic().get(yomi, []):
                    if word:
                        yield word

    def get_near(self):
        s = self.request.form.get('search_text')
        return self._get_near_main(s)

    def get_json(self):
        s = self.request.form.get("search_text")
        if s is None:
            return None
        self.request.response.setHeader("Content-type", "application/json")
        return json.dumps({'s':list(self._get_near_main(s))})