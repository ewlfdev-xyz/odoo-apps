{
    "name": "Papertree: Smart Vendor Bill Import",
    "summary": "Drop a PDF or photo of a vendor bill and get a draft bill "
    "matched to your own vendors, products and taxes. 20 bills a month free.",
    "description": "See static/description/index.html.",
    "version": "0.2.0",
    "category": "Accounting/Accounting",
    "author": "ewlfdev.xyz",
    "website": "https://papertree.ewlfdev.xyz",
    "support": "info@ewlfdev.xyz",
    "live_test_url": "https://demo.papertree.ewlfdev.xyz/",
    "license": "LGPL-3",
    "depends": ["account"],
    "data": [
        "views/account_move_views.xml",
        "views/res_config_settings_views.xml",
        "views/papertree_menus.xml",
    ],
    "assets": {
        "web.assets_backend": [
            "ewlfdev_papertree/static/src/activation/*",
        ],
    },
    "images": ["static/description/banner.png"],
    "installable": True,
    "application": False,
}
