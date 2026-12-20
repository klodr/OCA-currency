# Copyright 2026 Altixia (https://altixia.com)
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
"""Take over the data of currency_rate_update_transferwise (14.0).

The 14.0 module stored the API key in ``res_company.transferwise_api_key`` and
named its provider service ``TransferWise``. This module reads
``res_company.wise_api_key`` and the service ``Wise``. The module itself is
renamed by the migration chain; this script moves the data:

* the key column is renamed when the new one does not exist yet; when both
  exist (base where the ORM already created ``wise_api_key``), the old value is
  copied only into an empty new one, and the old column is left in place;
* the providers with the service ``TransferWise`` get the service ``Wise``.

It runs before the module is loaded, from any version below 18.0.1.0.0, and
does nothing on a base already taken over.
"""

import logging

from odoo.tools.sql import column_exists, table_exists

_logger = logging.getLogger(__name__)


def migrate(cr, version):
    if not version:
        return
    if column_exists(cr, "res_company", "transferwise_api_key"):
        if not column_exists(cr, "res_company", "wise_api_key"):
            cr.execute(
                "ALTER TABLE res_company "
                "RENAME COLUMN transferwise_api_key TO wise_api_key"
            )
            _logger.info("res_company.transferwise_api_key renamed to wise_api_key")
        else:
            cr.execute(
                """
                UPDATE res_company
                   SET wise_api_key = transferwise_api_key
                 WHERE COALESCE(wise_api_key, '') = ''
                   AND COALESCE(transferwise_api_key, '') <> ''
                """
            )
            _logger.info("%s Wise API key(s) copied to wise_api_key", cr.rowcount)
    if table_exists(cr, "res_currency_rate_provider"):
        cr.execute(
            "UPDATE res_currency_rate_provider SET service = 'Wise' "
            "WHERE service = 'TransferWise'"
        )
        _logger.info("%s provider(s) moved from TransferWise to Wise", cr.rowcount)
