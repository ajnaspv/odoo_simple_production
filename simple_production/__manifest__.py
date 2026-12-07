{
    'name': "Simple Production",
    'depends': ['base', 'product','sale'],
    'description': """Simple tool for producing some products by consuming some other products(like BoM/Components)""",
    'application': True,
    'version': '20.0.1.0.0',
    'author': "Ajnas P V",
    'license': 'LGPL-3',
    'data': [
        'security/ir.access.csv',
        'views/simple_production_views.xml',
        'views/simple_production_bom_views.xml',
        'data/demo_stock_route_data.xml',
        'data/ir_sequence_data.xml',

        'views/simple_production_menus.xml',
    ],
}
