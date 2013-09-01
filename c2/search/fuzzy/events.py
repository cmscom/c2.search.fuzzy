# coding: utf-8

from Products.CMFCore.utils import getToolByName
from plone.registry.interfaces import IRecordModifiedEvent

from zope.component import getUtility, queryUtility
from plone.registry.interfaces import IRegistry
from c2.search.fuzzy.browser.interfaces import IFuzzySearchDBSetting

# modified event for contents
def words_store_for_fuzzy_search(obj, event):
    fuzzy_tool = getToolByName(obj, 'words_for_fuzzy', None)
    if fuzzy_tool is None:
        return None
    text = obj.SearchableText()
    fuzzy_tool.add_index_form_text(text)

def db_connection_setting_update(event):
    registry = getUtility(IRegistry)
    settings = registry.forInterface(IFuzzySearchDBSetting)
    use_sqldb = settings.use_sqldb
    sql_uri = settings.sql_uri
    if IRecordModifiedEvent.providedBy(event):
        # FuzzySearch control panel setting changed
        if event.record.fieldName == 'use_sqldb':
            if event.record.value is True:
                # Enable SQL DB connection
                pass
            else:
                # Disable SQL DB connection
                pass
        if event.record.fieldName == 'sql_uri':
            sql_uri = event.record.value
            if use_sqldb and sql_uri:
                pass

