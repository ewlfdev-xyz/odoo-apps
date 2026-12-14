from odoo.tests import tagged

from odoo.addons.account.tests.common import AccountTestInvoicingCommon


@tagged("post_install", "-at_install", "papertree")
class TestPapertreeButtons(AccountTestInvoicingCommon):
    def _attach(self, move):
        self.env["ir.attachment"].create(
            {
                "name": "bill.pdf",
                "raw": b"%PDF-1.4 placeholder",
                "mimetype": "application/pdf",
                "res_model": move._name,
                "res_id": move.id,
            }
        )

    def test_smart_upload_works_on_empty_recordset(self):
        action = self.env["account.move"].action_papertree_smart_upload()
        self.assertEqual(action["type"], "ir.actions.client")
        self.assertEqual(action["tag"], "display_notification")
        self.assertEqual(action["params"]["type"], "info")

    def test_read_bill_without_file_asks_for_one(self):
        bill = self._create_invoice("in_invoice")
        action = bill.action_papertree_read_bill()
        self.assertEqual(action["params"]["type"], "warning")

    def test_read_bill_with_file(self):
        bill = self._create_invoice("in_invoice")
        self._attach(bill)
        action = bill.action_papertree_read_bill()
        self.assertEqual(action["params"]["type"], "info")

    def test_read_bill_refuses_posted_bill(self):
        bill = self._create_invoice("in_invoice", post=True)
        self._attach(bill)
        action = bill.action_papertree_read_bill()
        self.assertEqual(action["params"]["type"], "warning")

    def test_read_bill_refuses_customer_invoice(self):
        invoice = self._create_invoice("out_invoice")
        self._attach(invoice)
        action = invoice.action_papertree_read_bill()
        self.assertEqual(action["params"]["type"], "warning")
