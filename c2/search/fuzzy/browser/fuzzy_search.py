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
from c2.search.fuzzy.words_for_fuzzy_tool import _s_uni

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

    def get_keitaiso(self):
        text = self.request.form.get('search_text', None)
        if not text:
            return []
        get_wakati_only_part = c2.splitter.mecabja.mecab.get_wakati_only_part
        return get_wakati_only_part(text, adaptor=MeCab.Tagger(), part=["名詞", "動詞"])

    def _get_near_word(self, s, k=1):
        if not isinstance(s, unicode):
            s = s.decode('utf-8')
        words = self.fuzzy_tool.get_all_yomi()
        m = Matcher(words)
        return find_all_matches(s, k, m)

    def _get_near_main(self, s):
        s = _s_uni(s)
        part_adaptor = MeCab.Tagger()
        ss = get_wakati_only_part(s, adaptor=part_adaptor,
            part=["名詞", "動詞"])
        for p, y in ss:
            k = 1 if len(_s_uni(y)) < 8 else 2
            for yomi in self._get_near_word(y, k=k):
                for word in self.fuzzy_tool.get_all_dic().get(yomi, []):
                    if word and word.lower() != _s_uni(p).lower(): # if not is same word
                        yield word

    def get_near(self):
        s = self.request.form.get('search_text')
        return self._get_near_main(s)

    def get_json(self):
        s = self.request.form.get("search_text")
        if s is None:
            return None
        self.request.response.setHeader("Content-type", "application/json")
        return json.dumps({'s':list(set(self._get_near_main(s)))})