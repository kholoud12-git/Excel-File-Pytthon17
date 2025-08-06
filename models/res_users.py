from odoo import api, models, fields
from io import BytesIO
import base64
import xlsxwriter


class ResUsers(models.Model):
    _inherit = 'res.users'
    _description = "Excel File That Contain User Not Connected"

    login_date = fields.Datetime(related='log_ids.create_date', string='Latest authentication', readonly=False,
                                 store=True)

    @api.model
    def send_excel_file(self):
        companies = self.env['res.company'].search([])

        for company in companies:
            users = self.env['res.users'].search([
                ('company_id', '=', company.id),
                ('login_date', '=', False),
            ])
            print(users)

            if users and company.email2:
                output = BytesIO()
                workbook = xlsxwriter.Workbook(output, {'in_memory': True})
                worksheet = workbook.add_worksheet('Users Without Login Data')

                # headers = ['Name', 'Login', 'Email', 'Password', 'Block Sign In', 'FirstName', 'LastName',
                #            'Job Title', 'Department', 'Usage Location', 'Street Address', 'State', 'Country',
                #            'Office', 'City', 'Zip or PostCode', 'Office Phone', 'Mobile Phone']
                headers = ['Name [displayName] Required','User name [userPrincipalName] Required',
                           'Initial password [passwordProfile] Required','Block sign in (Yes/No) [accountEnabled] Required',
                          ' First name [givenName]','Last name [surname]','Job title [jobTitle]','Department [department]',
                          ' Usage location [usageLocation]','Street address [streetAddress]',
                          ' State or province [state]','Country or region [country]','Office [physicalDeliveryOfficeName]',
                           'City [city]','ZIP or postal code [postalCode]','Office phone [telephoneNumber]','Mobile phone [mobile]'
                    ]
                worksheet.write(0, 0, "version:v1.0")
                for col, header in enumerate(headers):
                    worksheet.write(1, col, header)

                for row, user in enumerate(users, start=2):
                    worksheet.write(row, 0, user.name)
                    worksheet.write(row, 1, user.login)
                    worksheet.write(row, 2, user.email)
                    worksheet.write(row, 3, user.password)
                    worksheet.write(row, 4,"No")
                    worksheet.write(row, 5, user.partner_id.complete_name)
                    worksheet.write(row, 6,"")
                    worksheet.write(row, 7, user.partner_id.function)
                    worksheet.write(row, 8,"")
                    worksheet.write(row, 9, user.partner_id.contact_address)
                    worksheet.write(row, 10, user.partner_id.street)
                    worksheet.write(row, 11, user.partner_id.state_id.name)
                    worksheet.write(row, 12, user.partner_id.country_id.name)
                    worksheet.write(row, 13,"")
                    worksheet.write(row, 14, user.partner_id.city)
                    worksheet.write(row, 15, user.partner_id.zip)
                    worksheet.write(row, 16, user.partner_id.phone)
                    worksheet.write(row, 17, user.partner_id.mobile)

                workbook.close()
                output.seek(0)

                attachment = self.env['ir.attachment'].create({
                    'name': f'{company.name}_User_Report.xlsx',
                    'type': 'binary',
                    'datas': base64.b64encode(output.read()),
                    'res_model': 'res.company',
                    'res_id': company.id,
                    'mimetype': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
                })

                mail_values = {
                    'subject': 'تقرير المستخدمين الذين لم يتصلوا',
'body_html': f"""
    <p>عزيزي فريق {company.name}،</p>
    <p>يرجى العثور على تقرير المستخدمين المرفق لشركتكم. يتضمن هذا التقرير قائمة بالمستخدمين الذين لم يقوموا بتسجيل الدخول بعد. فيما يلي التفاصيل:</p>
    <ul>
        <li><strong>إجمالي المستخدمين:</strong> {len(users)}</li>
        <li><strong>تم إنشاء التقرير في:</strong> {fields.Datetime.now()}</li>
    </ul>
"""
                    ,
                    'email_to': company.email2,
                    'attachment_ids': [(6, 0, [attachment.id])],
                }
                self.env['mail.mail'].create(mail_values).send()
