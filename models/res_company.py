from odoo import api, models, fields, tools


class Company(models.Model):
    _inherit = 'res.company'

    email2 = fields.Char(string="Default Email Address",required=True)