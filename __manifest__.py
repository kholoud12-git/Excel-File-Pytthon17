# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.
{
    'name' : 'User In Excel',
    'version' : '1.2',
    'sequence': -10,
    'depends': ['base','mail'],
    'data': [
        'views/user_view.xml',
        'views/company_view.xml',
    ],
    'installable': True,
    'application': True,
}
