from lxml import etree

from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install", "papertree")
class TestPapertreeViews(TransactionCase):
    def _arch(self, model, view_xmlid, view_type):
        view = self.env.ref(view_xmlid)
        result = self.env[model].get_views([(view.id, view_type)])
        return etree.fromstring(result["views"][view_type]["arch"])

    def test_smart_upload_button_on_bill_list(self):
        arch = self._arch("account.move", "account.view_in_invoice_bill_tree", "list")
        buttons = arch.xpath("//header/button[@name='action_papertree_smart_upload']")
        self.assertEqual(len(buttons), 1)
        self.assertEqual(buttons[0].get("display"), "always")

    def test_smart_upload_button_not_on_customer_invoices(self):
        arch = self._arch("account.move", "account.view_out_invoice_tree", "list")
        self.assertFalse(arch.xpath("//button[@name='action_papertree_smart_upload']"))

    def test_read_bill_button_on_move_form(self):
        arch = self._arch("account.move", "account.view_move_form", "form")
        self.assertTrue(arch.xpath("//header/button[@name='action_papertree_read_bill']"))

    def test_settings_block(self):
        arch = self._arch("res.config.settings", "base.res_config_settings_view_form", "form")
        self.assertTrue(arch.xpath("//block[@id='papertree_settings']"))
        for name in ("papertree_service_url", "papertree_help_improve"):
            self.assertTrue(arch.xpath("//field[@name='%s']" % name), name)
        self.assertTrue(
            arch.xpath("//block[@id='papertree_settings']//widget[@name='papertree_activation']")
        )
        self.assertFalse(arch.xpath("//field[@name='papertree_api_key']"))

    def test_settings_menu(self):
        menu = self.env.ref("ewlfdev_papertree.menu_papertree_settings")
        self.assertEqual(menu.parent_id, self.env.ref("account.menu_finance_configuration"))
        self.assertEqual(menu.action, self.env.ref("ewlfdev_papertree.action_papertree_settings"))
        self.assertEqual(
            menu.action.context, "{'module': 'ewlfdev_papertree', 'bin_size': False}"
        )

    def test_settings_have_their_own_section(self):
        arch = self._arch("res.config.settings", "base.res_config_settings_view_form", "form")
        apps = arch.xpath("//app[@name='ewlfdev_papertree']")
        self.assertEqual(len(apps), 1)
        self.assertEqual(apps[0].get("string"), "Papertree")
        self.assertTrue(apps[0].xpath(".//block[@id='papertree_settings']"))

    def test_settings_open_once_after_install(self):
        todo = self.env.ref("ewlfdev_papertree.todo_open_papertree_settings")
        self.assertEqual(todo.action_id.id, self.env.ref("ewlfdev_papertree.action_papertree_settings_reload").id)
