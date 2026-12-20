from odoo.tests import TransactionCase, tagged

from odoo.addons.ewlfdev_papertree.models.res_config_settings import DEFAULT_SERVICE_URL


@tagged("post_install", "-at_install", "papertree")
class TestPapertreeSettings(TransactionCase):
    def setUp(self):
        super().setUp()
        self.params = self.env["ir.config_parameter"].sudo()

    def test_defaults(self):
        settings = self.env["res.config.settings"].create({})
        self.assertEqual(settings.papertree_service_url, DEFAULT_SERVICE_URL)
        self.assertFalse(settings.papertree_help_improve)

    def test_values_are_stored_as_system_parameters(self):
        settings = self.env["res.config.settings"].create(
            {
                "papertree_service_url": "https://example.test",
                "papertree_help_improve": True,
            }
        )
        settings.execute()
        self.assertEqual(
            self.params.get_str("papertree.service_url"), "https://example.test"
        )
        self.assertTrue(self.params.get_bool("papertree.help_improve"))

        reopened = self.env["res.config.settings"].create({})
        self.assertTrue(reopened.papertree_help_improve)

    def test_buy_credits_opens_service_page(self):
        self.params.set_str("papertree.service_url", "https://example.test/")
        action = self.env["res.config.settings"].create({}).action_papertree_buy_credits()
        self.assertEqual(action["type"], "ir.actions.act_url")
        self.assertEqual(action["url"], "https://example.test/coming-soon.html")
        self.assertEqual(action["target"], "new")

    def test_saving_settings_keeps_the_activation(self):
        """The Activate button writes these from the browser; Save mustn't clear them."""
        self.params.set_str("papertree.database_key", "ptk_test")
        self.params.set_str("papertree.installation_id", "ins_test")
        self.env["res.config.settings"].create({"papertree_help_improve": True}).execute()
        self.assertEqual(self.params.get_str("papertree.database_key"), "ptk_test")
        self.assertEqual(self.params.get_str("papertree.installation_id"), "ins_test")
