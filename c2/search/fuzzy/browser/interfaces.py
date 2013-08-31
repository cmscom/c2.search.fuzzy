from zope.interface import Interface
from zope import schema
from c2.search.fuzzy import c2SearchFuzzyMassage as _

class IFuzzySearchDBSetting(Interface):
    """Fuzzy search DB setting control panel"""

    use_sqldb = schema.Bool(
        title=_(u"Use SQL Backend"),
        description=_(u""),
        default=False,
    )

    sql_uri = schema.TextLine(
        required=False,
        title=_(u"SQL URI"),
        description=_(u"eg. var/fuzzy_search.db"),
        default=u"",
    )
