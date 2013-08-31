from plone.app.registry.browser import controlpanel
from c2.search.fuzzy.browser.interfaces import IFuzzySearchDBSetting
from c2.search.fuzzy import c2SearchFuzzyMassage as _

from Products.Five import BrowserView

class FuzzySearchDBSettingForm(controlpanel.RegistryEditForm):
    schema = IFuzzySearchDBSetting
    id = "fuzzy-search-db-settings"
    label = _(u"Fuzzy Search DB settings")
    description = _(u"")

    def updateFields(self):
        super(FuzzySearchDBSettingForm, self).updateFields()

    def updateWidgets(self):
        super(FuzzySearchDBSettingForm, self).updateWidgets()


class FuzzySearchDBSetting(controlpanel.ControlPanelFormWrapper):
    form = FuzzySearchDBSettingForm


