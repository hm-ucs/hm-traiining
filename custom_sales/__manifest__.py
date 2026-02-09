{
    'name': "custom_sales",
    'summary': "Customized sales module",
    'description': """
        This module adds custom fields to Sale Orders:
        - Delivery Note
        - Priority Level
    """,
    'author': "My Company",
    'website': "https://www.yourcompany.com",
    'category': 'Sales',
    'version': '19.0.1.0.0',
    'depends': ['sale','purchase','stock','base','sale_stock'],
    'data': [
        'views/sale_order_views.xml', 
        'views/stock_picking_views.xml',
        'views/account_move_views.xml', 
        'views/sale_order_line_views.xml', 
        'views/purchase_order_line_views.xml', 
        #'security/ir.model.access.csv',  # Uncomment when access rights are ready
    ],
    'installable': True,
    'application': True,
}
